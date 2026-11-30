"""Generate the final two-model paper from the delivered results."""
from pathlib import Path
import re
import subprocess

import pandas as pd

from ar_arx_forecast import HORIZONS, ROOT, table
from xmu_thesis_render import MATH_NUMBER, WORD_FONTS, render

FORMULAS = {
    "target": (r'pi_t = 100 (frac(P_t, P_(t-1)) - 1)',
               r'\pi_t=100\left(\frac{P_t}{P_{t-1}}-1\right)'),
    "ar": (r'pi_(t+h) = alpha_h^("AR") + sum_(i=0)^(p_h - 1) phi_(h,i)^("AR") pi_(t-i) + epsilon_(h,t+h)^("AR")',
           r'\pi_{t+h}=\alpha_h^{\mathrm{AR}}+\sum_{i=0}^{p_h-1}\phi_{h,i}^{\mathrm{AR}}\pi_{t-i}+\varepsilon_{h,t+h}^{\mathrm{AR}}'),
    "arx": (r'pi_(t+h) = alpha_h^("ARX") + sum_(i=0)^(p_h - 1) phi_(h,i)^("ARX") pi_(t-i) + beta_h G_t + epsilon_(h,t+h)^("ARX")',
            r'\pi_{t+h}=\alpha_h^{\mathrm{ARX}}+\sum_{i=0}^{p_h-1}\phi_{h,i}^{\mathrm{ARX}}\pi_{t-i}+\beta_hG_t+\varepsilon_{h,t+h}^{\mathrm{ARX}}'),
    "aic": (r'"AIC"_h(p) = n (ln(2 pi) + 1 + ln("RSS"_h(p)/n)) + 2(p+2)',
            r'\mathrm{AIC}_h(p)=n\left[\ln(2\pi)+1+\ln\left(\mathrm{RSS}_h(p)/n\right)\right]+2(p+2)'),
    "metrics": (r'"RMSE" = sqrt(frac(sum_t e_t^2,N)), quad "MAE" = frac(sum_t abs(e_t),N), quad "ME" = frac(sum_t e_t,N)',
                r'\mathrm{RMSE}=\sqrt{\frac{\sum_t e_t^2}{N}},\quad \mathrm{MAE}=\frac{\sum_t |e_t|}{N},\quad \mathrm{ME}=\frac{\sum_t e_t}{N}'),
    "cw": (r'd_t = e_("AR",t)^2 - e_("ARX",t)^2 + (hat(y)_("AR",t)-hat(y)_("ARX",t))^2',
           r'd_t=e_{\mathrm{AR},t}^2-e_{\mathrm{ARX},t}^2+(\hat y_{\mathrm{AR},t}-\hat y_{\mathrm{ARX},t})^2'),
    "hac": (r'Z_("CW") = frac(overline(d), sqrt(hat(Omega)/N)), quad hat(Omega) = hat(gamma)_0 + 2 sum_(k=1)^(h-1) (1-k/h) hat(gamma)_k',
            r'Z_{\mathrm{CW}}=\frac{\bar d}{\sqrt{\hat\Omega/N}},\quad \hat\Omega=\hat\gamma_0+2\sum_{k=1}^{h-1}(1-k/h)\hat\gamma_k'),
    "difference": (r'Delta G_t = G_t - G_(t-1)', r'\Delta G_t=G_t-G_{t-1}'),
}
LABEL = {"pce_goods_mom_pct": "商品 PCE 月环比", "gscpi": "GSCPI 水平", "gscpi_change_sd": "GSCPI 月差"}
SCENARIO = {"expanding_difference": "扩展月差", "rolling_level": "滚动水平"}


