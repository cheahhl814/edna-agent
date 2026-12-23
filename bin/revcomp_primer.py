#!/usr/bin/env python3
"""Reverse complement of a primer written 5'->3' (IUPAC-aware). usage: revcomp_primer.py ACGT...
Why: a read's 3' end carries the REVERSE COMPLEMENT of the reverse primer, so cutadapt's 3' adapter option (-a) must be given
this string, not the primer as ordered. (-G for read 2 takes the primer as ordered.)"""
import sys
IUPAC = str.maketrans("ACGTRYSWKMBDHVNacgtryswkmbdhvn", "TGCAYRSWMKVHDBNtgcayrswmkvhdbn")
def revcomp(s: str) -> str: return s.translate(IUPAC)[::-1]
if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    print(revcomp(sys.argv[1]))
