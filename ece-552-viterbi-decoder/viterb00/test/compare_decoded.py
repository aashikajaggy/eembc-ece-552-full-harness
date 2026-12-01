#!/usr/bin/env python3
"""
Compare a decoded_<set>.dat dump against the ground-truth golden, numerically.

The decoded_<set>.dat files are produced by running the EEMBC harness over the
RTL with the dump enabled:

    DUMP=1 ./build_bench_hw_vm.sh <DATA>     # writes decoded_<set>.dat in this dir

The golden .dat files are NOT in a uniform format -- gett/toggle are hex
(0x466f), ones/zeros are decimal (57344) -- so a plain text diff does not work.
This script parses both sides as integers (auto-detecting 0x hex vs decimal),
masks to 16 bits, and compares value-for-value.

Usage (run from viterb00/test/ after a DUMP=1 run):
    python3 compare_decoded.py            # compare all four datasets
    python3 compare_decoded.py 1          # just gett   (1 2 3 4 or names)
    python3 compare_decoded.py gett toggle
    python3 compare_decoded.py <decoded_file> <golden_file>   # two explicit files
"""
import os
import re
import sys

# dataset key -> (decoded dump file, ground-truth golden file)
SETS = {
    "1": ("decoded_gett.dat",   "../datasets/gett_golden_hamming.dat"),
    "2": ("decoded_toggle.dat", "../datasets/toggle_golden_hamming.dat"),
    "3": ("decoded_ones.dat",   "../datasets/ones_golden.dat"),
    "4": ("decoded_zeros.dat",  "../datasets/zeros_golden.dat"),
}
SETS.update({
    "gett":   SETS["1"],
    "toggle": SETS["2"],
    "ones":   SETS["3"],
    "zeros":  SETS["4"],
})


def load(path):
    """Parse all integer tokens (0x hex or decimal, signed) as 16-bit values."""
    with open(path) as f:
        toks = re.findall(r"-?0x[0-9a-fA-F]+|-?\d+", f.read())
    return [int(t, 0) & 0xFFFF for t in toks]


def compare(decoded, golden, label):
    if not os.path.exists(decoded):
        print(f"{label:8} SKIP: {decoded} not found "
              f"(run  DUMP=1 ./build_bench_hw_vm.sh  first)")
        return 1
    if not os.path.exists(golden):
        print(f"{label:8} SKIP: golden {golden} not found")
        return 1
    a, b = load(decoded), load(golden)
    bad = [(i, a[i], b[i]) for i in range(min(len(a), len(b))) if a[i] != b[i]]
    ok = (not bad) and (len(a) == len(b))
    print(f"{label:8} {'MATCH' if ok else 'MISMATCH'}  "
          f"({decoded} vs {golden}, {len(a)} words)")
    for i, x, y in bad[:10]:
        print(f"    [{i:2}] decoded={x:#06x}  golden={y:#06x}")
    if len(a) != len(b):
        print(f"    length differs: decoded {len(a)}, golden {len(b)}")
    return 0 if ok else 1


def main():
    args = sys.argv[1:]
    # explicit two-file form
    if len(args) == 2 and os.path.exists(args[0]) and os.path.exists(args[1]):
        sys.exit(compare(args[0], args[1], "files"))
    keys = args if args else ["1", "2", "3", "4"]
    rc = 0
    for k in keys:
        if k not in SETS:
            print(f"unknown dataset '{k}' (use 1-4 or gett/toggle/ones/zeros)")
            rc = 1
            continue
        decoded, golden = SETS[k]
        rc |= compare(decoded, golden, k)
    sys.exit(rc)


if __name__ == "__main__":
    main()