def fields():
    data = ROOT / "data/processed"
    stats = pd.read_csv(data / "task1_descriptive.csv")
    stats = stats.loc[stats.series.isin(list(LABEL)[:2]), ["period", "series", "n", "mean", "sd", "min",
                                                        "max", "lag1_r"]]
    period_labels = {"Full": "全期", "1997–2019": "2020 年前", "2020 onward": "2020 年起"}
    stats_rows = [
        [period_labels[row.period], LABEL[row.series], row.n, f"{row.mean:.3f}", f"{row.sd:.3f}",
         f"{row.min:.3f}", f"{row.max:.3f}", f"{row.lag1_r:.3f}"]
        for row in stats.itertuples(index=False)
    ]
    stationarity = pd.read_csv(data / "task1_stationarity.csv", keep_default_na=False)
    stationarity = stationarity.loc[stationarity.series.isin(LABEL) & stationarity.period.eq("Full")]
    diag = [[LABEL[r.series], r.n, f"{r.adf_stat:.3f}", f"{r.adf_p:.4g}",
             f"{r.kpss_stat:.3f}", f"{r.kpss_p_bound}{r.kpss_p:.3f}"]
            for r in stationarity.itertuples(index=False)]
    leads = pd.read_csv(data / "task1_gscpi_leads.csv")
    leads = leads.loc[leads.series.eq("pce_goods_mom_pct") & leads.lead_months.isin((0, *HORIZONS))]
    lead_rows = [[r.lead_months, period_labels[r.period], r.n, f"{r.r:.3f}"]
                 for r in leads.itertuples(index=False)]
    metrics = pd.read_csv(data / "ar_arx_metrics.csv").set_index(["scenario", "period", "horizon", "model"])
    tests = pd.read_csv(data / "ar_arx_cw.csv").set_index(["scenario", "horizon"])
    predictions = pd.read_csv(data / "ar_arx_forecasts.csv")
    primary = "expanding_level"
    sample = predictions.loc[predictions.scenario.eq(primary) & predictions.model.eq("AR")]
    sample_rows = [[h, a.ar_order, a.forecast_origin, a.target_month, b.target_month, len(group), b.train_n]
                   for h, group in sample.groupby("horizon")
                   for a, b in [(group.iloc[0], group.iloc[-1])]]
    results, inference, splits, robustness = [], [], [], []
    for h in HORIZONS:
        a, x = (metrics.loc[primary, "Full", h, m] for m in ("AR", "ARX"))
        c = tests.loc[primary, h]
        for m, r in [("AR", a), ("ARX", x)]:
            results.append([h, m, f"{r.rmse:.4f}", f"{r.mae:.4f}", f"{r.mean_error:+.4f}",
                            f"{r.rmse_improvement_pct:+.2f}%", f"{r.mae_improvement_pct:+.2f}%"])
        inference.append([h, int(c.n), int(c.hac_lag), f"{c.mean_adjusted_loss_diff:.5f}",
                          f"{c.cw_stat:.3f}", f"{c.p_value_one_sided:.4f}", f"{c.holm_p:.4f}"])
        for period, label in [("Pre-2020", "2020 年前"), ("2020-onward", "2020 年起")]:
            a, x = (metrics.loc[primary, period, h, m] for m in ("AR", "ARX"))
            splits.append([h, label, int(x.n), f"{a.rmse:.4f}", f"{x.rmse:.4f}",
                           f"{x.rmse_improvement_pct:+.2f}%", f"{x.mae_improvement_pct:+.2f}%"])
        for scenario, name in SCENARIO.items():
            a, x = (metrics.loc[scenario, "Full", h, m] for m in ("AR", "ARX"))
            c = tests.loc[scenario, h]
            robustness.append([h, name, int(x.n), f"{a.rmse:.4f}", f"{x.rmse:.4f}",
                               f"{x.rmse_improvement_pct:+.2f}%", f"{x.mae_improvement_pct:+.2f}%",
                               f"{c.holm_p:.4f}"])
    def series(key, digits, suffix=""):
        return "、".join(f"{metrics.loc[primary, 'Full', h, 'ARX'][key]:.{digits}f}{suffix}" for h in HORIZONS)

    return {
        "STATS": table(["时期", "序列", "N", "均值", "标准差", "最小", "最大", "一阶相关"], stats_rows),
        "LEADS": table(["领先月数", "观测时期", "配对数", "Pearson r"], lead_rows),
        "DIAGNOSTICS": table(["序列", "N", "ADF", "ADF p", "KPSS", "KPSS p"], diag),
        "SAMPLE": table(["h", "阶数", "首个起点", "首个目标", "末个目标", "预测数", "末次训练 N"], sample_rows),
        "RESULTS": table(["h", "模型", "RMSE", "MAE", "ME", "RMSE 改善", "MAE 改善"], results),
        "CW": table(["h", "N", "HAC 阶数", "平均调整差", "CW", "单侧 p", "Holm p"], inference),
        "SPLITS": table(["h", "目标时期", "N", "AR RMSE", "ARX RMSE", "RMSE 改善", "MAE 改善"], splits),
        "ROBUST": table(["h", "规格", "N", "AR RMSE", "ARX RMSE", "RMSE 改善", "MAE 改善", "Holm p"], robustness),
        "RMSE_GAIN": series("rmse_improvement_pct", 2, "%"),
        "MAE_GAIN": series("mae_improvement_pct", 2, "%"),
        "HOLM": "、".join(f"{tests.loc[(primary, h), 'holm_p']:.4f}" for h in HORIZONS),
        "COUNTS": "、".join(str(line[-2]) for line in sample_rows),
    }


