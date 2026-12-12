"""Independently rebuild the timing experiment and reconcile its saved artifacts."""
from math import erfc, sqrt
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parents[1]


def rebuild(monthly, h):
    start, end = pd.Period("1997-09", "M"), pd.Period("2026-09", "M")
    inflation = monthly.pce_goods_mom_pct
    pressure = monthly.gscpi
    dates, inputs, labels = [], [], []
    for s in pd.period_range(start, end-h, freq="M"):
        x = [1., *(inflation[s-i] for i in range(6)), *(pressure[s-k] for k in range(4))]
        y = inflation[s+h]
        if np.isfinite([*x, y]).all():
            dates.append(s)
            inputs.append(x)
            labels.append(y)
    x, y = np.array(inputs), np.array(labels)
    origins = pd.PeriodIndex(dates)
    targets = origins + h
    # statsmodels counts regressors (including the intercept) in AIC. Add
    # the variance parameter to match the Gaussian likelihood convention.
    scores = [sm.OLS(y[:180], x[:180, :order+1]).fit().aic + 2 for order in range(1, 7)]
    p = int(np.argmin(scores)) + 1
    first = targets[179]
    records = []
    for i, t in enumerate(origins):
        if t < first:
            continue
        eligible = targets <= t
        n = int(eligible.sum())
        assert n >= 180 and targets[eligible].max() <= t
        base = list(range(p + 1))
        ar = x[i, base] @ sm.OLS(y[eligible], x[eligible][:, base]).fit().params
        for k in range(4):
            extended = [*base, 7+k]
            arx = x[i, extended] @ sm.OLS(y[eligible], x[eligible][:, extended]).fit().params
            common = dict(horizon=h, forecast_origin=str(t), target_month=str(t+h),
                          actual=y[i], ar_order=p, train_n=n, train_first_origin=str(origins[0]),
                          train_last_origin=str(origins[eligible][-1]),
                          train_last_target_month=str(targets[eligible][-1]), gscpi_lag=k)
            records.extend([
                dict(common, model="AR", gscpi_month=np.nan, prediction=ar),
                dict(common, model="ARX", gscpi_month=str(t-k), prediction=arx),
            ])
    return pd.DataFrame(records), scores


def recompute(forecasts):
    metrics, tests = [], []
    for (h, k), group in forecasts.groupby(["horizon", "gscpi_lag"]):
        predictions = group.pivot(index="target_month", columns="model", values="prediction")
        actual = group.loc[group.model.eq("AR")].set_index("target_month").actual
        error = predictions.rsub(actual, axis=0)
        rmse, mae = (error**2).mean()**.5, error.abs().mean()
        start, end = error.index[[0, -1]]
        for model in ("AR", "ARX"):
            metrics.append(dict(horizon=h, gscpi_lag=k, model=model, n=len(error),
                                first_target=start, last_target=end, rmse=rmse[model],
                                mae=mae[model], mean_error=error[model].mean(),
                                rmse_improvement_pct=100*(1-rmse[model]/rmse.AR),
                                mae_improvement_pct=100*(1-mae[model]/mae.AR)))
        loss = error.AR**2 - error.ARX**2 + (predictions.AR - predictions.ARX)**2
        center = loss - loss.mean()
        center.index = pd.PeriodIndex(center.index, freq="M")
        lrv = (center**2).mean()
        for j in range(1, h):
            shifted = center.copy()
            shifted.index += j
            lrv += 2 * (1-j/h) * (center * shifted).sum() / len(loss)
        stat = loss.mean() / sqrt(lrv/len(loss))
        tests.append(dict(horizon=h, gscpi_lag=k, n=len(loss), target_start=start,
                          target_end=end, hac_lag=h-1, mean_adjusted_loss_diff=loss.mean(),
                          cw_stat=stat, p_value_one_sided=erfc(stat/sqrt(2))/2,
                          restricted_model="AR", unrestricted_model="ARX"))
    tests = pd.DataFrame(tests)
    assert len(tests) == 12
    tests["holm_p"] = multipletests(tests.p_value_one_sided, method="holm")[1]
    return pd.DataFrame(metrics), tests


def check_equal(saved, expected):
    pd.testing.assert_frame_equal(saved, expected[saved.columns], atol=1e-12, rtol=1e-12)


def main():
    monthly = pd.read_csv(ROOT / "data/monthly.csv").set_index("month")
    monthly.index = pd.PeriodIndex(monthly.index, freq="M")
    data = ROOT / "data/processed"
    saved = pd.read_csv(data / "ar_arx_timing_forecasts.csv")
    config = (ROOT / "reports/ar_arx_timing_config.md").read_text()
    independent = []
    for h, audited_order in [(1, 2), (3, 1), (6, 1)]:
        expected, scores = rebuild(monthly, h)
        p = int(np.argmin(scores)) + 1
        assert p == audited_order, f"h={h}: AIC selected {p}, expected {audited_order}; investigate"
        print(f"h={h}: " + ", ".join(f"{value:.6f}" for value in scores) + f" -> AR({p})")
        score_row = [h, *(f"{value:.6f}" for value in scores), p]
        assert "| " + " | ".join(map(str, score_row)) + " |" in config
        independent.append(expected)
        base = expected.loc[expected.gscpi_lag.eq(0) & expected.model.eq("AR")]
        a, b = base.iloc[0], base.iloc[-1]
        first_label = pd.Period(a.train_first_origin, freq="M") + h
        values = [h, p, a.train_first_origin, a.train_last_origin, first_label,
                  a.train_last_target_month, a.forecast_origin, b.forecast_origin,
                  a.target_month, b.target_month, len(base), a.train_n, b.train_n]
        assert "| " + " | ".join(map(str, values)) + " |" in config

        cutoff = pd.Period(a.forecast_origin, freq="M") + 18
        mutated = monthly.copy()
        mutated.loc[mutated.index > cutoff, ["gscpi", "pce_goods_mom_pct"]] += 31.
        changed, changed_scores = rebuild(mutated, h)
        np.testing.assert_array_equal(scores, changed_scores)
        unaffected = expected.columns.drop("actual")
        check_equal(expected.loc[expected.forecast_origin.le(str(cutoff)), unaffected].reset_index(drop=True),
                    changed.loc[changed.forecast_origin.le(str(cutoff)), unaffected].reset_index(drop=True))
    check_equal(saved, pd.concat(independent, ignore_index=True))
    metrics, tests = recompute(saved)
    for name, frame in [("metrics", metrics), ("cw", tests)]:
        check_equal(pd.read_csv(data / f"ar_arx_timing_{name}.csv"), frame)
    print(f"Verified {len(saved)} forecast records, {len(metrics)} metric rows, "
          f"and {len(tests)} one-sided Clark–West tests in one Holm family.")
    print("Independent fits, calendar cutoffs, metadata, configuration and future-data invariance agree.")


if __name__ == "__main__":
    main()
