"""Pooled defect rates by audit design, sensitivity runs, agreement between
audits of the same benchmark, and reporting gaps.

Usage: python analysis/analyze.py [data/audits.csv] [results]
"""
import sys, json, itertools
import numpy as np, pandas as pd
from scipy import stats

csv_path = sys.argv[1] if len(sys.argv) > 1 else "data/audits.csv"
out_dir = sys.argv[2] if len(sys.argv) > 2 else "results"
SEED, B_RESAMPLES = 20261113, 2000
df = pd.read_csv(csv_path, keep_default_na=False)
df["n"] = df.n_examined.astype(float); df["k"] = df.k_defective.astype(float)
df["src"] = df.source_id
rng = np.random.default_rng(SEED)
expit = lambda x: 1/(1+np.exp(-x))
MAIN = list("ABCF")


def yv(d):
    """Logit proportions and their variances (0.5 continuity correction at 0 or n)."""
    k, n = d.k.values.copy(), d.n.values.copy()
    adj = (k == 0) | (k == n)
    k = np.where(adj, k+0.5, k); n = np.where(adj, n+1, n)
    return np.log(k/(n-k)), 1/k + 1/(n-k)


def dl(y, v):
    """DerSimonian-Laird random-effects pooling."""
    m = len(y)
    if m == 1:
        return dict(mu=y[0], se=np.sqrt(v[0]), tau2=np.nan, I2=np.nan, Q=np.nan)
    w = 1/v; yf = (w*y).sum()/w.sum(); Q = (w*(y-yf)**2).sum()
    C = w.sum() - (w**2).sum()/w.sum(); tau2 = max(0.0, (Q-(m-1))/C)
    ws = 1/(v+tau2); mu = (ws*y).sum()/ws.sum(); se = np.sqrt(1/ws.sum())
    return dict(mu=mu, se=se, tau2=tau2, I2=max(0.0, (Q-(m-1))/Q)*100 if Q > 0 else 0.0, Q=Q)


def pooled(d):
    y, v = yv(d); r = dl(y, v)
    return dict(rows=len(y), sources=int(d.src.nunique()), pooled=expit(r["mu"]),
                lo=expit(r["mu"]-1.96*r["se"]), hi=expit(r["mu"]+1.96*r["se"]),
                I2=r["I2"], tau2=r["tau2"],
                min_rate=float((d.k/d.n).min()), max_rate=float((d.k/d.n).max()),
                median_rate=float((d.k/d.n).median()))


def metareg(d, designs=("A", "B", "C", "F")):
    """Share of between-row heterogeneity explained by design
    (method-of-moments residual tau^2 against an intercept-only model)."""
    d = d[d.design.isin(designs)]
    y, v = yv(d); w = 1/v
    tau0 = dl(y, v)["tau2"]
    X = np.column_stack([np.ones(len(d))] + [(d.design.values == g).astype(float) for g in designs[1:]])
    W = np.diag(w); XtWX_inv = np.linalg.inv(X.T @ W @ X)
    b = XtWX_inv @ X.T @ W @ y; res = y - X @ b
    QE = (w*res**2).sum(); p = X.shape[1]
    trP = w.sum() - np.trace(XtWX_inv @ X.T @ W @ W @ X)
    tau1 = max(0.0, (QE-(len(y)-p))/trP)
    return dict(tau2_null=tau0, tau2_design=tau1, rows=len(d),
                explained=max(0.0, 1-tau1/tau0) if tau0 > 0 else np.nan)


def explained(d):
    return metareg(d)["explained"] if d[d.design.isin(MAIN)].design.nunique() == 4 else np.nan


