"""Independently reconstruct final forecasts, then audit statistics from the published CSV."""
from math import erfc, sqrt
from pathlib import Path
import re

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parents[1]
SCENARIOS = ("expanding_level", "expanding_difference", "rolling_level")
HORIZONS = (1, 3, 6)
MODELS = ("AR", "ARX")
KEPT_COLUMNS = ("ar_order", "train_n", "train_first_origin", "train_last_origin", "train_last_target_month")
KEY = ["scenario", "horizon", "model", "forecast_origin", "target_month"]


def rebuild(monthly, horizon, scenario):
    """Fit by a separate OLS implementation using explicit calendar offsets."""
    start, end = (pd.Period(x, freq="M") for x in ("1997-09", "2026-09"))
    inflation, pressure = monthly.pce_goods_mom_pct, monthly.gscpi
    rows = {}
    for s in pd.period_range(start, end - horizon, freq="M"):
        g = pressure[s]
        if scenario == "expanding_difference":
            g -= pressure[s - 1]
        x = [1., *(inflation[s - j] for j in range(6)), g]
        y = inflation[s + horizon]
        if np.isfinite([*x, y]).all():
            rows[s] = (x, y)
    dates = list(rows)
    design = np.array([rows[s][0] for s in dates])
    response = np.array([rows[s][1] for s in dates])
    initial_stop = 180
    aic = [sm.OLS(response[:initial_stop], design[:initial_stop, :p+1]).fit().aic + 2
           for p in range(1, 7)]
    p = int(np.argmin(aic)) + 1
    first_origin = dates[initial_stop - 1] + horizon
    targets = np.array([(s + horizon).ordinal for s in dates])
    pos = np.searchsorted(targets, [s.ordinal for s in dates], side="right")
    result = []
    for i, s in enumerate(dates):
        if s < first_origin:
            continue
        stop = pos[i]
        begin = stop - 180 if scenario == "rolling_level" else 0
        assert dates[stop - 1] + horizon <= s
        for model in MODELS:
            indexes = list(range(p + 1)) + ([-1] if model == "ARX" else [])
            x = design[begin:stop, :][:, indexes]
            coef = sm.OLS(response[begin:stop], x).fit().params
            result.append(dict(zip(KEY + ["actual", "prediction", *KEPT_COLUMNS],
                                   [scenario, horizon, model, str(s), str(s+horizon), response[i],
                                    design[i, indexes] @ coef, p, stop-begin, str(dates[begin]),
                                    str(dates[stop-1]), str(dates[stop-1]+horizon)])))
    return result, aic


def verify_config(config, horizon, scenario, aic):
    header = f"## {scenario} · h={horizon}"
    section = config.split(header + "\n", 1)[1].split("\n## ", 1)[0]
    displayed = re.findall(r"^\| ([1-6]) \| (-?\d+\.\d+) \|$", section, re.M)
    assert [int(p) for p, _ in displayed] == list(range(1, 7))
    np.testing.assert_allclose([float(a) for _, a in displayed], aic, atol=5.1e-7, rtol=0)


def recompute(forecasts):
    metrics, tests = [], []
    for (scenario, h), group in forecasts.groupby(["scenario", "horizon"], sort=False):
        frames = [group.loc[group.model.eq(m)].set_index("target_month", verify_integrity=True)
                  for m in MODELS]
        ar, arx = frames
        pd.testing.assert_frame_equal(ar.drop(columns=["prediction", "model"]),
                                      arx.drop(columns=["prediction", "model"]))
        e = pd.DataFrame({"AR": ar.actual - ar.prediction, "ARX": ar.actual - arx.prediction})
        periods = {"Full": e}
        if scenario == "expanding_level":
            periods["Pre-2020"] = e[e.index < "2020-01"]
            periods["2020-onward"] = e[e.index >= "2020-01"]
        for period, rows in periods.items():
            rmse, mae = np.sqrt(rows.pow(2).mean()), rows.abs().mean()
            for m in MODELS:
                metrics.append(dict(scenario=scenario, horizon=h, period=period, model=m, n=len(rows),
                                    first_target=rows.index[0], last_target=rows.index[-1],
                                    rmse=rmse[m], mae=mae[m], mean_error=rows[m].mean(),
                                    rmse_improvement_pct=100*(1-rmse[m]/rmse.AR),
                                    mae_improvement_pct=100*(1-mae[m]/mae.AR)))
        loss = e.AR.pow(2) - e.ARX.pow(2) + (ar.prediction - arx.prediction).pow(2)
        months = pd.PeriodIndex(loss.index, freq="M").asi8
        mean, n = loss.mean(), len(loss)
        centered = dict(zip(months, loss - mean))
        gamma = [sum(v * centered[t-k] for t, v in centered.items() if t-k in centered)/n
                 for k in range(h)]
        variance = gamma[0] + 2 * sum((1-k/h)*gamma[k] for k in range(1,h))
        statistic = mean / sqrt(variance / n)
        tests.append(dict(scenario=scenario, restricted_model="AR", unrestricted_model="ARX", horizon=h,
                          n=n, target_start=e.index[0], target_end=e.index[-1], hac_lag=h-1,
                          mean_adjusted_loss_diff=mean, cw_stat=statistic,
                          p_value_one_sided=erfc(statistic / sqrt(2))/2))
    tests = pd.DataFrame(tests)
    for _, group in tests.groupby("scenario"):
        tests.loc[group.index, "holm_p"] = multipletests(group.p_value_one_sided, method="holm")[1]
    return pd.DataFrame(metrics), tests



