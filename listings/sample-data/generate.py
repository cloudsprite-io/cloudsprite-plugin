#!/usr/bin/env python3
"""Generate the synthetic CloudSprite directory-review sample set.

Everything here comes from a lossy transmission-line model with a fixed seed.
No customer or measured data. Run from anywhere:

    python3 listings/sample-data/generate.py            # writes next to this script
    python3 listings/sample-data/generate.py --check    # regenerate in a temp dir and diff

Needs: numpy, scikit-rf.
"""
from __future__ import annotations

import argparse
import filecmp
import sys
import tempfile
from pathlib import Path

import numpy as np
import skrf as rf

SEED = 20261207
Z0 = 50.0
C0 = 299_792_458.0
N_POINTS = 201
FREQ = rf.Frequency(0.01, 20.0, N_POINTS, "ghz")  # 10 MHz to 20 GHz, 201 points


def line(length_m, *, er, z_c, tand, rs_ghz, freq=FREQ, z0=Z0):
    """2-port lossy line: characteristic impedance z_c, port impedance z0.

    Loss = dielectric (tand) + skin-effect conductor loss scaled to rs_ghz dB/m at 1 GHz.
    """
    f = freq.f
    beta = 2 * np.pi * f * np.sqrt(er) / C0
    alpha_d = beta * tand / 2
    alpha_c = (rs_ghz / 8.686) * np.sqrt(f / 1e9)
    gamma = alpha_d + alpha_c + 1j * beta
    gl = gamma * length_m
    s = np.zeros((len(f), 2, 2), dtype=complex)
    z = z_c
    den = 2 * z * z0 * np.cosh(gl) + (z**2 + z0**2) * np.sinh(gl)
    s[:, 0, 0] = s[:, 1, 1] = (z**2 - z0**2) * np.sinh(gl) / den
    s[:, 0, 1] = s[:, 1, 0] = 2 * z * z0 / den
    return rf.Network(frequency=freq, s=s, z0=z0)


def add_noise(ntwk, rng, level):
    out = ntwk.copy()
    noise = rng.normal(0, level, out.s.shape) + 1j * rng.normal(0, level, out.s.shape)
    out.s = out.s + noise
    return out


def coupled_pair_4port(rng):
    """Single-ended 4-port of a coupled differential pair (Simonovich numbering).

    Ports: 1 = +in, 2 = -in, 3 = +out, 4 = -out. Built from an odd-mode (differential)
    line and an even-mode (common-mode) line, with a small P/N skew so the cross terms
    (SDC/SCD) are not zero.
    """
    length = 0.10  # 10 cm
    odd = line(length, er=3.6, z_c=42.5, tand=0.012, rs_ghz=2.2)  # Zodd ~ 42.5 -> Zdiff 85
    even = line(length, er=3.3, z_c=55.0, tand=0.010, rs_ghz=2.0)
    n = len(FREQ.f)
    # mode order: [diff_in, comm_in, diff_out, comm_out]
    smm = np.zeros((n, 4, 4), dtype=complex)
    smm[:, 0, 0] = smm[:, 2, 2] = odd.s[:, 0, 0]
    smm[:, 0, 2] = smm[:, 2, 0] = odd.s[:, 0, 1]
    smm[:, 1, 1] = smm[:, 3, 3] = even.s[:, 0, 0]
    smm[:, 1, 3] = smm[:, 3, 1] = even.s[:, 0, 1]
    # 0.3 ps P/N skew on the output side converts a little differential to common mode
    skew = 0.3e-12
    conv = 1j * 2 * np.pi * FREQ.f * skew * odd.s[:, 0, 1]
    smm[:, 2, 1] = smm[:, 3, 0] = conv
    smm[:, 0, 3] = smm[:, 1, 2] = conv
    m = np.array([[1, -1], [1, 1]]) / np.sqrt(2)  # [diff; comm] from [P; N]
    big = np.zeros((4, 4))
    big[:2, :2] = m
    big[2:, 2:] = m
    # reorder rows so the single-ended index is [P_in, N_in, P_out, N_out]
    sse = np.einsum("ji,fjk,kl->fil", big, smm, big)
    # modes are ordered [d, c]; big maps P/N -> d/c, so sse indexes [P_in, N_in, P_out, N_out]
    return rf.Network(frequency=FREQ, s=sse, z0=Z0)


