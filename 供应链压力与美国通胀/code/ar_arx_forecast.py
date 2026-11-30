"""Direct AR/ARX forecasts and nested comparison for PCE goods inflation."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from task2_forecast import (
    BREAK, GSCPI, HORIZONS, INITIAL_N, LAGS, ROOT, SAMPLE, TARGET,
    ols_fit, read_months, select_order, table, training_at,
)
from task3_robustness import cw_row, holm_adjust

MODELS = ("AR", "ARX")
SCENARIOS = {
    "expanding_level": (False, False),
    "expanding_difference": (True, False),
    "rolling_level": (False, True),
}


def common_frame(monthly, horizon, difference=False):
    calendar = pd.period_range(*SAMPLE, freq="M", name="month")
    inflation = monthly[TARGET]
    external = monthly[GSCPI].diff() if difference else monthly[GSCPI]
    frame = pd.DataFrame({lag: inflation.shift(i) for i, lag in enumerate(LAGS)})
    frame[GSCPI] = external
    frame = frame.reindex(calendar)
    frame["target_month"] = calendar + horizon
    frame["actual"] = inflation.reindex(calendar).shift(-horizon)
    return frame.loc[np.isfinite(frame[[*LAGS, GSCPI, "actual"]]).all(axis=1)]


def run_horizon(monthly, horizon, scenario):
    difference, rolling = SCENARIOS[scenario]
    rows = common_frame(monthly, horizon, difference)
    initial = rows.iloc[:INITIAL_N]
    if len(initial) < INITIAL_N:
        raise ValueError("Fewer than 180 complete initial records")
    first_origin = initial.target_month.iloc[-1]
    pd.testing.assert_frame_equal(training_at(rows, first_origin), initial)
    order, aic = select_order(initial)
    records = []
    for origin, current in rows.loc[first_origin:].iterrows():
        train = training_at(rows, origin)
        if rolling:
            train = train.tail(INITIAL_N)
        for model in MODELS:
            columns = list(LAGS[:order]) + ([GSCPI] if model == "ARX" else [])
            coef, _ = ols_fit(train, columns)
            value = float(np.r_[1., current[columns].to_numpy(dtype=float)] @ coef)
            records.append({
                "scenario": scenario, "horizon": horizon, "model": model,
                "forecast_origin": origin, "target_month": current.target_month,
                "actual": current.actual, "prediction": value, "ar_order": order,
                "train_n": len(train), "train_first_origin": train.index[0],
                "train_last_origin": train.index[-1],
                "train_last_target_month": train.target_month.iloc[-1],
            })
    forecasts = pd.DataFrame(records)
    if forecasts.empty:
        raise ValueError("No common out-of-sample predictions")
    return forecasts, initial, aic


def paired(frame):
    columns = ["actual", "forecast_origin", "train_n", "train_first_origin",
               "train_last_origin", "train_last_target_month", "ar_order"]
    ar = frame.loc[frame.model.eq("AR")].set_index("target_month", verify_integrity=True).sort_index()
    arx = frame.loc[frame.model.eq("ARX")].set_index("target_month", verify_integrity=True).sort_index()
    pd.testing.assert_frame_equal(ar[columns], arx[columns])
    return pd.DataFrame({"actual": ar.actual, "AR": ar.prediction, "ARX": arx.prediction})


def comparison(panel):
    rows = {}
    for model in MODELS:
        error = panel.actual - panel[model]
        rows[model] = {"rmse": np.sqrt((error ** 2).mean()), "mae": error.abs().mean(),
                       "mean_error": error.mean()}
    return [
        {"model": model, "n": len(panel), "first_target": panel.index[0],
         "last_target": panel.index[-1], **scores,
         **{f"{metric}_improvement_pct": 100 * (1 - scores[metric] / rows["AR"][metric])
            for metric in ("rmse", "mae")}}
        for model, scores in rows.items()
    ]


def evaluate(forecasts):
    metrics, tests = [], []
    for (scenario, horizon), frame in forecasts.groupby(["scenario", "horizon"], sort=False):
        panel = paired(frame)
        periods = {"Full": panel}
        if scenario == "expanding_level":
            periods.update({"Pre-2020": panel.loc[panel.index < BREAK],
                            "2020-onward": panel.loc[panel.index >= BREAK]})
        for period, subset in periods.items():
            metrics.extend({"scenario": scenario, "horizon": horizon, "period": period, **row}
                           for row in comparison(subset))
        tests.append(cw_row(panel.actual, panel.AR, panel.ARX, horizon, scenario=scenario,
                            restricted_model="AR", unrestricted_model="ARX"))
    tests = pd.DataFrame(tests)
    tests["holm_p"] = tests.groupby("scenario", sort=False)["p_value_one_sided"].transform(holm_adjust)
    return pd.DataFrame(metrics), tests


def plot_forecasts(forecasts, path):
    main = forecasts.loc[forecasts.scenario.eq("expanding_level")]
    fig, axes = plt.subplots(3, 1, figsize=(11, 7), sharex=True, sharey=True, layout="constrained")
    for horizon, ax in zip(HORIZONS, axes):
        panel = paired(main.loc[main.horizon.eq(horizon)])
        dates = panel.index.to_timestamp()
        ax.plot(dates, panel.actual, color="#6b7280", lw=0.8, alpha=.65, label="Observed")
        ax.plot(dates, panel.AR, color="#23658a", lw=1, label="AR")
        ax.plot(dates, panel.ARX, color="#a24b22", lw=1, label="ARX")
        ax.axvline(BREAK.start_time, color="#64748b", linestyle=":", lw=.8)
        ax.set_title(f"h = {horizon} months   |   n = {len(panel)}", loc="left")
        ax.set_ylabel("MoM (%)")
        ax.grid(axis="y", alpha=.18)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].legend(ncols=3, frameon=False, loc="lower left")
    axes[-1].set_xlabel("Target month")
    fig.suptitle("U.S. PCE goods inflation: paired out-of-sample forecasts")
    fig.savefig(path, dpi=170)
    plt.close(fig)


def plot_cumulative_loss(forecasts, path):
    main = forecasts.loc[forecasts.scenario.eq("expanding_level")]
    fig, ax = plt.subplots(figsize=(10, 3.6), layout="constrained")
    colors = ("#23658a", "#a24b22", "#187059")
    for horizon, color in zip(HORIZONS, colors):
        panel = paired(main.loc[main.horizon.eq(horizon)])
        raw_gain = (panel.actual - panel.AR) ** 2 - (panel.actual - panel.ARX) ** 2
        ax.plot(panel.index.to_timestamp(), raw_gain.cumsum(), label=f"h = {horizon}", color=color)
    ax.axhline(0, color="#64748b", lw=.7)
    ax.axvline(BREAK.start_time, color="#64748b", linestyle=":", lw=.8)
    ax.set(title="Cumulative squared error saved by ARX", xlabel="Target month", ylabel="Squared percentage points")
    ax.grid(axis="y", alpha=.18)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    fig.savefig(path, dpi=170)
    plt.close(fig)


def write_config(path, configurations):
    parts = [
        "# AR 与 ARX 模型配置", "",
        "以日历月构造标签。两模型每次使用完全相同的完整训练行，训练标签月不晚于预测起点。",
        "比较 AIC 时固定六阶均完整的初始 180 行，方差、截距和各滞后系数计入参数个数。"
        "选中的阶数在该期限与规格内固定，正式拟合也继续沿用共同完整行掩码。"
        "滚动规格保留最近 180 条有效记录。差分规格重新确定共同初始窗口和 AIC。", "",
    ]
    for (scenario, horizon), (forecasts, initial, scores) in configurations.items():
        test = forecasts.loc[forecasts.model.eq("AR")]
        parts.extend([
            f"## {scenario} · h={horizon}", "",
            f"初始起点月 {initial.index[0]} 至 {initial.index[-1]}，"
            f"标签月 {initial.target_month.iloc[0]} 至 {initial.target_month.iloc[-1]}。",
            f"预测起点 {test.forecast_origin.iloc[0]} 至 {test.forecast_origin.iloc[-1]}，"
            f"目标月 {test.target_month.iloc[0]} 至 {test.target_month.iloc[-1]}，"
            f"共同预测数 {len(test)}，阶数 {test.ar_order.iloc[0]}，"
            f"首末训练行数 {test.train_n.iloc[0]} / {test.train_n.iloc[-1]}。", "",
            table(["p", "AIC"], [(p, f"{score:.6f}") for p, score in scores]), "",
        ])
    path.write_text("\n".join(parts), encoding="utf-8")


def main():
    monthly = read_months(ROOT / "data/monthly.csv")
    configurations = {(scenario, horizon): run_horizon(monthly, horizon, scenario)
                      for scenario in SCENARIOS for horizon in HORIZONS}
    forecasts = pd.concat([item[0] for item in configurations.values()], ignore_index=True)
    metrics, tests = evaluate(forecasts)
    for name, frame in [("forecasts", forecasts), ("metrics", metrics), ("cw", tests)]:
        frame.to_csv(ROOT / f"data/processed/ar_arx_{name}.csv", index=False)
    plot_forecasts(forecasts, ROOT / "figures/ar_arx_forecasts.png")
    plot_cumulative_loss(forecasts, ROOT / "figures/ar_arx_cumulative_loss.png")
    write_config(ROOT / "reports/ar_arx_model_config.md", configurations)


if __name__ == "__main__":
    main()