def boot(d, fn):
    """Percentile interval from resampling whole sources with replacement."""
    srcs = d.src.unique(); groups = {s: d[d.src == s] for s in srcs}; vals = []
    for _ in range(B_RESAMPLES):
        bd = pd.concat([groups[s] for s in rng.choice(srcs, size=len(srcs), replace=True)], ignore_index=True)
        try:
            vals.append(fn(bd))
        except Exception:
            vals.append(np.nan)
    vals = np.array(vals, float); vals = vals[~np.isnan(vals)]
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def kappa(a, b):
    a, b = np.asarray(a), np.asarray(b); po = (a == b).mean()
    pe = sum((a == c).mean()*(b == c).mean() for c in set(a) | set(b))
    return (po-pe)/(1-pe) if pe < 1 else np.nan


summary = []
def add(metric, cond, value, lo=np.nan, hi=np.nan, n=np.nan):
    summary.append(dict(metric=metric, condition=cond, value=value, ci_low=lo, ci_high=hi, n=n))

# ---------- pooled rate by design ----------
names = {"A": "Every examined item judged", "B": "Only flagged items inspected (lower bound)",
         "C": "Only model-failed items inspected", "F": "Automated auditor",
         "D": "Selection not stated", "E": "Precision among flagged items"}
exp01 = []
for g in ["B", "F", "A", "C", "D", "E"]:
    d = df[df.design == g]; r = pooled(d); r["design"] = g; r["label"] = names[g]
    r["boot_lo"], r["boot_hi"] = boot(d, lambda bd: pooled(bd)["pooled"]) if d.src.nunique() >= 3 else (np.nan, np.nan)
    exp01.append(r)
    add("pooled defect rate", f"design {g}", r["pooled"], r["lo"], r["hi"], r["rows"])
    add("pooled defect rate, source-cluster bootstrap interval", f"design {g}", r["pooled"], r["boot_lo"], r["boot_hi"], r["rows"])
    add("I2 percent", f"design {g}", r["I2"], n=r["rows"])
exp01 = pd.DataFrame(exp01); exp01.to_csv(f"{out_dir}/pooled_by_design.csv", index=False)

# ---------- heterogeneity explained by design ----------
mr = metareg(df)
e_lo, e_hi = boot(df[df.design.isin(MAIN)], explained)
add("share of between-row heterogeneity explained by design", "designs A,B,C,F", mr["explained"], e_lo, e_hi, mr["rows"])

# ---------- agreement between the two design codings ----------
agree = int((df.design_first == df.design_second).sum())
k_lo, k_hi = boot(df, lambda bd: kappa(bd.design_first, bd.design_second))
kap = kappa(df.design_first, df.design_second)
add("rows on which the two codings agree", "all rows", agree, n=len(df))
add("Cohen's kappa between the two codings (source-cluster bootstrap interval)", "all rows", kap, k_lo, k_hi, len(df))
dis = df[df.design_first != df.design_second]
pd.crosstab(df.design_first, df.design_second).to_csv(f"{out_dir}/coding_agreement.csv")

# ---------- sensitivity ----------
sens = []
def sens_run(tag, d):
    row = dict(run=tag, rows=int(d.design.isin(MAIN).sum()))
    for g in "BFAC":
        dd = d[d.design == g]; row[f"pooled_{g}"] = pooled(dd)["pooled"] if len(dd) else np.nan
    row["explained"] = explained(d); sens.append(row)

def recode(rows=None, to=None, source=None, column=None):
    d = df.copy()
    if column: d["design"] = d[column]
    elif source: d.loc[d.src == source, "design"] = to
    else: d.loc[d.row_id.isin(rows), "design"] = to
    return d

sens_run("all rows", df)
sens_run("without derived counts", df[df.count_derived != "yes"])
sens_run("optimisation rows coded B (as in v3)", recode(source="SRC-0128", to="B"))
sens_run("first coding, before the second pass (v3)", recode(column="design_first"))
sens_run("second (blind) coding for every row", recode(column="design_second"))
sens_run("CritPt revision coded D", recode(rows=["R66"], to="D"))
sens_run("LLM-written random-sample audit coded A (as in v3)", recode(rows=["R61"], to="A"))
if "second_coding_confidence" in df.columns:
    sens_run("without rows marked low confidence in the second coding", df[df.second_coding_confidence != "low"])
