"""W11 illustrative synthetic charts. No real measurement data.
Bimodal lognormal mixture, truncated >=75 um (1:2 X-T30 10px cutoff, v2).
Run: python3 research/visual-ux/make_charts.py
"""
import json, math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).parent
CUTOFF = 75.0
TITLE = "ILLUSTRATIVE SYNTHETIC DATA — not a measurement"

def sample(n, fines_frac, fines_med, fines_sig, main_med, main_sig, seed):
    rng = np.random.default_rng(seed)
    is_fines = rng.random(n) < fines_frac
    d = np.empty(n)
    d[is_fines] = rng.lognormal(math.log(fines_med), fines_sig, is_fines.sum())
    d[~is_fines] = rng.lognormal(math.log(main_med), main_sig, (~is_fines).sum())
    return d[d >= CUTOFF]  # truncation below 75 um, matching v2 labelling

def wquantile(d, w, q):
    order = np.argsort(d); ds, ws = d[order], w[order]
    cdf = np.cumsum(ws); cdf = cdf / cdf[-1]
    if q <= cdf[0]: return float(ds[0])
    if q >= cdf[-1]: return float(ds[-1])
    i = int(np.searchsorted(cdf, q))
    # log-linear interpolation in ln d between bracketing particles (v2 §7.1)
    c0, c1 = cdf[i-1], cdf[i]
    if c1 == c0: return float(ds[i])
    frac = (q - c0) / (c1 - c0)
    return float(math.exp(math.log(ds[i-1]) + frac * (math.log(ds[i]) - math.log(ds[i-1]))))

def stats(name, d):
    wv = d**3
    dn = {f"Dn{k}": round(wquantile(d, np.ones_like(d), k/100), 1) for k in (10,50,90)}
    dv = {f"Dv{k}": round(wquantile(d, wv, k/100), 1) for k in (10,50,90)}
    span = round((dv["Dv90"]-dv["Dv10"])/dv["Dv50"], 3)
    fines = round(100*float(wv[d < 100].sum()/wv.sum()), 2)
    lo, hi = 0.80*dv["Dv50"], 1.25*dv["Dv50"]
    sweet = round(100*float(wv[(d >= lo) & (d <= hi)].sum()/wv.sum()), 2)
    # Gaussian KDE on ln d, volume-weighted, Silverman nrd0 (v2 §7.3)
    y = np.log(d); w = wv / wv.sum()
    mean = float((w*y).sum()); sd = float(math.sqrt((w*(y-mean)**2).sum() / max(1- (w**2).sum(), 1e-12))) if False else float(math.sqrt((w*(y-mean)**2).sum()))
    q25, q75 = wquantile(d, wv, .25), wquantile(d, wv, .75)
    iqr = math.log(q75)-math.log(q25)
    n_eff = float((wv.sum()**2) / (wv**2).sum())
    h = 0.9 * min(sd, iqr/1.34) * n_eff**(-0.2)
    h = max(h, max(0.25*math.log(math.sqrt(2)), 0.02))  # v2 floor
    grid_y = np.linspace(math.log(CUTOFF), math.log(d.max()), 256)
    dens = np.zeros_like(grid_y)
    # chunk to bound memory
    for s in range(0, len(y), 500):
        dy = grid_y[:,None] - y[s:s+500][None,:]
        dens += (np.exp(-0.5*(dy/h)**2) * w[s:s+500][None,:]).sum(axis=1) / (h*math.sqrt(2*math.pi))
    dens /= np.trapezoid(dens, grid_y)
    out = {"sample": name, "N_generated": 4000, "N_detected_ge_75um": int(len(d)),
           "cutoff_um": CUTOFF, "cutoff_label": "10 px @1:2 (75 um)",
           **dn, **dv, "span_vol": span,
           "fines_pct_vol_lt100_of_detected": fines,
           "n_lt100": int((d < 100).sum()),
           "sweet_spot_pct_vol_0.80-1.25xDv50": sweet,
           "sweet_lo_um": round(lo,1), "sweet_hi_um": round(hi,1),
           "D32_um": round(float((d**3).sum()/(d**2).sum()),1),
           "D43_um": round(float((d**4).sum()/(d**3).sum()),1),
           "kde_bandwidth_ln_h": round(float(h),4), "kde_weighting": "volume, Gaussian on ln d",
           "kde_n_eff": round(n_eff,1), "sd_ln_d_vol_weighted": round(sd,4), "iqr_ln_d_vol_weighted": round(iqr,4)}
    return out, grid_y, dens

def cum_curve(d):
    o = np.argsort(d); ds = d[o]; w = ds**3
    return ds, np.cumsum(w)/w.sum()

