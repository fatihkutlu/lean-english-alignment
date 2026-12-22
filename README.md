# What Formal and Natural-Language Representations of Mathematics Share

Code, locked analysis plan, data and complete outputs for the paper

> Fatih Kutlu. *What Formal and Natural-Language Representations of Mathematics Share: A Lean-Verified Analysis through the Lens of the Platonic Representation Hypothesis.* arXiv:2612.31683, 2026.

Paper: [arXiv:2612.31683](https://arxiv.org/abs/2612.31683) · Archive of this repository: [doi:10.5281/zenodo.25398738](https://doi.org/10.5281/zenodo.25398738)

The study measures how closely Lean 4 statements from mathlib and their English descriptions agree on which theorems are similar. Alignment is measured with linear centered kernel alignment corrected for reliability estimated from multiple observations (CKA\*). Derivation leakage is measured with a controlled translation design, and the content to which alignment is sensitive is examined with interventions applied to the Lean statements and checked in Lean (renaming, alias substitution for constants, hypothesis reordering, conclusion negation, quantifier change, relation change and hypothesis dropping). The study uses 8,000 mathlib theorems, five frozen encoders on both sides (25 encoder pairs) and an analysis plan locked before the main analysis.

## Repository layout

The folder structure is the one the notebook writes, so the notebook finds the released files where it expects them.

| Path | Contents |
|---|---|
| `lean_nl_proje.ipynb` | The single project notebook: data, Lean pipeline, controlled translation, encoding, analyses E1–E6, hypothesis decisions, the unplanned scale analysis (Section 6) and an optional estimator simulation (Section S), with the outputs of the reported run |
| `analiz_plani_kilit.md` | The locked analysis plan (in Turkish) |
| `lean_nl_proje/kilit.json` | SHA-256 hash and time of the plan, recorded by the notebook at the first run of the main stage |
| `lean_nl_proje/veri/` | Data manifest with the pinned dataset revisions, coverage report, and the theorem samples (main, pilot, human-text and human-text pilot) |
| `lean_nl_proje/lean/` | Outputs of the Lean pipeline: equivalent formal renderings, interventions with their check results, content features, Lean report |
| `lean_nl_proje/uretim/` | Controlled translations A and B of the main sample with raw model responses, and the filled fidelity audits |
| `lean_nl_proje/temsil/` | Every observation of every theorem (`gozlemler_ana.parquet`), every unique text input (`metinler_ana.parquet`) and the index of the computed representations |
| `lean_nl_proje/analiz/` | All analysis outputs of the main stage and the pilots (CSV with point estimates and 95% intervals; NPZ with bootstrap draws), including the scale analysis (`OLCEK_*`) |
| `scripts/verify_lock.py` | Checks the lock of the analysis plan and of the analysis code |
| `scripts/make_tables.py` | Prints the numbers of Tables 6–11 and of the results section |
| `scripts/make_figures.py` | Reproduces Figures 1 and 2 from the result files |
| `mathlib_pin/` | `lean-toolchain` and `lake-manifest.json` of the mathlib checkout used in the reported run (Lean 4.19.0 and the exact revisions of mathlib's dependencies) |

The notebook, its messages and the file and field names are in Turkish; a glossary is given below.

## Checking the reported results

The released outputs are sufficient to check every number and figure of the paper without rerunning Lean or the encoders:

```bash
pip install pandas matplotlib
python scripts/verify_lock.py     # analysis plan and analysis code match their recorded hashes
python scripts/make_tables.py     # Tables 6-11 and the numbers of the results section
python scripts/make_figures.py    # Figures 1 and 2, written to ./figures
```

## How the analysis plan is locked

The hypotheses, criteria, eligibility rules and decision rules were written into `analiz_plani_kilit.md` after the pilot and before the main analysis. At the first run of the main stage, the notebook records the SHA-256 hash of this file in `lean_nl_proje/kilit.json` and stops on every later run if the file has changed. Section 10 of the plan additionally records the SHA-256 hash of the source of the 17 code cells of Sections 2–5 of the notebook. The plan was written while the notebook was in trial mode (`URETIM_DENEME = 20`, which generates only 20 trial translations); for the full run this switch was set to `0`, as the notebook instructs. `scripts/verify_lock.py` shows that restoring this single value reproduces the recorded code hash exactly, so the analysis code is otherwise unchanged. The pilot samples do not overlap with the main or human-text samples. The plan was locked locally rather than on a public registry; this repository releases the plan and its hashes so that the lock can be inspected.

## Rerunning the study

The notebook is self-contained and runs top to bottom; every step skips itself when its outputs already exist, so the released files can be reused and any step can be recomputed by deleting its outputs. The reported run used Windows 11, a single consumer GPU with 8 GB of memory (RTX 3060 Ti), Lean 4.19.0 and mathlib v4.19.0.

1. Clone mathlib at tag `v4.19.0` into `~/mathlib_v419` and run `lake exe cache get` there (see `LEAN_MATHLIB` in Section 2 of the notebook). The checkout should use the toolchain `leanprover/lean4:v4.19.0`, and its `lake-manifest.json` should list the dependency revisions in `mathlib_pin/lake-manifest.json`, which are those of the reported run.
2. Install the Python packages imported in the first code cell (PyTorch, transformers, sentence-transformers, pandas, pyarrow, numpy, openpyxl).
3. Set `ASAMA = "pilot"` or `ASAMA = "ana"` (main stage) in the settings cell. The main stage refuses to run without `analiz_plani_kilit.md` next to the notebook.
4. The controlled translation (Section 3) calls the Anthropic API with the model `claude-sonnet-5-5` through the Message Batches interface and reads the key from the `ANTHROPIC_API_KEY` environment variable. Since the released translations are found in `lean_nl_proje/uretim/`, this step is skipped unless they are deleted. The notebook sets no sampling parameters, so a new run produces different translations; the released ones, with their raw responses and the model identifier, are the ones analysed.
5. Encoding (Section 4) writes the representations to `lean_nl_proje/temsil/<model>/`. These arrays are not included because of their size; `temsil/dizin_ana.parquet` lists their paths, shapes and run times.

The dataset revisions used are pinned in `lean_nl_proje/veri/manifest.json`:

| Dataset (Hugging Face) | Revision |
|---|---|
| `FrenzyMath/mathlib_informal_v4.19.0` | `78f48e12b8ed5f0b72867419aca31f78d3821ebd` |
| `uw-math-ai/Math2Vec-embedding-dataset` | `91f4a6b09d9e85c46caf73c2595454f6fef52244` |
| `FrenzyMath/Herald_statements` | `d8d849682ecfba92dda26026a97e10a662187f4c` |

## Glossary

**Folders and stages.** `veri` data; `lean` Lean pipeline; `uretim` generation (controlled translation); `temsil` representations; `analiz` analysis; `olcek` scale analysis; `ana` main stage; `pilot` pilot stage; `insan` human-text sample or setup; `herald` Herald setup; `kilit` lock.

**Files.** `orneklem_*` samples; `kapsam_raporu` coverage report; `bicimsel_dogrulanmis` checked equivalent formal renderings; `mudahaleler` interventions; `icerik_ozellikleri` content features of the Lean statements; `lean_raporu` Lean report; `ceviriler` translations; `sadakat_denetimi_*` fidelity audits (the suffix is the hash of the prompt and settings; `_qwen25_7b` and `_64e1d246d8` are the pilots with Qwen2.5-7B-Instruct and Qwen3-8B, `pilot_5f7af20ff3` the pilot with the final prompt, `ana_5f7af20ff3` the main-sample audit); `gozlemler` observations; `metinler` unique texts; `dizin` index; `D1`–`D6` experiments E1–E6 of the paper; `D1_egri` averaging-curve test; `D3_insan` language-model versus human texts; `D4_karsilastirma` common-set comparison of the interventions; `hipotez_kararlari` hypothesis decisions; `pilot_ozet` pilot summary; `OLCEK_ozet`, `OLCEK_karsilastirma` scale summary and contrasts. The 12-character suffix of the analysis files (`9e333a0a1d1d`) is the signature of the encoded text set; `55f17ac40c` is the signature of the scale subset.

**Formal renderings (`form`, `tur`).** `lean_tip` Lean type; `lean_imza` signature; `lean_tam` full form with notation; `lean_gosterimsiz` form without notation; `yeniden_adlandirma` bound variables renamed; `hipotez_sirasi` hypotheses reordered.

**Interventions (`mudahale`).** `terim_silme` terminology removal (alias substitution); `olumsuzlama` conclusion negation; `niceleyici_degisimi` quantifier change; `iliski_degisimi` relation change; `hipotez_dusurme` hypothesis dropping; `kontrol_hipotez_sirasi` hypothesis-reordering negative control; `yok` none. `dogrulandi` passed the Lean check; `ayrinti` detail of the change.

**Natural-language sources.** `mathlib_informal` mathlib_informal description; `math2vec_yeniden_ifade` and `math2vec_yeniden_ifade#2` the two Math2Vec rephrasings (`nl_informal`, `nl_informal_2`); `herald` Herald translation; `docstring` human-written docstring; `uretim_A`, `uretim_B` translations A and B of this study. In `gozlemler_ana.parquet`: `taraf` side (`F` formal, `N` natural language); `turetildigi` source from which a text was derived; `koken` origin (`LLM`, `insan` human, `lean`, `mathlib`).

**Encoders.** `reprover` ReProver; `minilm` all-MiniLM-L6-v2; `bge` bge-base-en-v1.5; `qwen3emb` Qwen3-Embedding-0.6B; `jina_kod` jina-code-embeddings-0.5b; `qwen25`, `qwen25math` Qwen2.5-1.5B and Qwen2.5-Math-1.5B (layers `k00`–`k28`); `q3e_06b_4bit`, `q3e_4b_4bit`, `q3e_8b_4bit` Qwen3-Embedding 0.6B, 4B and 8B with 4-bit quantization; `son` last layer.

**Columns of the result files.** `kurulum` setup; `F_model`, `N_model` formal and natural-language encoder; `gecerlilik` validity; `CKA*` corrected alignment; `ham_CKA` raw CKA; `ortalama_CKA` CKA with averaged observations; `A_F(1)`, `A_N(1) <source>` single-observation reliability; `duzeltme_farki` CKA\* − raw CKA; `p_perm` permutation p-value; `ongorulen`, `gozlenen` predicted, observed; `fark` difference; `tolerans_icinde` within tolerance; `fazlalik_orani` redundancy ratio ρ; `omega_orani` Ω; `kazanc_farki` gain difference; `sizinti` leakage S; `eslesen`, `capraz` matched, cross; `llm_eksi_insan` language model minus human (`_turememis`: with the renamed statement); `ozgun`, `bozulmus` original, intervened; `Delta` Δ; `bicim_ici_duyarlilik` within-format sensitivity δ; `terim_payi` terminology share; `yapisal_pay` structural share; `H4_kararina_girer` enters the H4 decision; `pay_*`, `oran_*` absolute and relative Shapley shares; `toplam_aciklanan` total explained; `hipotez`, `olcut`, `kestirim`, `karar` hypothesis, criterion, estimate, decision (`destekleniyor` supported, `desteklenmedi` not supported); `alt`, `ust` lower and upper ends of the 95% bootstrap interval; `tanimsiz` fraction of undefined bootstrap draws.

## Data and licenses

Code (notebook and scripts): MIT License (see `LICENSE`). The analysis plan, the result files, the translations A and B and the fidelity audits: Creative Commons Attribution 4.0 International (CC BY 4.0). The theorem statements, docstrings and descriptions in `lean_nl_proje/veri/` and `lean_nl_proje/temsil/` come from mathlib and from the Hugging Face datasets listed above, which are distributed under the Apache License 2.0, and remain subject to those terms.

## Citation

Please cite the paper; machine-readable metadata is given in `CITATION.cff`.

```bibtex
@misc{kutlu2026formal,
  title         = {What Formal and Natural-Language Representations of Mathematics Share: A Lean-Verified Analysis through the Lens of the Platonic Representation Hypothesis},
  author        = {Kutlu, Fatih},
  year          = {2026},
  eprint        = {2612.31683},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  doi           = {10.48550/arXiv.2612.31683},
  url           = {https://arxiv.org/abs/2612.31683}
}
```