def main():
    template = Path(__file__).with_name("ar_arx_report_template.md").read_text(encoding="utf-8")
    results = fields()
    for key, value in results.items():
        template = template.replace(f"@@{key}@@", value)
    if re.search(r"@@[A-Z_]+@@", template.replace("@@REFERENCE_LIST@@", "")):
        raise ValueError("Unresolved final report placeholder")
    abstract_en = (
        "This paper tests whether the Global Supply Chain Pressure Index (GSCPI) improves "
        "US personal consumption expenditures (PCE) goods inflation forecasts beyond inflation's "
        "own history. We use monthly observations from September 1997 to September 2026 and "
        "estimate direct AR and ARX forecasts at horizons of one, three and six months. ARX adds "
        "the contemporaneous GSCPI level to the same inflation regressors. Each horizon starts "
        "with 180 complete training records and expands the window monthly. Across the three "
        f"horizons, RMSE falls by {results['RMSE_GAIN'].replace('、', ', ')} and MAE falls by "
        f"{results['MAE_GAIN'].replace('、', ', ')}. Holm-adjusted one-sided Clark–West p-values "
        f"are {results['HOLM'].replace('、', ', ')}. The RMSE gains persist with a fixed rolling "
        "window but disappear when first differences replace the GSCPI level. The gains are "
        "larger from 2020 onward. The evaluation is pseudo-out-of-sample and indexed by observation "
        "month using a revised data snapshot.\n\n"
        "**Keywords:** goods inflation, supply chain pressure, direct multi-step forecasting, Clark–West test"
    )
    typst_source, body = render(template, FORMULAS, abstract_en)
    before_body = template.split("## 1　引言", 1)[0]
    markdown = before_body + "## Abstract\n\n" + abstract_en + "\n\n" + body
    markdown = re.sub(r"(!\[([^\]]+)\]\([^)]+\))\n(> [^\n]+)",
                      lambda m: f"**{m[2]}**\n\n{m[3]}\n\n{m[1]}", markdown)
    for number, key in enumerate(re.findall(r"@@MATH:([a-z_]+)@@", body), 1):
        markdown = markdown.replace(f"@@MATH:{key}@@",
                                    f"$$\n{FORMULAS[key][1]}\\tag{{{MATH_NUMBER[str(number)]}}}\n$$")
    reports = ROOT / "reports"
    args = ["typst", "compile", "--root", str(ROOT)]
    if WORD_FONTS.is_dir():
        args.extend(["--font-path", str(WORD_FONTS)])
    subprocess.run([*args, "-", str(reports / "final_report.pdf")],
                   input=typst_source.encode("utf-8"), check=True)
    (reports / "final_report.md").write_text(markdown, encoding="utf-8")


if __name__ == "__main__":
    main()
