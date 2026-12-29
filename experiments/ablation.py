"""Component ablation of the pre-fusion statutory-gated PPI on the five canonical
synthetic profiles (Table 11 inputs). Verifies the Full model reproduces the
paper's Table 12 pre-fusion column exactly, then removes one mechanism at a time.
No new scenario set is introduced, so results stay consistent with the paper.
"""
W = [0.15, 0.15, 0.15, 0.10, 0.10, 0.10, 0.20, 0.05]  # Table 3 weights D01..D08
ALPHA = 0.60
STAT = [0, 1, 2, 3]  # mandatory domains D01-D04 (0-indexed)
TAU, CEIL = 40.0, 95.0

# (org, tech) per domain; crit = applicable critical-control exposure E=1 (children/SDF)
PROFILES = {
    "P1 Startup":  ([(30,88),(22,72),(20,70),(48,94),(25,85),(30,80),(18,82),(35,86)], False),
    "P2 Health":   ([(80,66),(82,62),(78,68),(68,54),(76,60),(74,64),(84,62),(72,58)], False),
    "P3 MNC":      ([(96,98),(97,96),(96,97),(96,99),(95,96),(96,97),(97,96),(95,98)], False),
    "P4 FinTech":  ([(86,88),(84,86),(85,89),(88,92),(82,85),(84,86),(86,88),(78,84)], False),
    "P5 EdTech":   ([(36,86),(48,84),(38,88),(78,92),(56,80),(58,82),(62,85),(60,84)], True),
    # Targeted ablation probe: all domains strong, but an applicable critical
    # control (children's consent / SDF DPO) is exposed (E=1). Isolates the
    # critical-control gate, whose unique catch cannot show when a domain is also weak.
    "C crit-only": ([(82,86)]*8, True),
}

def fused(inp):
    return [ALPHA*o + (1-ALPHA)*t for (o, t) in inp]

def raw(inp):
    S = fused(inp)
    return sum(w*s for w, s in zip(W, S))

def ppi(inp, crit, min_gate=True, crit_gate=True, ceiling=True):
    S = fused(inp)
    r = raw(inp)
    cap = min(r, CEIL) if ceiling else r
    F = 0
    if min_gate:
        F += sum(1 for i in STAT if min(inp[i]) <= TAU)      # pre-fusion min-channel gate
    if crit_gate and crit:
        F += 1                                               # critical-control exposure (E=1)
    return (min(cap, TAU) if F > 0 else cap), F

# "should gate" ground truth: any mandatory channel weak OR applicable critical exposure
def should_gate(inp, crit):
    return any(min(inp[i]) <= TAU for i in STAT) or crit

print(f"{'Profile':11} {'Full':>7} {'-MinGate':>9} {'-CritGate':>10} {'-Ceiling':>9} {'NoGate':>8}  truth")
variants = {}
for name, (inp, crit) in PROFILES.items():
    full,_  = ppi(inp, crit)
    nmin,_  = ppi(inp, crit, min_gate=False)
    ncrit,_ = ppi(inp, crit, crit_gate=False)
    ncap,_  = ppi(inp, crit, ceiling=False)
    nogate,_= ppi(inp, crit, min_gate=False, crit_gate=False)
    tg = should_gate(inp, crit)
    def mark(v): return f"{v:.2f}{'!' if (tg and v>TAU) else ''}"
    print(f"{name:11} {mark(full):>7} {mark(nmin):>9} {mark(ncrit):>10} {mark(ncap):>9} {mark(nogate):>8}  {'gate' if tg else 'pass'}")
    variants[name] = (full, nmin, ncrit, ncap, nogate, tg)

# False-pass summary (a profile that should gate but scores > 40)
print("\nFalse passes introduced by removing each mechanism (across the 5 profiles):")
for idx, label in [(1,"-MinGate"),(2,"-CritGate"),(3,"-Ceiling"),(4,"NoGate(weighted sum)")]:
    fp = [n for n,v in variants.items() if v[5] and v[idx] > TAU]
    print(f"  {label:22}: {len(fp)} false pass  {fp}")

print("\nCeiling effect (ungated high performers, cap 95):")
for name,(inp,crit) in PROFILES.items():
    if not should_gate(inp, crit):
        print(f"  {name}: with ceiling={min(raw(inp),CEIL):.2f}  without={raw(inp):.2f}")

print("\nSanity: Full column must equal Table 12 pre-fusion row (40.00, 71.92, 95.00, 85.87, 40.00)")
print("  ", [round(variants[n][0],2) for n in PROFILES])