def verify_report(report, forecasts, metrics, tests):
    """Compare the forecast, full-sample, subgroup and sensitivity tables to independent data."""
    rows = {tuple(cell.strip() for cell in line.strip("|").split("|"))
            for line in report.splitlines() if line.startswith("| ")}
    def check(*cells):
        row = tuple(map(str, cells))
        assert row in rows, row

    groups = metrics.set_index(["scenario", "period", "horizon", "model"])
    by_spec = tests.set_index(["scenario", "horizon"])
    primary = "expanding_level"
    for h in HORIZONS:
        forecast = forecasts.query("scenario == @primary and horizon == @h and model == 'AR'")
        a, b = forecast.iloc[0], forecast.iloc[-1]
        check(h, a.ar_order, a.forecast_origin, a.target_month, b.target_month, len(forecast), b.train_n)
        for model in MODELS:
            m = groups.loc[primary, "Full", h, model]
            check(h, model, f"{m.rmse:.4f}", f"{m.mae:.4f}", f"{m.mean_error:+.4f}",
                  f"{m.rmse_improvement_pct:+.2f}%", f"{m.mae_improvement_pct:+.2f}%")
        c = by_spec.loc[primary, h]
        check(h, int(c.n), int(c.hac_lag), f"{c.mean_adjusted_loss_diff:.5f}", f"{c.cw_stat:.3f}",
              f"{c.p_value_one_sided:.4f}", f"{c.holm_p:.4f}")
        for spec, period, label in [(primary, "Pre-2020", "2020 年前"),
                                    (primary, "2020-onward", "2020 年起"),
                                    ("expanding_difference", "Full", "扩展月差"),
                                    ("rolling_level", "Full", "滚动水平")]:
            ar, arx = (groups.loc[spec, period, h, m] for m in MODELS)
            main_cells = (h, label, int(ar.n), f"{ar.rmse:.4f}", f"{arx.rmse:.4f}",
                          f"{arx.rmse_improvement_pct:+.2f}%", f"{arx.mae_improvement_pct:+.2f}%")
            if spec == primary:
                check(*main_cells)
            else:
                check(*main_cells, f"{by_spec.loc[spec, h].holm_p:.4f}")


def main():
    monthly = pd.read_csv(ROOT / "data/monthly.csv").set_index("month")
    monthly.index = pd.PeriodIndex(monthly.index, freq="M")
    price = monthly.pce_goods_index
    np.testing.assert_allclose(monthly.pce_goods_mom_pct, 100*(price/price.shift()-1),
                               atol=2e-12, rtol=2e-11, equal_nan=True)
    data = ROOT / "data/processed"
    config = (ROOT / "reports/ar_arx_model_config.md").read_text(encoding="utf-8")
    observed = pd.read_csv(data / "ar_arx_forecasts.csv")
    expected = []
    for scenario in SCENARIOS:
        for horizon in HORIZONS:
            records, scores = rebuild(monthly, horizon, scenario)
            expected.extend(records)
            verify_config(config, horizon, scenario, scores)
    expected = pd.DataFrame(expected)
    pd.testing.assert_frame_equal(observed, expected[observed.columns], atol=1e-12, rtol=1e-12)
    metrics, cw = recompute(observed)
    for name, actual in (("metrics", metrics), ("cw", cw)):
        saved = pd.read_csv(data / f"ar_arx_{name}.csv")
        pd.testing.assert_frame_equal(saved, actual[saved.columns], atol=1e-12, rtol=1e-12)
    verify_report((ROOT / "reports/final_report.md").read_text(encoding="utf-8"), observed, metrics, cw)
    print(f"复现 {len(observed)} 条模型预测记录、{len(metrics)} 条误差记录、{len(cw)} 项 CW 检验。")
    print("| h | N | 阶数 | HAC | AR / ARX RMSE | AR / ARX MAE | AR / ARX ME | RMSE 改善 | MAE 改善 | CW | 单侧 p | Holm p |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for h in HORIZONS:
        comparison = metrics.query("scenario == 'expanding_level' and period == 'Full' and horizon == @h")
        a, x = list(comparison.itertuples(index=False))
        c = cw.query("scenario == 'expanding_level' and horizon == @h").iloc[0]
        order = observed.query("scenario == 'expanding_level' and horizon == @h").ar_order.iloc[0]
        print(f"| {h} | {c.n} | {order} | {c.hac_lag} | {a.rmse:.4f} / {x.rmse:.4f} | "
              f"{a.mae:.4f} / {x.mae:.4f} | {a.mean_error:+.4f} / {x.mean_error:+.4f} | "
              f"{x.rmse_improvement_pct:.2f}% | {x.mae_improvement_pct:.2f}% | "
              f"{c.cw_stat:.3f} | {c.p_value_one_sided:.4f} | {c.holm_p:.4f} |")


if __name__ == "__main__":
    main()