def two_port_from_4port(net4, a, b, rng, noise=2e-4):
    """2-port from ports a, b (1-based) with a little measurement noise."""
    sub = net4.subnetwork([a - 1, b - 1])
    return add_noise(sub, rng, noise)


def write(ntwk, path, comment):
    ntwk.comments = comment
    ntwk.write_touchstone(filename=path.stem, dir=str(path.parent), form="db", write_z0=False)


def generate(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)

    # 1. G6 mixed-mode set: p13, p14, p23, p24 (stimulus port, response port)
    pair = coupled_pair_4port(rng)
    for a, b in ((1, 3), (1, 4), (2, 3), (2, 4)):
        net = two_port_from_4port(pair, a, b, rng)
        name = f"G6_Probe_p{a}{b}_PN"
        write(net, out / f"{name}.s2p",
              f"CloudSprite directory-review sample, synthetic. Serial G6, ports {a}->{b}. Seed {SEED}.")

    # 2. S21 batch: 10 files lot 15 (one bad), 3 files lot 16
    def unit(length_cm, rs, tand, rng):
        n = line(length_cm / 100, er=3.5, z_c=50.0 + rng.normal(0, 0.4), tand=tand, rs_ghz=rs)
        return add_noise(n, rng, 2e-4)

    bad_index = 7
    for i in range(1, 11):
        net = unit(15.0 + rng.normal(0, 0.05), 2.0 + rng.normal(0, 0.03), 0.010 + rng.normal(0, 0.0002), rng)
        note = "good trace"
        if i == bad_index:
            # Bad trace: a resonant notch near 9 GHz plus extra loss (e.g. a bad via or a cracked solder joint)
            f = FREQ.f
            notch = 1 - 0.85 / (1 + ((f - 9e9) / 0.35e9) ** 2)
            net.s[:, 1, 0] = net.s[:, 1, 0] * notch * 10 ** (-3.0 / 20)
            net.s[:, 0, 1] = net.s[:, 1, 0]
            note = "BAD trace: 9 GHz resonance notch + 3 dB extra loss"
        write(net, out / f"S21_lot15_u{i:02d}.s2p",
              f"CloudSprite directory-review sample, synthetic. Lot 15 unit {i}. {note}. Seed {SEED}.")
    for i in range(1, 4):
        net = unit(15.0 + rng.normal(0, 0.05), 2.0 + rng.normal(0, 0.03), 0.010 + rng.normal(0, 0.0002), rng)
        write(net, out / f"S21_lot16_u{i:02d}.s2p",
              f"CloudSprite directory-review sample, synthetic. Lot 16 unit {i}. Seed {SEED}.")

    # 3. scratch-upload (delete test)
    net = add_noise(line(0.05, er=3.5, z_c=50.0, tand=0.01, rs_ghz=2.0), rng, 2e-4)
    write(net, out / "scratch-upload.s2p",
          f"CloudSprite directory-review sample, synthetic. Throwaway file for the delete test. Seed {SEED}.")


def main() -> int:
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="regenerate in a temp dir and compare with the committed files")
    args = ap.parse_args()
    if not args.check:
        generate(here)
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        generate(Path(tmp))
        bad = [p.name for p in sorted(Path(tmp).glob("*.s2p")) if not (here / p.name).exists() or not filecmp.cmp(p, here / p.name, shallow=False)]
    if bad:
        print("differs from committed:", ", ".join(bad), file=sys.stderr)
        return 1
    print("sample data matches generator output")
    return 0


if __name__ == "__main__":
    sys.exit(main())
