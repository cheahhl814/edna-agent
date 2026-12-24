#!/usr/bin/env python3
"""Post-denoise check that primers were really removed from ASVs.
usage: check_primer_trim.py <rep_seqs.fna> <primers_fwd> <primers_rev> [--max-frac 0.05]
Counts ASVs that still START with the forward primer or END with the reverse complement of the reverse primer
(IUPAC-aware). Besides the exact anchored match it reports a tolerant count: a primer site with <= 2 mismatches within 3 nt of the end,
or the last >= 10 nt of the primer at the very end (partial remnant). The tolerant counts also gate the exit status. Exit 1 if either fraction exceeds --max-frac: the primer trimming did not work (typical cause: the
reverse primer was given to cutadapt -a in its ordered orientation instead of reverse-complemented)."""
import re, sys, argparse
sys.path.insert(0, __import__("os").path.dirname(__file__))
from revcomp_primer import revcomp
IU = {"R": "[AG]", "Y": "[CT]", "S": "[GC]", "W": "[AT]", "K": "[GT]", "M": "[AC]", "B": "[CGT]", "D": "[AGT]", "H": "[ACT]", "V": "[ACG]", "N": "[ACGT]"}
rx = lambda p: "".join(IU.get(c, c) for c in p.upper())
ap = argparse.ArgumentParser(); ap.add_argument("fasta"); ap.add_argument("fwd"); ap.add_argument("rev"); ap.add_argument("--max-frac", type=float, default=0.05)
a = ap.parse_args()
seqs, k = {}, None
for l in open(a.fasta):
    l = l.strip()
    if l.startswith(">"): k = l[1:]; seqs[k] = ""
    elif k: seqs[k] += l.upper()
f, r = re.compile("^" + rx(a.fwd)), re.compile(rx(revcomp(a.rev)) + "$")
def mism(site, pat):
    return sum(0 if re.fullmatch(rx(pc), sc) else 1 for sc, pc in zip(site, pat))
def tol_end(seq, pat):   # pat = RC(reverse primer); site anywhere ending within 3 nt of the 3' end, <= 2 mismatches, or partial remnant >= 10 nt at the end
    L = len(pat)
    for off in range(0, 4):
        end = len(seq) - off
        if end - L >= 0 and mism(seq[end - L:end], pat) <= 2: return True
    for k in range(10, L):
        if re.fullmatch(rx(pat[:k]), seq[-k:]): return True
    return False
def tol_start(seq, pat):
    L = len(pat)
    for off in range(0, 4):
        if off + L <= len(seq) and mism(seq[off:off + L], pat) <= 2: return True
    for k in range(10, L):
        if re.fullmatch(rx(pat[-k:]), seq[:k]): return True
    return False
n = len(seqs); nf = sum(bool(f.search(s)) for s in seqs.values()); nr = sum(bool(r.search(s)) for s in seqs.values())
rcp = revcomp(a.rev).upper(); tf = sum(tol_start(x, a.fwd.upper()) for x in seqs.values()); tr = sum(tol_end(x, rcp) for x in seqs.values())
print(f"tolerant (<=2 mismatches within 3 nt of the end, or partial remnant >= 10 nt): forward {tf} ({tf/max(n,1):.1%}); reverse {tr} ({tr/max(n,1):.1%})")
print(f"{n} ASVs; start with forward primer: {nf} ({nf/max(n,1):.1%}); end with reverse-complemented reverse primer: {nr} ({nr/max(n,1):.1%})")
bad = [x for x, c in (("forward primer at 5'", max(nf, tf)), ("reverse primer (RC) at 3'", max(nr, tr))) if n and c / n > a.max_frac]
if n == 0: print("FAIL: no sequences in the input (empty FASTA): nothing was checked"); sys.exit(1)
if bad: print("FAIL: primer trimming incomplete: " + "; ".join(bad)); sys.exit(1)
print("PASS")
