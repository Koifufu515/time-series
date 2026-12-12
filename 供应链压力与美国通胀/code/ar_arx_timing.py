"""Compare single GSCPI observation lags on one common sample per horizon."""
import numpy as np
import pandas as pd

from ar_arx_forecast import common_frame, comparison, paired
from task2_forecast import (GSCPI, HORIZONS, INITIAL_N, LAGS, ROOT, ols_fit, read_months,
                            select_order, table, training_at)
from task3_robustness import cw_row, holm_adjust

TIMINGS = tuple(f"gscpi_lag_{k}" for k in range(4))


def common_timing_frame(monthly, horizon):
    rows = common_frame(monthly, horizon)
    timing = pd.DataFrame({name: monthly[GSCPI].shift(k) for k, name in enumerate(TIMINGS)})
    rows = rows.join(timing)
    return rows.loc[np.isfinite(rows[list(TIMINGS)]).all(axis=1)]


def forecast_horizon(monthly, horizon):
    rows = common_timing_frame(monthly, horizon)
    initial = rows.iloc[:INITIAL_N]
    if len(initial) != INITIAL_N:
        raise ValueError("Insufficient complete training observations")
    first_origin = initial.target_month.iloc[-1]
    pd.testing.assert_frame_equal(training_at(rows, first_origin), initial)
    order, aic_scores = select_order(initial)
    ar_features = list(LAGS[:order])
    records = []
    for origin, row in rows.loc[first_origin:].iterrows():
        train = training_at(rows, origin)

        def predict(features):
            coefficients, _ = ols_fit(train, features)
            return float(np.r_[1., row[features].to_numpy(dtype=float)] @ coefficients)

        ar_prediction = predict(ar_features)
        common = dict(horizon=horizon, forecast_origin=origin, target_month=row.target_month,
                      actual=row.actual, ar_order=order, train_n=len(train),
                      train_first_origin=train.index[0], train_last_origin=train.index[-1],
                      train_last_target_month=train.target_month.iloc[-1])
        for k, timing in enumerate(TIMINGS):
            records.extend([
                dict(common, gscpi_lag=k, model="AR", gscpi_month=None, prediction=ar_prediction),
                dict(common, gscpi_lag=k, model="ARX", gscpi_month=origin-k,
                     prediction=predict([*ar_features, timing])),
            ])
    if not records:
        raise ValueError("No eligible evaluation dates")
    return pd.DataFrame(records), aic_scores


def evaluate(forecasts):
    metrics, tests = [], []
    for (h, k), group in forecasts.groupby(["horizon", "gscpi_lag"]):
        panel = paired(group)
        metrics.extend(dict(row, horizon=h, gscpi_lag=k) for row in comparison(panel))
        tests.append(cw_row(panel.actual, panel.AR, panel.ARX, h, gscpi_lag=k,
                            restricted_model="AR", unrestricted_model="ARX"))
    tests = pd.DataFrame(tests)
    tests["holm_p"] = holm_adjust(tests.p_value_one_sided)
    return pd.DataFrame(metrics), tests


def config(forecasts, aic_scores):
    rows = []
    first_spec = forecasts.loc[forecasts.gscpi_lag.eq(0) & forecasts.model.eq("AR")]
    for h, grp in first_spec.groupby("horizon"):
        a, b = grp.iloc[0], grp.iloc[-1]
        rows.append([h, a.ar_order, a.train_first_origin, a.train_last_origin,
                     a.train_first_origin + h, a.train_last_target_month, a.forecast_origin,
                     b.forecast_origin, a.target_month, b.target_month, len(grp), a.train_n, b.train_n])
    description = """# GSCPI timing experiment

Each ARX uses exactly one GSCPI level from calendar month t − k, where k = 0, 1, 2, 3 and t is the forecast origin. The common sample requires six inflation regressors, all four GSCPI levels and the realized target at t + h. AR and all ARX specifications share each expanding training window and forecast date. For each horizon, AIC selects the AR order from 1 to 6 using the first 180 complete records. That order is fixed across the AR and four ARX specifications and throughout out-of-sample estimation. Estimation uses OLS, with target month no later than t for every training row. Clark–West uses the right tail and calendar-month Bartlett HAC with bandwidth h − 1. One Holm family contains all 12 comparisons.

""" + table(["Horizon", "AR order", "Initial feature start", "Initial feature end",
             "Initial target start", "Initial target end", "First origin", "Last origin",
             "First target", "Last target", "Paired forecasts", "First train N", "Last train N"], rows)
    selections = [int(first_spec.loc[first_spec.horizon.eq(h), "ar_order"].iloc[0])
                  for h in HORIZONS]
    aic_rows = [[h, *(f"{score:.6f}" for _, score in aic_scores[h]), order]
                for h, order in zip(HORIZONS, selections)]
    return description + "\n\n## Initial-sample AIC\n\n" + table(
        ["Horizon", *(f"AR({p})" for p in range(1, 7)), "Selected order"], aic_rows) + "\n"


def timing_table(metrics, tests):
    arx = metrics.loc[metrics.model.eq("ARX")].set_index(["horizon", "gscpi_lag"])
    rows = []
    for c in tests.itertuples(index=False):
        m = arx.loc[c.horizon, c.gscpi_lag]
        rows.append([f"{c.horizon} month" + ("s" if c.horizon != 1 else ""),
                     "$G_t$" if not c.gscpi_lag else f"$G_{{t-{c.gscpi_lag}}}$",
                     c.n, f"{m.rmse_improvement_pct:.2f}%", f"{m.mae_improvement_pct:.2f}%",
                     f"{c.cw_stat:.3f}", f"{c.p_value_one_sided:.4f}", f"{c.holm_p:.4f}"])
    return table(["Horizon", "GSCPI timing", "N", "RMSE gain", "MAE gain", "CW", "Raw p", "Holm p"], rows)


def main():
    monthly = read_months(ROOT / "data/monthly.csv")
    runs = {h: forecast_horizon(monthly, h) for h in HORIZONS}
    forecasts = pd.concat([frame for frame, _ in runs.values()], ignore_index=True)
    metrics, tests = evaluate(forecasts)
    for name, frame in [("forecasts", forecasts), ("metrics", metrics), ("cw", tests)]:
        frame.to_csv(ROOT / f"data/processed/ar_arx_timing_{name}.csv", index=False)
    (ROOT / "reports/ar_arx_timing_config.md").write_text(
        config(forecasts, {h: scores for h, (_, scores) in runs.items()}), encoding="utf-8")
    print(timing_table(metrics, tests))


if __name__ == "__main__":
    main()