def main():
    a = sample(4000, 0.25, 60, 0.45, 700, 0.35, seed=11)
    b = sample(4000, 0.20, 60, 0.45, 950, 0.35, seed=22)
    sa, gy_a, dens_a = stats("Setting A (finer)", a)
    sb, gy_b, dens_b = stats("Setting B (coarser)", b)
    for s in (sa, sb):
        print(json.dumps(s, indent=2))
    delta = round(sb["Dv50"]-sa["Dv50"],1)
    result = {"note": "ILLUSTRATIVE SYNTHETIC DATA — not a measurement. Bimodal lognormal mixture truncated >=75 um.",
              "params": {"A": {"fines_frac":0.25,"fines_med_um":60,"fines_sigma_ln":0.45,"main_med_um":700,"main_sigma_ln":0.35,"seed":11},
                         "B": {"fines_frac":0.20,"fines_med_um":60,"fines_sigma_ln":0.45,"main_med_um":950,"main_sigma_ln":0.35,"seed":22}},
              "A_setting_finer": sa, "B_setting_coarser": sb, "delta_Dv50_B_minus_A_um": delta}
    (OUT/"stats.json").write_text(json.dumps(result, indent=2)+"\n")

    # --- 03: 2-panel, Setting A ---
    fig, (ax1, ax2) = plt.subplots(1,2, figsize=(11,4.5))
    ds_sorted, cum = cum_curve(a)
    ax1.plot(ds_sorted, 100*cum, color="#2456a6", lw=1.8)
    ax1.set_xscale("log"); ax1.set_xlim(CUTOFF, ds_sorted.max()); ax1.set_ylim(0,100)
    ax1.axvspan(sa["sweet_lo_um"], sa["sweet_hi_um"], color="#f2c14e", alpha=0.35, label="Sweet spot [0.80,1.25]×Dv50")
    for k,lab in [(10,"Dv10"),(50,"Dv50"),(90,"Dv90")]:
        ax1.axvline(sa[f"Dv{k}"], color="#333333", ls="--", lw=1)
        ax1.annotate(f"{lab}={sa[f'Dv{k}']:.0f}µm", (sa[f"Dv{k}"], k*0.8), rotation=90, fontsize=8, va="bottom")
    ax1.set_xlabel("Particle diameter d (µm, log scale)"); ax1.set_ylabel("Cumulative by volume (%)")
    ax1.set_title("Cumulative by volume — Setting A (finer)"); ax1.grid(True, which="both", alpha=.25); ax1.legend(fontsize=8)
    # histogram by volume, sqrt2 bins, density per ln um + KDE
    edges = [CUTOFF]
    while edges[-1] < a.max(): edges.append(edges[-1]*math.sqrt(2))
    edges = np.array(edges); wv = a**3
    volfrac,_ = np.histogram(a, bins=edges, weights=wv); volfrac = volfrac/wv.sum()
    widths_ln = np.diff(np.log(edges)); centres = np.sqrt(edges[:-1]*edges[1:])
    ax2.bar(centres, volfrac/widths_ln, width=[c*(math.sqrt(2)-1/math.sqrt(2)) for c in centres], align="center", color="#9db8dd", edgecolor="#2456a6", label="Histogram (by volume)")
    ax2.plot(np.exp(gy_a), dens_a, color="#b03030", lw=1.8, label=f"KDE on ln d (h={sa['kde_bandwidth_ln_h']})")
    ax2.set_xscale("log"); ax2.set_xlabel("Particle diameter d (µm, log scale)"); ax2.set_ylabel("Density per ln µm")
    ax2.set_title("Volume histogram + Gaussian KDE — Setting A"); ax2.grid(True, which="both", alpha=.25); ax2.legend(fontsize=8)
    fig.suptitle(TITLE, fontsize=11, fontweight="bold")
    fig.tight_layout(rect=[0,0,1,0.93]); fig.savefig(OUT/"03-psd-chart.png", dpi=200); plt.close(fig)

    # --- 04: compare cumulative ---
    fig, ax = plt.subplots(figsize=(9,4.8))
    for d, lab, col in [(a,"Setting A (finer)","#2456a6"),(b,"Setting B (coarser)","#b03030")]:
        xs, ys = cum_curve(d); ax.plot(xs, 100*ys, label=lab, color=col, lw=1.8)
    for s,col in [(sa,"#2456a6"),(sb,"#b03030")]:
        ax.axvline(s["Dv50"], color=col, ls="--", lw=1)
    ax.set_xscale("log"); ax.set_xlim(CUTOFF, max(a.max(),b.max())); ax.set_ylim(0,100)
    ax.set_xlabel("Particle diameter d (µm, log scale)"); ax.set_ylabel("Cumulative by volume (%)")
    ax.set_title("Cumulative by volume — both settings\n"+TITLE)
    ax.annotate(f"ΔDv50 (B − A) = +{delta:.0f} µm  (A {sa['Dv50']:.0f} → B {sb['Dv50']:.0f} µm)",
                xy=(sa["Dv50"],50), xytext=(0.18,0.62), textcoords="axes fraction", fontsize=10,
                arrowprops=dict(arrowstyle="->", color="#333333"), bbox=dict(boxstyle="round", fc="white", ec="#333333"))
    ax.grid(True, which="both", alpha=.25); ax.legend()
    fig.tight_layout(); fig.savefig(OUT/"04-compare-chart.png", dpi=200); plt.close(fig)
    print(f"delta_Dv50_B_minus_A_um={delta}")

if __name__ == "__main__":
    main()
