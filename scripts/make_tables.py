"""Print every number reported in the tables and results section of the paper
from the released result files in lean_nl_proje/analiz/.

Usage:  python scripts/make_tables.py
Requires: pandas (and pyarrow is not needed; all inputs are CSV files).
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "lean_nl_proje" / "analiz"
SIG = "9e333a0a1d1d"            # text signature of the main run
SCALE_SIG = "55f17ac40c"        # sub-signature of the scale analysis
ENC = ["reprover", "minilm", "bge", "qwen3emb", "jina_kod"]
NAME = {"reprover": "ReProver", "minilm": "MiniLM", "bge": "BGE", "qwen3emb": "Qwen3-Emb", "jina_kod": "Jina-Code"}
GENERAL = ["minilm", "bge", "qwen3emb"]
THR = 0.20                       # single-observation reliability threshold of the locked plan


def read(name):
    return pd.read_csv(A / name)


def f(x, nd=3):
    return f"{x:.{nd}f}"


def ci(row, col, nd=3):
    return f"{row[col]:.{nd}f} [{row[col + '_alt']:.{nd}f}, {row[col + '_ust']:.{nd}f}]"


def header(t):
    print("\n" + "=" * len(t) + "\n" + t + "\n" + "=" * len(t))


D1 = read(f"D1_ana_{SIG}.csv")


def eligible_pairs(setup):
    """Pairs whose formal A_F(1) and every natural-language A_N(1) of the setup exceed 0.20."""
    d = D1[D1.kurulum == setup].copy()
    an_cols = [c for c in d.columns if c.startswith("A_N(1) ") and not c.endswith(("_alt", "_ust", "_tanimsiz"))]
    an_cols = [c for c in an_cols if d[c].notna().all()]
    ok = (d["A_F(1)"] > THR)
    for c in an_cols:
        ok &= d[c] > THR
    return set(zip(d.loc[ok, "F_model"], d.loc[ok, "N_model"]))


def keep(df, setup):
    pairs = eligible_pairs(setup)
    return df[[(a, b) in pairs for a, b in zip(df.F_model, df.N_model)]]


# ---------------------------------------------------------------- validity
header("Validity of the measurement (Section 5)")
E = read(f"D1_egri_ana_{SIG}.csv")
print(f"Averaging-curve test: n = {E.n.iloc[0]} theorems, {len(E)} pairs, all within tolerance 0.03: "
      f"{bool(E.tolerans_icinde.all())}, largest |difference| = {E.fark.abs().max():.4f}")
print(f"Permutation p-values (all setups): min {D1.p_perm.min():.4f}, max {D1.p_perm.max():.4f}")

# ---------------------------------------------------------------- Table 6
header("Table 6. Hypothesis decisions")
H = read(f"hipotez_kararlari_ana_{SIG}.csv")
for _, r in H.iterrows():
    print(f"{r.hipotez:4s} {r.kestirim:8.4f} [{r.alt:.4f}, {r.ust:.4f}]  units={r.cift}  {r.karar}")

# ---------------------------------------------------------------- Table 7
header("Table 7. Single-observation reliability indices")
print(f"{'Encoder':10s} {'A_F main':>9s} {'A_N mi':>8s} {'A_N genB':>9s} {'A_F human':>10s} {'A_N doc':>8s}")
for e in ENC:
    m = D1[(D1.kurulum == "ana")]
    h = D1[(D1.kurulum == "insan")]
    print(f"{NAME[e]:10s} {m[m.F_model == e]['A_F(1)'].iloc[0]:9.3f} "
          f"{m[m.N_model == e]['A_N(1) mathlib_informal'].iloc[0]:8.3f} {m[m.N_model == e]['A_N(1) uretim_B'].iloc[0]:9.3f} "
          f"{h[h.F_model == e]['A_F(1)'].iloc[0]:10.3f} {h[h.N_model == e]['A_N(1) docstring'].iloc[0]:8.3f}")

# ---------------------------------------------------------------- corrected alignment
header("Corrected alignment")
m = D1[D1.kurulum == "ana"]
print(f"Main setup, 25 pairs: raw CKA {m.ham_CKA.mean():.3f}, CKA with averaged observations {m.ortalama_CKA.mean():.3f}, "
      f"CKA* {m['CKA*'].mean():.3f}, difference {m.duzeltme_farki.mean():.3f}")
nr = m[(m.F_model != "reprover") & (m.N_model != "reprover")]
print(f"16 pairs without ReProver: mean CKA* {nr['CKA*'].mean():.3f} (range {nr['CKA*'].min():.3f}-{nr['CKA*'].max():.3f})")
print(f"5 pairs with ReProver as formal encoder: mean CKA* {m[m.F_model == 'reprover']['CKA*'].mean():.3f}")
for s in ["insan", "herald"]:
    d = keep(D1[D1.kurulum == s], s)
    print(f"{s} setup, {len(d)} eligible pairs: raw CKA {d.ham_CKA.mean():.3f} -> CKA* {d['CKA*'].mean():.3f}")

# ---------------------------------------------------------------- Table 8
header("Table 8. Source diversity")
D2 = read(f"D2_ana_{SIG}.csv")
for (k1, k2), g in D2.groupby(["kaynak_1", "kaynak_2"], sort=False):
    print(f"-- {k1} ~ {k2} (n = {g.n.iloc[0]})")
    for e in ENC:
        r = g[g.N_model == e].iloc[0]
        print(f"   {NAME[e]:10s} Omega {ci(r, 'omega_orani')}   gain difference {ci(r, 'kazanc_farki')}   A_tek {ci(r, 'A_tek')}")

# ---------------------------------------------------------------- leakage
header("Derivation leakage and language-model vs human texts")
D3 = read(f"D3_ana_{SIG}.csv")
print(f"Leakage S: mean {D3.sizinti.mean():.4f}; interval above zero in {(D3.sizinti_alt > 0).sum()}/{len(D3)} pairs; "
      f"range {D3.sizinti.min():.4f}-{D3.sizinti.max():.4f}; matched CKA* {D3['eslesen_CKA*'].mean():.3f}; "
      f"ratio {D3.sizinti.mean() / D3['eslesen_CKA*'].mean():.3f}")
D3i = read(f"D3_insan_ana_{SIG}.csv")
e3 = keep(D3i, "insan")
x3 = D3i[D3i.N_model == "reprover"]
print(f"LLM - human (eligible {len(e3)} pairs): mean {e3.llm_eksi_insan.mean():.3f}, range {e3.llm_eksi_insan.min():.3f}-{e3.llm_eksi_insan.max():.3f}, "
      f"intervals above zero {(e3.llm_eksi_insan_alt > 0).sum()}/{len(e3)}; with renamed statement {e3.llm_eksi_insan_turememis.mean():.3f} "
      f"(positive in {(e3.llm_eksi_insan_turememis > 0).sum()}/{len(e3)})")
print(f"Ineligible pairs with ReProver on the natural-language side: mean {x3.llm_eksi_insan.mean():.3f}")

# ---------------------------------------------------------------- Figure 1 / interventions
header("Interventions, main setup (Figure 1)")
D4 = read(f"D4_ana_{SIG}.csv")
d4 = D4[D4.kurulum == "ana"]
for mud, g in d4.groupby("mudahale", sort=False):
    print(f"{mud:24s} n={int(g.n.iloc[0]):5d}  Delta mean {g.Delta.mean():.4f} (min {g.Delta.min():.4f}, max {g.Delta.max():.4f})  "
          f"delta mean {g.bicim_ici_duyarlilik.mean():.4f}  intervals>0 {(g.Delta_alt > 0).sum()}  intervals<0 {(g.Delta_ust < 0).sum()}")

header("Common set (H4) and Table 9")
D4K = read(f"D4_karsilastirma_ana_{SIG}.csv")
k = D4K[D4K.kurulum == "ana"]
print(f"Main common set: n = {int(k.n.iloc[0])}, CKA* {k['CKA*_ozgun'].mean():.3f}, Delta_term {k.Delta_terim.mean():.3f}, "
      f"Delta_quant {k.Delta_niceleyici.mean():.3f}, Delta_hyp {k.Delta_hipotez.mean():.3f}, term share {k.terim_payi.mean():.3f}, "
      f"structural share {k.yapisal_pay.mean():.3f}")
for e in ["minilm", "bge", "jina_kod", "qwen3emb", "reprover"]:
    g = k[k.F_model == e]
    print(f"   formal {NAME[e]:10s} term share {g.terim_payi.mean():.3f}  structural share {g.yapisal_pay.mean():.3f}")
hk = keep(D4K[D4K.kurulum == "insan"], "insan")
print(f"Human setup common set: n = {int(hk.n.iloc[0])}, {len(hk)} eligible pairs, term share {hk.terim_payi.mean():.3f} "
      f"(range {hk.terim_payi.min():.3f}-{hk.terim_payi.max():.3f}), structural share {hk.yapisal_pay.mean():.3f}")

# ---------------------------------------------------------------- Table 10
header("Table 10. Shapley shares of content-feature groups (relative to CKA*)")
D5 = read(f"D5_ana_{SIG}.csv")
groups = [("nesne_turleri", "Object types"), ("niceleyici", "Quantifiers"), ("sonuc_iliskisi", "Conclusion relation"),
          ("hipotez", "Hypotheses"), ("baglaclar", "Connectives")]
m5 = D5[D5.kurulum == "ana"]
h5 = keep(D5[D5.kurulum == "insan"], "insan")
for g, label in groups:
    print(f"{label:20s} main {m5['oran_' + g].mean():.3f}   human {h5['oran_' + g].mean():.3f}")
print(f"{'Total':20s} main {sum(m5['oran_' + g].mean() for g, _ in groups):.3f}   human {sum(h5['oran_' + g].mean() for g, _ in groups):.3f}"
      f"   (pairs: main {len(m5)}, human {len(h5)})")

# ---------------------------------------------------------------- Table 11
header("Table 11. Encoder size (Qwen3-Embedding; unplanned)")
O = read(f"OLCEK_ozet_ana_{SIG}_{SCALE_SIG}.csv")
struct = ["olumsuzlama", "niceleyici_degisimi", "iliski_degisimi", "hipotez_dusurme"]
for _, r in O.iterrows():
    sd = [r["duyarlilik_" + s] for s in struct]
    print(f"{r.kodlayici:14s} {r.duyarlik:6s} CKA* {r.CKA:.3f} [{r.CKA_alt:.3f}, {r.CKA_ust:.3f}]  raw {r.ham_CKA:.3f}  A_F {r.A_F:.3f}  "
          f"term {r.terim_payi:.3f} [{r.terim_payi_alt:.3f}, {r.terim_payi_ust:.3f}]  struct {r.yapisal_pay:.3f} [{r.yapisal_pay_alt:.3f}, {r.yapisal_pay_ust:.3f}]  "
          f"delta_term {r.duyarlilik_terim_silme:.3f}  delta_struct {min(sd):.3f}-{max(sd):.3f}")
K = read(f"OLCEK_karsilastirma_ana_{SIG}_{SCALE_SIG}.csv")
print("\nSize and quantization contrasts:")
for _, r in K.iterrows():
    print(f"   {r.karsilastirma:28s} {r.olcut:14s} {r.fark:+.3f} [{r.alt:+.3f}, {r.ust:+.3f}]")

# ---------------------------------------------------------------- Figure 2
header("Within-model layer profile (Figure 2)")
D6 = read(f"D6_ana_{SIG}.csv")
d6 = D6[D6.kurulum == "ana"].copy()
d6["layer"] = d6.F_katman.astype(str).str.extract(r"(\d+)", expand=False).astype(int)
for mdl, g in d6.groupby("F_model"):
    g = g.sort_values("layer")
    print(mdl, " ".join(f"L{l}:{c:.3f}" for l, c in zip(g.layer, g["CKA*"])))
