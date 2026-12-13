"""python -m generator.cli --sf 0.2 --seed 42 --out data"""
import argparse
import time

from .write import build_world


def main(argv=None):
    ap = argparse.ArgumentParser(description="Generate the SENTINEL synthetic world")
    ap.add_argument("--sf", type=float, default=0.2, help="scale factor: 1.0 = ~5.2M rows")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default="data")
    a = ap.parse_args(argv)
    t0 = time.time()
    truth = build_world(a.sf, a.seed, a.out)
    print(f"SF {a.sf}: world written to {a.out}/raw in {time.time() - t0:.1f}s "
          f"({truth['e3_discount_leak']['count']} planted discount leaks)")


if __name__ == "__main__":
    main()