sens_run("without stratum-only and convenience rows", df[~df.row_id.isin(["R48", "R72", "R74"])])
sens_run("two LLM-assisted sample audits coded A (as in v1)", recode(rows=["R62", "R64"], to="A"))
loo = []
for s in df.src.unique():
    d = df[df.src != s]; r = dict(left_out=s, explained=explained(d))
    for g in "BFAC":
        dd = d[d.design == g]; r[f"pooled_{g}"] = pooled(dd)["pooled"] if len(dd) else np.nan
    loo.append(r)
loo = pd.DataFrame(loo); loo.to_csv(f"{out_dir}/leave_one_source_out.csv", index=False)
cols = ["pooled_B", "pooled_F", "pooled_A", "pooled_C", "explained"]
sens += [dict(run="leave-one-source-out: min", **loo[cols].min().to_dict()),
         dict(run="leave-one-source-out: max", **loo[cols].max().to_dict())]
sens = pd.DataFrame(sens); sens.to_csv(f"{out_dir}/sensitivity.csv", index=False)
runs = sens[~sens.run.str.startswith("leave-one")]
order_sens = bool(((runs.pooled_B < runs.pooled_A) & (runs.pooled_A < runs.pooled_C)).all())
order_loo = bool(((loo.pooled_B < loo.pooled_A) & (loo.pooled_A < loo.pooled_C)).all())
add("leave-one-source-out range of share explained", "designs A,B,C,F", mr["explained"], loo.explained.min(), loo.explained.max(), len(loo))

# ---------- the same benchmark audited more than once ----------
unit_mismatch = {"R37", "R44", "R45"}; version_mismatch = {"R64", "R70", "R65", "R71"}
pairs = []
for key, g in df[df.benchmark_key != ""].groupby("benchmark_key"):
    for (_, a), (_, b) in itertools.combinations(g.iterrows(), 2):
        ra, rb = a.k/a.n, b.k/b.n; reason = []
        if a.src == b.src: reason.append("same source")
        if {a.row_id, b.row_id} & unit_mismatch and key in ("BFCL v4", "CoNLL-2003 test"): reason.append("different unit")
        if {a.row_id, b.row_id} & version_mismatch: reason.append("different version")
        pairs.append(dict(benchmark=key, row1=a.row_id, row2=b.row_id, src1=a.src, src2=b.src,
                          design1=a.design, design2=b.design, rate1=ra, rate2=rb,
                          n1=int(a.n), k1=int(a.k), n2=int(b.n), k2=int(b.k),
                          ratio=max(ra, rb)/min(ra, rb), same_design=a.design == b.design,
                          concordant_20=(ra >= .2) == (rb >= .2),
                          involves_automated="F" in (a.design, b.design),
                          eligible=len(reason) == 0, exclusion="; ".join(reason)))
pairs = pd.DataFrame(pairs); pairs.to_csv(f"{out_dir}/pairs.csv", index=False)
indep = pairs[~pairs.exclusion.str.contains("same source")]
hum = indep[~indep.involves_automated]; main = hum[hum.eligible]
add("independent human pairs", "all", len(hum)); add("independent human pairs sharing a design", "all", int(hum.same_design.sum()))
add("ratio between eligible human pairs: median (interval = range)", "eligible", float(main.ratio.median()), float(main.ratio.min()), float(main.ratio.max()), len(main))
add("eligible human pairs on the same side of 20%", "eligible", int(main.concordant_20.sum()), n=len(main))
add("benchmarks with results from more than one independent source", "all", int(indep.benchmark.nunique()))

