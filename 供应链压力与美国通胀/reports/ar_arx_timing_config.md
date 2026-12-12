# GSCPI timing experiment

Each ARX uses exactly one GSCPI level from calendar month t − k, where k = 0, 1, 2, 3 and t is the forecast origin. The common sample requires six inflation regressors, all four GSCPI levels and the realized target at t + h. AR and all ARX specifications share each expanding training window and forecast date. For each horizon, AIC selects the AR order from 1 to 6 using the first 180 complete records. That order is fixed across the AR and four ARX specifications and throughout out-of-sample estimation. Estimation uses OLS, with target month no later than t for every training row. Clark–West uses the right tail and calendar-month Bartlett HAC with bandwidth h − 1. One Holm family contains all 12 comparisons.

| Horizon | AR order | Initial feature start | Initial feature end | Initial target start | Initial target end | First origin | Last origin | First target | Last target | Paired forecasts | First train N | Last train N |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2 | 1997-12 | 2012-11 | 1998-01 | 2012-12 | 2012-12 | 2026-08 | 2013-01 | 2026-09 | 165 | 180 | 344 |
| 3 | 1 | 1997-12 | 2012-11 | 1998-03 | 2013-02 | 2013-02 | 2026-06 | 2013-05 | 2026-09 | 161 | 180 | 340 |
| 6 | 1 | 1997-12 | 2012-11 | 1998-06 | 2013-05 | 2013-05 | 2026-03 | 2013-11 | 2026-09 | 155 | 180 | 334 |

## Initial-sample AIC

| Horizon | AR(1) | AR(2) | AR(3) | AR(4) | AR(5) | AR(6) | Selected order |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 275.680456 | 269.024714 | 271.023848 | 273.017891 | 272.172720 | 274.161512 | 2 |
| 3 | 302.297193 | 304.295717 | 304.049101 | 305.453258 | 306.943768 | 306.578517 | 1 |
| 6 | 305.913313 | 307.433245 | 307.663554 | 309.663523 | 311.228523 | 311.976165 | 1 |
