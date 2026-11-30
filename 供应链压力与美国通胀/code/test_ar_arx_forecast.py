import math
import unittest

import numpy as np
import pandas as pd
from scipy.stats import norm
from statsmodels.stats.multitest import multipletests

from ar_arx_forecast import GSCPI, HORIZONS, ROOT, TARGET, common_frame, read_months, run_horizon


class FinalForecastTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.monthly = read_months(ROOT / "data/monthly.csv")
        processed = ROOT / "data/processed"
        cls.forecasts = pd.read_csv(processed / "ar_arx_forecasts.csv")
        cls.metrics = pd.read_csv(processed / "ar_arx_metrics.csv")
        cls.cw = pd.read_csv(processed / "ar_arx_cw.csv")

    def test_features_and_target_in_calendar_order(self):
        for h in HORIZONS:
            frame = common_frame(self.monthly, h)
            t = pd.Period("1997-09", freq="M")
            self.assertEqual(frame.at[t, "inflation_lag_5"], self.monthly.at[t - 5, TARGET])
            self.assertEqual(frame.at[t, GSCPI], self.monthly.at[t, GSCPI])
            self.assertEqual(frame.at[t, "actual"], self.monthly.at[t + h, TARGET])
            self.assertEqual(frame.at[t, "target_month"], t + h)
            difference = common_frame(self.monthly, h, difference=True)
            self.assertEqual(difference.index[0], t + 1)
            self.assertAlmostEqual(difference.at[t + 1, GSCPI],
                                   self.monthly.at[t + 1, GSCPI] - self.monthly.at[t, GSCPI])

    def test_main_restores_missing_control_months_and_orders(self):
        for h, n, p in [(1, 168, 2), (3, 164, 1), (6, 158, 1)]:
            subset = self.forecasts.query("scenario == 'expanding_level' and model == 'AR' and horizon == @h")
            self.assertEqual(len(subset), n)
            self.assertEqual(subset.ar_order.unique().tolist(), [p])
            self.assertTrue({"2025-10", "2025-11"}.issubset(subset.forecast_origin))

    def test_future_data_changes_cannot_affect_the_current_forecast(self):
        for h in HORIZONS:
            start, *_ = run_horizon(self.monthly, h, "expanding_level")
            origin = start.forecast_origin.iloc[4]
            change = self.monthly.copy()
            change.loc[change.index > origin, [TARGET, GSCPI]] += 23
            updated, *_ = run_horizon(change, h, "expanding_level")
            names = ["forecast_origin", "model", "prediction", "ar_order"]
            pd.testing.assert_frame_equal(start.loc[start.forecast_origin <= origin, names],
                                          updated.loc[updated.forecast_origin <= origin, names])

    def test_dates_pairs_and_exact_training_rows(self):
        keys = ["scenario", "horizon", "target_month"]
        indexed = self.forecasts.set_index(keys)
        ar, arx = (indexed.loc[indexed.model.eq(m)].drop(columns=["model", "prediction"]) for m in ("AR", "ARX"))
        self.assertTrue(ar.index.is_unique)
        pd.testing.assert_frame_equal(ar, arx)
        for (scenario, h), subset in self.forecasts.query("model == 'AR'").groupby(keys[:2]):
            rows = common_frame(self.monthly, h, scenario == "expanding_difference")
            self.assertEqual(subset.train_n.iloc[0], 180)
            for record in subset.itertuples(index=False):
                t = pd.Period(record.forecast_origin, freq="M")
                available = rows.loc[rows.index <= t - h]
                if scenario == "rolling_level":
                    available = available.tail(180)
                self.assertEqual(str(t+h), record.target_month)
                self.assertEqual(len(available), record.train_n)
                self.assertEqual(str(available.index[0]), record.train_first_origin)
                self.assertEqual(str(available.index[-1]), record.train_last_origin)
                self.assertEqual(str(available.index[-1]+h), record.train_last_target_month)

    def test_metrics_and_cw_independently_from_csv(self):
        for row in self.metrics.itertuples(index=False):
            rows = self.forecasts.query("scenario == @row.scenario and horizon == @row.horizon")
            if row.period == "Pre-2020":
                rows = rows.loc[rows.target_month < "2020-01"]
            elif row.period == "2020-onward":
                rows = rows.loc[rows.target_month >= "2020-01"]
            errors = rows.loc[rows.model.eq(row.model)].eval("actual - prediction")
            base = rows.loc[rows.model.eq("AR")].eval("actual - prediction")
            self.assertEqual(len(errors), row.n)
            self.assertAlmostEqual(np.linalg.norm(errors) / math.sqrt(len(errors)), row.rmse)
            self.assertAlmostEqual(errors.abs().mean(), row.mae)
            self.assertAlmostEqual(errors.mean(), row.mean_error)
            self.assertAlmostEqual(100 * (1 - np.linalg.norm(errors) / np.linalg.norm(base)), row.rmse_improvement_pct)
            self.assertAlmostEqual(100 * (1 - errors.abs().sum() / base.abs().sum()), row.mae_improvement_pct)
        for row in self.cw.itertuples(index=False):
            rows = self.forecasts.query("scenario == @row.scenario and horizon == @row.horizon")
            predicted = rows.pivot(index=["target_month", "actual"], columns="model", values="prediction")
            actual = predicted.index.get_level_values("actual")
            loss = pd.Series((actual-predicted.AR)**2 -(actual-predicted.ARX)**2
                             +(predicted.AR-predicted.ARX)**2)
            loss.index = pd.PeriodIndex(predicted.index.get_level_values("target_month"), freq="M").asi8
            mean = loss.mean()
            centered = (loss - mean).to_dict()
            lrv = sum(v*v for v in centered.values()) / len(loss)
            for lag in range(1, row.horizon):
                lrv += (2 * (1-lag/row.horizon) / len(loss)
                        * sum(v*centered[t-lag] for t,v in centered.items() if t-lag in centered))
            statistic = mean / math.sqrt(lrv/len(loss))
            self.assertEqual(len(loss), row.n)
            self.assertEqual(row.horizon - 1, row.hac_lag)
            self.assertAlmostEqual(mean, row.mean_adjusted_loss_diff)
            self.assertAlmostEqual(statistic, row.cw_stat)
            self.assertAlmostEqual(norm.sf(statistic), row.p_value_one_sided)
        for _, group in self.cw.groupby("scenario"):
            np.testing.assert_allclose(group.holm_p, multipletests(group.p_value_one_sided, method="holm")[1])


if __name__ == "__main__":
    unittest.main()