auto = indep[indep.involves_automated & (indep.design1 != indep.design2)].copy()
is1 = auto.design1 == "F"
auto["auto_over_human"] = np.where(is1, auto.rate1/auto.rate2, auto.rate2/auto.rate1)
auto["human_design"] = np.where(is1, auto.design2, auto.design1)
auto["auto_src"] = np.where(is1, auto.src1, auto.src2)
auto["auditor"] = auto.auto_src.map({"SRC-0114": "I", "SRC-0135": "II"})
auto.to_csv(f"{out_dir}/auto_vs_human.csv", index=False)
auto_auto = indep[(indep.design1 == "F") & (indep.design2 == "F")]
auto_auto.to_csv(f"{out_dir}/auto_vs_auto.csv", index=False)

def rate(r): x = df[df.row_id == r].iloc[0]; return x.k/x.n
contrasts = [("ImageNet val: flagged vs not flagged, expert review", "R49", "R48"),
             ("ImageNet val: expert review of non-flagged vs flag-then-check", "R48", "R14"),
             ("TACRED test: challenging vs control", "R73", "R74"),
             ("MedCalc-Bench: physician check of flagged vs automated flag rate", "R78", "R77")]
c6 = pd.DataFrame([dict(contrast=nm, row_high=h, row_low=l, rate_high=rate(h), rate_low=rate(l), ratio=rate(h)/rate(l)) for nm, h, l in contrasts])
c6.to_csv(f"{out_dir}/within_audit_contrasts.csv", index=False)

# ---------- what audits report ----------
flags = dict(count_derived=df.count_derived == "yes", selection_not_stated=df.selection_stated == "no",
             judge_not_described=df.judge_described == "no")
flags["any of the three"] = flags["count_derived"] | flags["selection_not_stated"] | flags["judge_not_described"]
rep = []
for name, f in flags.items():
    bysrc = df.assign(f=f).groupby("src").f.any()
    rep.append(dict(item=name, rows=int(f.sum()), of_rows=len(df), sources=int(bysrc.sum()), of_sources=len(bysrc)))
rep = pd.DataFrame(rep); rep.to_csv(f"{out_dir}/reporting_gaps.csv", index=False)

pd.DataFrame(summary).to_csv(f"{out_dir}/results-summary.csv", index=False)
json.dump(dict(input=csv_path, rows=len(df), sources=int(df.src.nunique()), bootstrap_resamples=B_RESAMPLES, seed=SEED,
               ordering_B_A_C_holds_in_every_sensitivity_run=order_sens,
               ordering_B_A_C_holds_in_every_leave_one_source_out_run=order_loo,
               numpy=np.__version__, pandas=pd.__version__),
          open(f"{out_dir}/manifest.json", "w"), indent=2)

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(f"{len(df)} rows, {df.src.nunique()} sources")
print(f"codings agree on {agree} of {len(df)} rows; kappa {kap:.2f} ({k_lo:.2f}-{k_hi:.2f}); disagreements in {dis.src.nunique()} sources")
print(exp01[["design", "rows", "sources", "pooled", "lo", "hi", "boot_lo", "boot_hi", "I2", "min_rate", "max_rate"]].round(3).to_string(index=False))
print(f"\nexplained by design: {mr['explained']:.3f} (bootstrap {e_lo:.2f}-{e_hi:.2f}; leave-one-source-out {loo.explained.min():.2f}-{loo.explained.max():.2f})")
print("\n", sens.round(3).to_string(index=False)); print("ordering B < A < C holds: sensitivity", order_sens, "| leave-one-source-out", order_loo)
print("\nHUMAN PAIRS\n", hum[["benchmark", "row1", "row2", "design1", "design2", "rate1", "rate2", "ratio", "concordant_20", "eligible", "exclusion"]].round(3).to_string(index=False))
print("\nAUTOMATED vs HUMAN\n", auto[["benchmark", "auditor", "human_design", "rate1", "rate2", "auto_over_human", "exclusion"]].round(3).to_string(index=False))
print("\nWITHIN-AUDIT CONTRASTS\n", c6.round(3).to_string(index=False)); print("\nREPORTING GAPS\n", rep.to_string(index=False))
