"""Regression checks for timing inputs, paired predictions, and joint inference."""
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd
from statsmodels.stats.multitest import multipletests

from ar_arx_timing import ROOT, common_timing_frame, evaluate, forecast_horizon, read_months
from final_timing_audit import rebuild, recompute
from task2_forecast import select_order


class TimingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.monthly = read_months(ROOT / "data/monthly.csv")
        cls.forecasts = pd.concat([forecast_horizon(cls.monthly, h)[0] for h in (1, 3, 6)],
                                  ignore_index=True)

    def test_common_mask_and_calendar_lags(self):
        data = self.monthly.copy()
        month = pd.Period("2017-04", freq="M")
        data.loc[month, "gscpi"] = np.nan
        frame = common_timing_frame(data, 3)
        self.assertEqual(str(frame.index[0]), "1997-12")
        self.assertTrue(all(month+k not in frame.index for k in range(4)))
        t = month + 4
        for k in range(4):
            self.assertEqual(frame.loc[t, f"gscpi_lag_{k}"], data.loc[t-k, "gscpi"])
        data.loc[t-5, "pce_goods_mom_pct"] = np.nan
        self.assertNotIn(t, common_timing_frame(data, 3).index)

    def test_identical_dates_ar_forecasts_and_information_cutoff(self):
        for h, group in self.forecasts.groupby("horizon"):
            self.assertTrue(group.train_last_target_month.le(group.forecast_origin).all())
            self.assertTrue(group.target_month.eq(group.forecast_origin + h).all())
            arx = group.loc[group.model.eq("ARX")]
            for k, rows in arx.groupby("gscpi_lag"):
                self.assertTrue(rows.gscpi_month.eq(rows.forecast_origin-k).all())
            counts = group.groupby("forecast_origin").size()
            self.assertTrue(counts.eq(8).all())
            metadata = ["actual", "target_month", "train_n", "train_first_origin",
                        "train_last_origin", "train_last_target_month"]
            self.assertTrue(group.groupby("forecast_origin")[metadata].nunique().eq(1).all().all())
            ar = group.loc[group.model.eq("AR")]
            self.assertEqual(ar.train_n.iloc[0], 180)
            self.assertTrue(ar.groupby("forecast_origin").prediction.nunique().eq(1).all())

    def test_future_changes_leave_production_forecasts_unchanged(self):
        for h in (1, 3, 6):
            original = self.forecasts.loc[self.forecasts.horizon.eq(h)]
            cutoff = original.forecast_origin.iloc[100]
            shifted = self.monthly.copy()
            shifted.loc[shifted.index > cutoff, ["gscpi", "pce_goods_mom_pct"]] *= -4.
            updated, updated_scores = forecast_horizon(shifted, h)
            _, original_scores = select_order(common_timing_frame(self.monthly, h).iloc[:180])
            self.assertEqual(original_scores, updated_scores)
            fields = ["prediction", "train_n", "forecast_origin", "gscpi_month"]
            pd.testing.assert_frame_equal(
                original.loc[original.forecast_origin.le(cutoff), fields].reset_index(drop=True),
                updated.loc[updated.forecast_origin.le(cutoff), fields].reset_index(drop=True))

    def test_order_selected_on_exactly_the_initial_complete_sample(self):
        for h, audited_order in ((1, 2), (3, 1), (6, 1)):
            initial = common_timing_frame(self.monthly, h).iloc[:180]
            with patch("ar_arx_timing.select_order", wraps=select_order) as choose:
                forecasts, scores = forecast_horizon(self.monthly, h)
            choose.assert_called_once()
            pd.testing.assert_frame_equal(choose.call_args.args[0], initial)
            independent, independent_scores = rebuild(self.monthly, h)
            self.assertEqual([order for order, _ in scores], list(range(1, 7)))
            np.testing.assert_allclose([score for _, score in scores], independent_scores,
                                       atol=1e-10, rtol=0)
            order = min(scores, key=lambda candidate: candidate[1])[0]
            self.assertEqual(order, audited_order)
            self.assertTrue(forecasts.ar_order.eq(order).all())
            self.assertTrue(independent.ar_order.eq(order).all())

    def test_metrics_clark_west_and_joint_holm(self):
        metrics, tests = evaluate(self.forecasts)
        saved_style = self.forecasts.assign(target_month=self.forecasts.target_month.astype(str))
        independent_metrics, independent_tests = recompute(saved_style)
        np.testing.assert_allclose(metrics[["rmse", "mae", "mean_error", "rmse_improvement_pct",
                                             "mae_improvement_pct"]],
                                   independent_metrics[["rmse", "mae", "mean_error",
                                                        "rmse_improvement_pct", "mae_improvement_pct"]])
        self.assertEqual(len(tests), 12)
        self.assertListEqual(tests.hac_lag.tolist(), [0]*4+[2]*4+[5]*4)
        self.assertTrue(tests.cw_stat.gt(0).all())
        self.assertTrue(tests.p_value_one_sided.lt(.5).all())
        np.testing.assert_allclose(tests.cw_stat, independent_tests.cw_stat)
        np.testing.assert_allclose(tests.p_value_one_sided, independent_tests.p_value_one_sided)
        np.testing.assert_allclose(tests.holm_p, multipletests(tests.p_value_one_sided, method="holm")[1])
