# Can Global Supply Chain Pressure Improve U.S. Goods Inflation Forecasts?

*Time Series Analysis — Course Project*

**Group Members:** Zhang Wantai, Jiang Ying, Lai Yidi, Fu Yuanqiu, Yang Xinying

## Abstract

Supply chain disruptions may provide information about future goods prices before their effects are fully reflected in consumer prices. This paper examines whether the Global Supply Chain Pressure Index (GSCPI), published by the Federal Reserve Bank of New York, improves forecasts of U.S. Personal Consumption Expenditures (PCE) goods inflation beyond the information contained in inflation's own history.

Using monthly data from September 1997 to September 2026, we conduct direct multi-step forecasting exercises at one-, three-, and six-month horizons. We compare a univariate autoregressive (AR) benchmark with an extended autoregressive model (ARX) that incorporates the GSCPI level observed at the forecast origin. Each forecasting exercise begins with 180 complete training observations, followed by an expanding-window estimation procedure that updates the model as new observations become available. Both models are evaluated over identical out-of-sample forecast dates, yielding 168, 164, and 158 paired forecasts across the three horizons.

The results show that incorporating the GSCPI reduces RMSE by 5.70%, 7.87%, and 5.70% at the one-, three-, and six-month horizons, respectively. MAE declines by 7.69%, 5.78%, and 1.18%. One-sided Clark–West tests, using calendar-month Bartlett HAC standard errors and adjusted for multiple testing through the Holm procedure, produce p-values of 0.0050, 0.0281, and 0.0337. These results indicate statistically significant improvements across all three forecasting horizons. The RMSE improvements remain under a fixed-length rolling-window specification but disappear when the GSCPI level is replaced with its first difference. Forecasting gains are also more pronounced in the post-2020 evaluation period.

Overall, the findings suggest that the level of global supply chain pressure provides additional predictive information for U.S. goods inflation beyond its own historical dynamics. The analysis is based on revised historical data and observation-month-indexed pseudo-out-of-sample forecasts rather than a fully reconstructed real-time information set.

**Keywords:** Goods Inflation; Global Supply Chain Pressure Index; Direct Multi-step Forecasting; Autoregressive Models; Clark–West Test

## 1. Introduction

### 1.1 Background and Research Question

The production and distribution of durable and nondurable goods depend on a wide range of inputs, including raw materials, intermediate goods, and transportation services. When production or transportation networks experience disruptions, firms may need to maintain larger inventories, use more expensive shipping alternatives, or absorb higher delivery costs. These pressures can gradually pass through the production chain and eventually affect consumer prices.

However, the transmission of supply chain disruptions to retail prices is not necessarily immediate. Procurement contracts, inventory adjustments, and differences in firms' pricing frequencies can delay the pass-through from upstream costs to final goods prices.

Although historical inflation already reflects the effects of past economic shocks, price movements alone may not fully reveal whether current supply chain conditions represent a temporary disturbance or a persistent source of cost pressure. This raises an important forecasting question: **Does information about global supply chain conditions improve forecasts of goods inflation beyond what can already be learned from inflation's own historical dynamics?**

This paper addresses that question by examining U.S. Personal Consumption Expenditures (PCE) goods inflation.

We focus on the monthly percentage change in the PCE goods price index rather than headline PCE inflation. Goods prices are directly connected to production, transportation, and inventory conditions, whereas services such as housing and healthcare are influenced by different pricing mechanisms. Restricting the forecasting target to goods therefore allows us to examine the relationship between supply chain conditions and the price category most closely associated with the underlying economic mechanism.

The paper considers forecasts at one-, three-, and six-month horizons. Each horizon refers to the inflation rate in a specific future month, rather than cumulative inflation over the entire forecasting period.

### 1.2 The GSCPI and Related Literature

The Global Supply Chain Pressure Index (GSCPI), developed by the Federal Reserve Bank of New York, provides a standardized measure of global supply chain conditions.

Benigno et al. (2022)<sup><a href="#ref-1">[1]</a></sup> construct the index by combining international transportation cost measures with manufacturing survey indicators, including delivery times, order backlogs, and purchased inventories. After accounting for demand-related influences in the underlying indicators, principal component analysis is used to extract their common variation.

The resulting index is standardized around a historical mean of zero and measured in standard deviation units. A positive value indicates above-average supply chain pressure, while a negative value indicates relatively loose supply chain conditions.

Because the index aggregates information from multiple transportation markets and manufacturing indicators, it provides a broader measure of supply chain conditions than any individual shipping cost or delivery indicator.

Previous research provides motivation for examining its relationship with U.S. inflation.

Liu and Nguyen (2023)<sup><a href="#ref-2">[2]</a></sup> investigate the dynamic responses of U.S. inflation to supply chain pressure shocks. Their findings indicate that PCE goods inflation responds more strongly than overall PCE inflation. This result motivates our focus on goods prices as the forecasting target.

Bernanke and Blanchard (2025)<sup><a href="#ref-3">[3]</a></sup> also emphasize the role of goods price shocks and supply shortages in explaining the rise in U.S. inflation during the pandemic period.

The present study approaches the relationship from a different perspective. Rather than estimating the causal or dynamic effects of supply chain shocks on inflation, we examine whether the GSCPI improves out-of-sample forecasting performance.

The distinction is important. A variable may be economically related to inflation without necessarily improving its forecasts. Our objective is therefore to evaluate its incremental predictive value within a clearly defined forecasting framework.

The statistical comparison also requires attention to the nested structure of the models. Clark and West (2007)<sup><a href="#ref-4">[4]</a></sup> show that conventional comparisons of mean squared forecast errors can be biased toward the smaller model when an expanded model contains the benchmark as a special case. We therefore report conventional forecast error measures alongside the Clark–West adjusted test. Since we evaluate three forecasting horizons, we additionally apply the Holm procedure<sup><a href="#ref-5">[5]</a></sup> to account for multiple hypothesis testing.

### 1.3 Research Design and Main Findings

We establish an autoregressive model using only historical goods inflation as the benchmark.

We then extend this model by adding the GSCPI observed at the forecast origin. Both models retain the same inflation regressors, lag orders, training observations, and evaluation dates. The only difference is whether the GSCPI is included.

This design allows us to isolate the incremental predictive contribution of the supply chain pressure indicator within the specified forecasting framework.

Following the literature on macroeconomic forecasting, including Stock and Watson (2007)<sup><a href="#ref-6">[6]</a></sup>, we evaluate the models at multiple forecasting horizons to examine whether the predictive value of external information changes with the distance between the forecast origin and the target month.

The empirical results show that the ARX model achieves lower RMSE and MAE at all three horizons. The improvements are statistically significant after Holm adjustment. They remain under a fixed-length rolling-window specification but are not reproduced when the GSCPI level is replaced by its first difference.

The remainder of the paper proceeds as follows. Section 2 introduces the data and examines their statistical properties. Section 3 presents the forecasting models, estimation procedure, and forecast evaluation methods. Section 4 reports the main empirical results. Section 5 examines robustness to alternative GSCPI transformations and training-window specifications, and assesses sensitivity to the timing of GSCPI observations. Section 6 concludes.

## 2. Data and Descriptive Analysis

### 2.1 Data Sources, Measurement, and Sample Coverage

The forecasting target is the U.S. PCE goods price index, published by the Bureau of Economic Analysis and distributed through the Federal Reserve Economic Data (FRED) database.

We use the seasonally adjusted chained-price index, identified by the FRED series code `DGDSRG3M086SBEA`, with a base year of 2017.

Let $P_t$ denote the goods price index in month $t$. Monthly goods inflation is calculated as:

$$
\pi_t=100\left(\frac{P_t}{P_{t-1}}-1\right) \tag{2.1}
$$

This measure represents the non-annualized percentage change in the goods price index from the previous month. For example, an increase in the index from 100 to 100.5 corresponds to monthly inflation of 0.5%.

Negative monthly inflation observations are retained.

The explanatory variable is the Global Supply Chain Pressure Index (GSCPI), obtained from the historical data matrix published by the Federal Reserve Bank of New York.

The project uses a frozen version of the historical matrix carrying the file-version label November 1, 2026. This label identifies the version of the downloaded file; it does not establish the historical publication date at which each observation first became available.

Both the goods inflation series and the GSCPI level contain 349 consecutive monthly observations over the common research period from September 1997 to September 2026.

Earlier goods price observations are retained only when necessary to construct the initial monthly inflation rate and historical inflation lags.

The first observation of the GSCPI cannot be differenced because no preceding observation is available. Consequently, the first-difference specification begins one month later.

All original observations, including extreme values, are retained throughout the analysis.

**Data availability and timing.** The two datasets are aligned by observation month rather than by their actual historical publication dates. In particular, $G_t$ represents the GSCPI observation assigned to month $t$, not necessarily information that was publicly available at the end of that month.

Historical first-release dates and real-time data vintages have not been fully reconstructed. Accordingly, the forecasting exercise should be interpreted as an observation-month-indexed pseudo-out-of-sample evaluation rather than a strict real-time forecasting experiment.

### 2.2 Descriptive Statistics and Time-Series Patterns

**Table 2.1. Descriptive Statistics of Goods Inflation and GSCPI**

| Period      | Variable            | N   | Mean   | Std. Dev. | Min    | Max   | AR(1) Corr. |
| ----------- | ------------------- | --- | ------ | --------- | ------ | ----- | ----------- |
| Full sample | PCE goods inflation | 349 | 0.076  | 0.507     | -3.459 | 1.954 | 0.409       |
| Full sample | GSCPI level         | 349 | -0.004 | 0.999     | -1.563 | 4.426 | 0.929       |
| Pre-2020    | PCE goods inflation | 268 | 0.031  | 0.501     | -3.459 | 1.954 | 0.374       |
| Pre-2020    | GSCPI level         | 268 | -0.308 | 0.485     | -1.453 | 1.563 | 0.783       |
| 2020 onward | PCE goods inflation | 81  | 0.227  | 0.497     | -0.924 | 1.625 | 0.462       |
| 2020 onward | GSCPI level         | 81  | 1.002  | 1.492     | -1.563 | 4.426 | 0.938       |

*Note: Goods inflation is measured in percentage points, while the GSCPI is measured in standard deviation units.*

The full-sample mean of monthly goods inflation is approximately 0.076%, with a standard deviation of 0.507 percentage points. Its first-order autocorrelation is 0.409, indicating moderate short-term persistence.

The GSCPI exhibits substantially stronger persistence, with a first-order autocorrelation of approximately 0.929. This suggests that supply chain pressure tends to remain elevated or subdued over consecutive months rather than changing independently from one month to the next.

A comparison across periods reveals a substantial change in supply chain conditions after 2020. The standard deviation of the GSCPI increases from approximately 0.485 before 2020 to 1.492 from 2020 onward. Goods inflation also has a higher mean in the later period, although its standard deviation remains close to 0.5 percentage points.

The extreme observations in the full goods inflation sample are concentrated in the earlier part of the period. Therefore, differences in forecasting difficulty across periods need to be evaluated using actual out-of-sample forecast errors rather than inferred from descriptive statistics alone.

**Figure 2.1. U.S. PCE Goods Inflation and the GSCPI**

![U.S. PCE Goods Inflation and the GSCPI](../figures/task3_gscpi_goods.png)

*The two series exhibit substantial fluctuations after 2020, although the timing of monthly goods inflation peaks and GSCPI peaks does not always coincide.*

The persistence difference between the two variables provides a motivation for examining the GSCPI level rather than only its monthly changes.

The historical inflation series provides a meaningful forecasting benchmark because goods inflation itself exhibits short-term persistence. At the same time, the GSCPI may capture more persistent supply chain conditions that remain relevant over longer forecasting horizons.

However, simple correlations cannot establish incremental predictive value. In the full descriptive sample, the correlation between the GSCPI and next-month goods inflation is approximately 0.311, while the correlations with goods inflation three and six months ahead are both approximately 0.247.

These correlations do not control for the historical dynamics of inflation and include observations from the evaluation period. They are therefore presented only as descriptive evidence. The incremental predictive contribution of the GSCPI is assessed through the out-of-sample forecasting experiments.

### 2.3 Stationarity Diagnostics and Variable Specification

**Table 2.2. Full-Sample Stationarity Tests**

| Variable            | N   | ADF Statistic | ADF p-value | KPSS Statistic | KPSS p-value |
| ------------------- | --- | ------------- | ----------- | -------------- | ------------ |
| PCE goods inflation | 349 | -11.654       | 2.002e-21   | 0.216          | >0.100       |
| GSCPI level         | 349 | -3.819        | 0.00272     | 0.942          | <0.010       |
| GSCPI first difference | 348 | -14.147 | 2.192e-26 | 0.025 | >0.100 |

The Augmented Dickey–Fuller (ADF) test<sup><a href="#ref-7">[7]</a></sup> has a unit-root null hypothesis, whereas the Kwiatkowski–Phillips–Schmidt–Shin (KPSS)<sup><a href="#ref-8">[8]</a></sup> test has a level-stationarity null hypothesis.

Both tests include a constant. The ADF lag order is selected using AIC over the range of zero to twelve lags, while the KPSS test uses an automatic bandwidth selection procedure.

For goods inflation, the ADF test rejects the unit-root null, while the KPSS test does not reject level stationarity. The two tests therefore provide evidence consistent with a stationary monthly inflation series.

For the GSCPI level, both tests reject their respective null hypotheses. This combination suggests that the series may exhibit strong persistence or changes in its underlying behavior over time.

By contrast, the first difference of the GSCPI is consistent with level stationarity according to both tests.

Despite the stationarity diagnostics, we retain the GSCPI level as the primary explanatory variable because it has a direct economic interpretation.

A high GSCPI level indicates that supply chain pressure remains elevated, even if the index has declined slightly from the previous month. The first difference captures the direction and magnitude of recent changes but may fail to represent the persistence of an elevated pressure state.

We therefore use the GSCPI level in the main specification and examine its first difference as a robustness alternative.

## 3. Forecasting Methodology

### 3.1 Forecasting Target and Nested Models

Let $t$ denote the forecast origin and $h$ the forecasting horizon, measured in months.

The objective is to predict goods inflation in month $t+h$, denoted by $\pi_{t+h}$.

We estimate separate models for $h=1$, $h=3$, and $h=6$.

In particular, the three-month horizon refers to the monthly inflation rate in month $t+3$, rather than cumulative inflation over the three-month period. Its realized value is calculated using the price indices for months $t+2$ and $t+3$.

We employ a direct multi-step forecasting approach. Each horizon has its own regression equation, and intermediate forecast values are not recursively used to generate forecasts at longer horizons.

This approach follows the distinction between direct and iterated multi-step forecasting discussed by Marcellino, Stock, and Watson (2006)<sup><a href="#ref-9">[9]</a></sup>.

**Benchmark Model: Autoregressive Model (AR)**

The benchmark model uses only the historical values of goods inflation:

$$
\pi_{t+h} = \alpha_h^{AR} + \sum_{i=0}^{p_h-1} \phi_{h,i}^{AR}\pi_{t-i} + \varepsilon_{h,t+h}^{AR} \tag{3.1}
$$

Here, $p_h$ denotes the number of inflation terms included at horizon $h$. The summation begins at $i=0$, meaning that the inflation observation at the forecast origin is included.

**Extended Model: Autoregressive Model with an Exogenous Variable (ARX)**

The extended model adds the GSCPI level observed at the forecast origin:

$$
\pi_{t+h} = \alpha_h^{ARX} + \sum_{i=0}^{p_h-1} \phi_{h,i}^{ARX}\pi_{t-i} + \beta_h G_t + \varepsilon_{h,t+h}^{ARX} \tag{3.2}
$$

The two models contain exactly the same inflation regressors. The only additional variable in the ARX model is $G_t$, the GSCPI level.

Both models are estimated using ordinary least squares (OLS) at each forecast origin. Conditional forecasts are obtained by setting the future regression error to its expected value of zero.

The AR model is nested within the ARX model: setting $\beta_h=0$ in Equation (3.2) produces the benchmark specification.

This nested structure allows us to examine whether the additional supply chain information improves predictive performance while holding the historical inflation information constant.

### 3.2 Common Sample and Lag Selection

For each forecasting horizon, we construct a dataset indexed by the feature month $s$.

A record is retained only when all required inflation lags, the GSCPI observation, and the future inflation target $\pi_{s+h}$ are available.

The AR and ARX models use exactly the same complete observations during both model selection and out-of-sample evaluation.

The autoregressive lag order is selected using the initial 180 training observations. We consider candidate orders from one to six and choose the specification with the lowest Akaike Information Criterion (AIC)<sup><a href="#ref-10">[10]</a></sup>.

The selected AR order is then kept fixed and applied to the corresponding ARX model.

The information criterion is calculated as:

$$
AIC_h(p) = n\left[ \ln(2\pi)+1+ \ln\left(\frac{RSS_h(p)}{n}\right) \right] + 2(p+2) \tag{3.3}
$$

where $n$ is the number of initial training observations, $RSS_h(p)$ is the residual sum of squares, and the parameter count includes the intercept, $p$ autoregressive coefficients, and the error variance.

The selected lag orders are:

- One-month horizon: AR(2).
- Three-month horizon: AR(1).
- Six-month horizon: AR(1).

The initial feature months are September 1997 through August 2012 for all three horizons. The corresponding target months differ according to the forecasting horizon.

The first forecast origin is set equal to the final target month available in the initial training sample. This ensures that all 180 initial observations have realized targets before the first forecast is generated.

**Table 3.1. Selected Lag Orders and Out-of-Sample Evaluation Periods**

| Horizon  | Selected Order | First Forecast Origin | First Target Month | Final Target Month | Forecasts | Final Training N |
| -------- | -------------- | --------------------- | ------------------ | ------------------ | --------- | ---------------- |
| 1 month  | 2              | 2012-09               | 2012-10            | 2026-09            | 168       | 347              |
| 3 months | 1              | 2012-11               | 2013-02            | 2026-09            | 164       | 343              |
| 6 months | 1              | 2013-02               | 2013-08            | 2026-09            | 158       | 337              |

The evaluation period ends in September 2026 for all three horizons. Longer forecasting horizons therefore have fewer eligible forecast origins because their target observations must remain within the available sample.

### 3.3 Expanding-Window Estimation and Information Timing

The main forecasting exercise uses an expanding-window estimation procedure.

At each forecast origin $t$, the training sample includes only complete historical records whose target months satisfy:

$$
s+h\leq t
$$

This condition ensures that every training observation has a realized inflation target by the forecast origin.

For example, consider the first three-month forecast origin, November 2012.

The latest training record has a feature month of August 2012 and a target month of November 2012. The model is estimated using the 180 observations whose targets have already been realized by November 2012, and it predicts goods inflation in February 2013.

When the forecast origin moves forward by one month, a new training observation can be added only after its corresponding target month has been observed.

The procedure therefore works as follows:

1. Estimate the AR and ARX models using the initial 180 complete observations.
2. Generate forecasts for the specified future horizon.
3. Move the forecast origin forward by one month.
4. Add newly realized observations to the training sample.
5. Re-estimate both models and generate the next forecasts.
6. Repeat until the final eligible target month is reached.

Importantly, previously generated forecast values are never added to the training sample. Only actual observed data are used when updating the models.

The two models use identical training observations at every forecast origin. Observations after the forecast origin cannot affect the corresponding parameter estimates or forecasts.

The complete-row restriction determines whether a forecast can be evaluated within the specified sample. The numerical value of a future inflation target is never used to estimate a model before that target month has been observed.

An earlier four-model experiment excluded the forecast origins of October and November 2025 because additional control variables were unavailable. The final two-variable design no longer requires those controls, so both forecast origins are restored.

The resulting forecast origins are continuous within each horizon's evaluation period.

As discussed in Section 2.1, the timing restriction is based on observation months rather than historical publication dates. The procedure prevents future target observations from entering the training sample, but it does not reconstruct the exact information available to a forecaster on each historical calendar date.

### 3.4 Forecast Evaluation and the Clark–West Test

Let $e_t$ denote the forecast error, defined as the realized goods inflation rate minus the corresponding forecast.

We evaluate forecasting performance using three measures:

**Root Mean Squared Error (RMSE)**

$$
RMSE= \sqrt{\frac{1}{N}\sum_t e_t^2} \tag{3.4}
$$

RMSE penalizes large forecast errors more heavily because the errors are squared before averaging.

**Mean Absolute Error (MAE)**

$$
MAE= \frac{1}{N}\sum_t |e_t|
$$

MAE measures the average absolute forecast error and assigns equal weight to errors of the same absolute magnitude.

**Mean Error (ME)**

$$
ME= \frac{1}{N}\sum_t e_t
$$

ME measures the average direction of forecast errors. A positive value indicates average underprediction, while a negative value indicates average overprediction.

All three measures are expressed in percentage points.

The relative improvement of ARX over AR is calculated as:

$$
Improvement_h = 100\times \left( 1-\frac{Metric_{ARX,h}}{Metric_{AR,h}} \right)
$$

A positive value indicates that the ARX model achieves a lower forecast error.

Since AR is nested within ARX, a conventional comparison of mean squared forecast errors may be biased against the larger model due to the estimation noise associated with its additional parameter.

We therefore employ the Clark–West test.

The adjusted loss differential is defined as:

$$
d_t= e_{AR,t}^{2} - e_{ARX,t}^{2} + \left( \hat y_{AR,t} - \hat y_{ARX,t} \right)^2 \tag{3.5}
$$

The first two terms measure the difference in squared forecast errors. The final term adjusts for the additional estimation noise associated with the unrestricted model.

We test the following hypotheses:

$$
H_0:E(d_t)\leq 0
$$

$$
H_1:E(d_t)>0
$$

A positive and statistically significant test statistic provides evidence in favor of the ARX model's incremental predictive value.

The test statistic is:

$$
Z_{CW} = \frac{\bar d} {\sqrt{\hat{\Omega}/N}} \tag{3.6}
$$

where the long-run variance estimator is calculated using the Bartlett kernel:

$$
\hat{\Omega} = \hat{\gamma}_0 + 2\sum_{k=1}^{h-1} \left(1-\frac{k}{h}\right) \hat{\gamma}_k
$$

We follow the Newey–West (1987)<sup><a href="#ref-11">[11]</a></sup> heteroskedasticity and autocorrelation consistent (HAC) variance estimation framework.

Autocovariances are calculated using pairs of observations separated by exactly $k$ calendar months. The denominator is the common evaluation sample size $N$, and the bandwidth is set to $h-1$.

Consequently, the HAC lag orders are zero, two, and five for the one-, three-, and six-month forecasting horizons, respectively.

Finally, we apply the Holm procedure to the three main p-values to control the family-wise error rate across the forecasting horizons.

Each robustness specification is adjusted separately across its own three forecasting horizons. The pre- and post-2020 comparisons are descriptive and are not subjected to separate formal significance tests.

## 4. Empirical Results

### 4.1 Main Out-of-Sample Forecasting Results

**Table 4.1. Forecasting Performance on the Common Evaluation Samples**

| Horizon  | Model | RMSE   | MAE    | ME      | RMSE Improvement | MAE Improvement |
| -------- | ----- | ------ | ------ | ------- | ---------------- | --------------- |
| 1 month  | AR    | 0.4119 | 0.3074 | +0.0167 | —                | —               |
| 1 month  | ARX   | 0.3884 | 0.2837 | -0.0398 | 5.70%            | 7.69%           |
| 3 months | AR    | 0.4631 | 0.3381 | +0.0293 | —                | —               |
| 3 months | ARX   | 0.4266 | 0.3186 | -0.0180 | 7.87%            | 5.78%           |
| 6 months | AR    | 0.4620 | 0.3382 | +0.0336 | —                | —               |
| 6 months | ARX   | 0.4356 | 0.3342 | -0.0528 | 5.70%            | 1.18%           |

The results show that incorporating the GSCPI reduces both RMSE and MAE at all three forecasting horizons. For RMSE, the improvements are 5.70%, 7.87%, and 5.70% at the one-, three-, and six-month horizons, respectively. The largest RMSE improvement occurs at the three-month horizon. For MAE, the corresponding improvements are 7.69%, 5.78%, and 1.18%. The largest reduction occurs at the one-month horizon, while the improvement at six months is relatively small.

The different rankings across RMSE and MAE reflect the distinct ways in which the two measures penalize forecast errors. A larger RMSE improvement may partly result from improvements in a relatively small number of large forecast errors. The evaluation samples also begin in different months across horizons, meaning that differences in improvement rates reflect both forecasting distance and the corresponding evaluation period.

The mean errors provide additional information about forecast bias. Across all three horizons, the AR model has a positive mean error, whereas the ARX model has a negative mean error. Thus, although incorporating the GSCPI reduces overall forecast errors, it also changes the direction of average forecast bias. For practical forecasting applications, this suggests that ME should be considered alongside RMSE and MAE rather than relying on a single aggregate accuracy measure.

**Figure 4.1. Actual and Predicted U.S. PCE Goods Inflation**

![Actual and Predicted U.S. PCE Goods Inflation](../figures/ar_arx_forecasts.png)

*The substantial decline and subsequent rebound around 2020 are difficult for both models to track. The ARX forecasts are closer to actual inflation in several periods.*

Figure 4.1 aligns actual inflation with the corresponding out-of-sample forecasts by target month. The sharp decline and subsequent rebound in 2020 cause both models to deviate substantially from realized inflation in several months. At longer forecasting horizons, shocks occurring after the forecast origin are more difficult to anticipate because the models have access to less information about the developments that will eventually affect prices. The figure displays forecast paths rather than confidence intervals. Visual differences should therefore be interpreted together with the paired forecast error statistics in Table 4.1.

### 4.2 Statistical Evidence from the Clark–West Test

**Table 4.2. One-Sided Clark–West Tests and Holm Adjustments**

| Horizon  | N   | HAC Lag | Mean Adjusted Loss Difference | CW Statistic | One-Sided p-value | Holm-Adjusted p-value |
| -------- | --- | ------- | ----------------------------- | ------------ | ----------------- | --------------------- |
| 1 month  | 168 | 0       | 0.03514                       | 2.933        | 0.0017            | 0.0050                |
| 3 months | 164 | 2       | 0.05054                       | 2.196        | 0.0140            | 0.0281                |
| 6 months | 158 | 5       | 0.06292                       | 1.828        | 0.0337            | 0.0337                |

The mean adjusted loss differentials are positive at all three horizons. After applying the Holm correction, the p-values are 0.0050, 0.0281, and 0.0337. All three remain below the 5% significance threshold. These results provide statistical evidence that incorporating the GSCPI improves predictive performance beyond the information contained in historical goods inflation. The findings are consistent with the reductions in RMSE and MAE reported in Table 4.1.

It is worth noting that the magnitude of the mean adjusted loss differential is not directly comparable to the percentage reduction in RMSE. The Clark–West statistic also depends on the estimated variance and autocorrelation of the adjusted loss differential. A larger mean differential therefore does not necessarily imply a smaller p-value.

**Figure 4.2. Cumulative Difference in Squared Forecast Errors**

![Cumulative Difference in Squared Forecast Errors](../figures/ar_arx_cumulative_loss.png)

*All three cumulative squared-error difference series end above zero, with more persistent improvements appearing after 2020.*

Figure 4.2 plots the cumulative difference between the squared forecast errors of the AR and ARX models. An upward movement indicates that the ARX model has accumulated a smaller squared forecast error over that period. A temporary decline indicates that the relative advantage can reverse in individual months.

The figure uses the unadjusted squared-error difference. Formal statistical inference is based on the adjusted loss differential and the Clark–West results in Table 4.2. Since the three forecasting horizons have different starting dates, their final cumulative values also reflect different evaluation sample lengths. The figure is therefore most useful for examining when the relative forecasting advantage emerges rather than comparing the final cumulative values directly.

### 4.3 Descriptive Comparison Before and After 2020

**Table 4.3. Forecasting Performance by Target-Month Period**

| Horizon  | Period      | N  | AR RMSE | ARX RMSE | RMSE Improvement | MAE Improvement |
| -------- | ----------- | -- | ------- | -------- | ---------------- | --------------- |
| 1 month  | Pre-2020    | 87 | 0.3563  | 0.3557   | 0.15%            | -0.38%          |
| 1 month  | 2020 onward | 81 | 0.4642  | 0.4206   | 9.38%            | 14.40%          |
| 3 months | Pre-2020    | 83 | 0.3804  | 0.3805   | -0.03%           | -0.03%          |
| 3 months | 2020 onward | 81 | 0.5347  | 0.4692   | 12.24%           | 9.86%           |
| 6 months | Pre-2020    | 77 | 0.3689  | 0.3666   | 0.61%            | -2.20%          |
| 6 months | 2020 onward | 81 | 0.5357  | 0.4924   | 8.08%            | 3.32%           |

We divide the evaluation sample according to the target month, using January 2020 as the dividing date. Before 2020, the RMSE differences between AR and ARX are relatively small across all three horizons. The MAE of ARX is slightly higher than that of AR at each horizon. From 2020 onward, however, the ARX model achieves lower RMSE and MAE at all three horizons. The largest RMSE improvement occurs at the three-month horizon, reaching approximately 12.24%. At the same time, absolute forecast errors are higher for both models in the post-2020 period, suggesting that goods inflation became more difficult to forecast during this period.

The larger improvements may reflect the increased variation in supply chain conditions and the greater relevance of the GSCPI during periods of substantial supply chain disruption. However, these results are descriptive and do not establish that the pandemic caused the improvement in predictive performance. We do not formally test whether the relative forecasting advantage differs between the two periods, nor do we interpret January 2020 as an estimated structural break. The results instead suggest that the predictive usefulness of supply chain information may vary across economic environments and should be reassessed as new data become available.

## 5. Robustness Analysis

### 5.1 Replacing the GSCPI Level with Its First Difference

The first difference of the GSCPI captures the monthly change in supply chain pressure:

$$
\Delta G_t=G_t-G_{t-1} \tag{5.1}
$$

Unlike the level, which reflects the prevailing state of supply chain pressure, the first difference measures whether pressure has increased or decreased relative to the previous month. We replace $G_t$ in the ARX model with $\Delta G_t$, keeping the remaining forecasting design unchanged. Because the first GSCPI observation cannot be differenced, the initial training sample begins one month later. The same requirement of 180 complete training observations is maintained, and the selected AR orders remain 2, 1, and 1 across the three horizons.

**Table 5.1. Sensitivity to the GSCPI Transformation and Training Window**

| Horizon  | Specification               | N   | AR RMSE | ARX RMSE | RMSE Improvement | MAE Improvement | Holm p-value |
| -------- | --------------------------- | --- | ------- | -------- | ---------------- | --------------- | ------------ |
| 1 month  | Expanding, GSCPI difference | 167 | 0.4130  | 0.4159   | -0.69%           | -0.32%          | 1.0000       |
| 1 month  | Rolling, GSCPI level        | 168 | 0.4099  | 0.3914   | 4.52%            | 6.89%           | 0.0044       |
| 3 months | Expanding, GSCPI difference | 163 | 0.4625  | 0.4640   | -0.32%           | +0.21%          | 1.0000       |
| 3 months | Rolling, GSCPI level        | 164 | 0.4628  | 0.4281   | 7.49%            | 5.75%           | 0.0281       |
| 6 months | Expanding, GSCPI difference | 157 | 0.4633  | 0.4636   | -0.06%           | -0.13%          | 1.0000       |
| 6 months | Rolling, GSCPI level        | 158 | 0.4678  | 0.4446   | 4.95%            | -0.18%          | 0.0385       |

When the GSCPI level is replaced with its first difference, the ARX model does not improve RMSE at any of the three horizons. The corresponding Holm-adjusted p-values are all equal to 1.0000, indicating no statistically significant evidence of incremental predictive value under this specification. The three-month MAE decreases slightly, but the magnitude is small and does not offset the absence of RMSE improvement.

These findings suggest that the level of supply chain pressure may contain information that is not captured by its month-to-month changes alone. In particular, a supply chain disruption may continue to affect production and delivery conditions even after the GSCPI begins to decline. A first-difference specification may therefore fail to capture the predictive information associated with a persistently elevated pressure level.

Because the level and first-difference specifications have different initial observations and evaluation starting dates, their results are interpreted primarily through the paired ARX-versus-AR comparisons within each specification.

### 5.2 Fixed-Length Rolling-Window Estimation

The main specification uses an expanding window, which retains all available historical training observations as the forecast origin advances. As an alternative, we consider a fixed-length rolling window containing the most recent 180 complete training observations at each forecast origin. Under this approach, older observations are gradually removed as new observations become available. The number of training observations therefore remains constant throughout the forecasting exercise.

The two approaches differ in how much historical information they retain. An expanding window uses the full available history and may provide more stable parameter estimates. A rolling window places relatively greater emphasis on recent observations and may adapt more quickly to changes in the economic environment, although it uses fewer observations than the expanding window once the latter has grown beyond 180 records.

The results in Table 5.1 show that the ARX model continues to improve RMSE under the rolling-window specification. The reductions are approximately 4.52%, 7.49%, and 4.95% at the one-, three-, and six-month horizons, respectively. All three comparisons remain statistically significant after Holm adjustment. However, the six-month MAE increases slightly by 0.18%, indicating that the forecasting advantage depends partly on the choice of loss function.

Overall, the rolling-window results provide additional evidence that the predictive contribution of the GSCPI level is not entirely dependent on the expanding-window estimation strategy. The robustness results should nevertheless be interpreted as evidence within alternative forecasting specifications rather than as proof that one training-window approach is universally superior.

### 5.3 Sensitivity to the Timing of the GSCPI

The main model uses $G_t$ because it measures supply chain pressure in the month indexed by the forecast origin. This is the most recent observation under the paper's observation-month convention. It does not establish that the index had already been published at every historical forecast origin. Delivery delays, inventory adjustments, and staggered price changes can also separate the onset of supply chain pressure from its effects on retail prices, which motivates checking earlier observations.

We compare four ARX specifications that add exactly one GSCPI level, $G_{t-k}$ for $k=0,1,2,3$, to the same inflation regressors. We retain the audited AR orders of 2, 1, and 1, start with 180 complete observations, and refit by OLS over expanding windows. A row enters the common sample only when all six candidate inflation lags, all four GSCPI observations, and the target at $t+h$ exist. At forecast origin $t$, estimation uses only rows with realized targets dated no later than $t$. This restriction ensures that the four ARX variants and the re-estimated AR benchmark use the same training rows, forecast dates, and realized values. The first eligible feature month is December 1997, three months after the main sample begins. Consequently, accuracy gains below are measured against the AR re-estimated on the restricted sample.

**Table 5.2. Forecasting Performance under Alternative GSCPI Timing Specifications**

| Horizon | GSCPI timing | N | RMSE gain | MAE gain | CW | Raw p | Holm p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 month | $G_t$ | 165 | 5.81% | 7.89% | 2.946 | 0.0016 | 0.0193 |
| 1 month | $G_{t-1}$ | 165 | 6.19% | 7.53% | 2.934 | 0.0017 | 0.0193 |
| 1 month | $G_{t-2}$ | 165 | 3.85% | 5.13% | 2.013 | 0.0220 | 0.1763 |
| 1 month | $G_{t-3}$ | 165 | 2.94% | 3.68% | 1.703 | 0.0443 | 0.2035 |
| 3 months | $G_t$ | 161 | 7.99% | 5.75% | 2.174 | 0.0148 | 0.1335 |
| 3 months | $G_{t-1}$ | 161 | 5.22% | 2.70% | 1.875 | 0.0304 | 0.2035 |
| 3 months | $G_{t-2}$ | 161 | 5.20% | 1.81% | 1.895 | 0.0291 | 0.2035 |
| 3 months | $G_{t-3}$ | 161 | 7.37% | 3.42% | 2.290 | 0.0110 | 0.1101 |
| 6 months | $G_t$ | 155 | 5.66% | 1.17% | 1.823 | 0.0342 | 0.2035 |
| 6 months | $G_{t-1}$ | 155 | 4.27% | -0.11% | 1.739 | 0.0410 | 0.2035 |
| 6 months | $G_{t-2}$ | 155 | 2.46% | -0.24% | 1.536 | 0.0622 | 0.2035 |
| 6 months | $G_{t-3}$ | 155 | 2.02% | -1.00% | 1.634 | 0.0511 | 0.2035 |

Positive gains indicate lower loss than the common-sample AR benchmark. Raw p-values come from right-tailed Clark–West tests with calendar-month Bartlett HAC bandwidth $h-1$. The Holm column adjusts all 12 horizon-by-timing comparisons as one family.

At one month, the one-month lag delivers a slightly larger RMSE gain than the contemporaneous value, while the contemporaneous value delivers the largest MAE gain. At three and six months, the contemporaneous value has the largest gains on both loss measures. Only the one-month forecasts using the contemporaneous or one-month-lagged GSCPI reject against the AR benchmark after the joint Holm adjustment at 5%. These tests compare each ARX with AR and do not test the differences between the timing variants. The contemporaneous value therefore remains a reasonable baseline under the observation-month convention, although its RMSE advantage does not extend to every horizon. The comparison is a sensitivity exercise, and it does not select a new model from the evaluation sample or establish historical release-time availability.

## 6. Conclusion

This paper examines whether the Global Supply Chain Pressure Index improves forecasts of U.S. PCE goods inflation beyond the information contained in inflation's own historical dynamics. We compare a univariate autoregressive benchmark with an extended autoregressive model that incorporates the GSCPI level observed at the forecast origin. Using direct multi-step forecasts at one-, three-, and six-month horizons, we find that the ARX model consistently achieves lower RMSE and MAE than the AR benchmark in the main expanding-window specification. The reductions in RMSE are 5.70%, 7.87%, and 5.70%, respectively. The corresponding one-sided Clark–West tests remain statistically significant after Holm adjustment, with adjusted p-values below 0.05 at all three horizons.

The findings are also robust to replacing the expanding window with a fixed-length rolling window, although the six-month MAE increases slightly under the rolling specification. By contrast, replacing the GSCPI level with its first difference eliminates the observed RMSE improvements. This suggests that the prevailing state of supply chain pressure may contain more useful forecasting information than its month-to-month changes alone. The descriptive comparison across periods further indicates that the predictive gains are concentrated in the post-2020 evaluation sample. This pattern is consistent with the greater variation in supply chain conditions observed after 2020, although the analysis does not establish a causal relationship between the pandemic and the change in predictive performance.

The main implication is that information about global supply chain conditions can complement the historical dynamics of goods inflation. Monitoring only past price movements may therefore leave out information about ongoing supply-side pressures that has not yet been fully reflected in consumer prices.

Several limitations should be acknowledged. First, the analysis uses revised historical data aligned by observation month. Historical first-release dates and real-time data vintages have not been fully reconstructed. A strict real-time forecasting exercise would require rebuilding the information set available at each historical forecast origin and could produce different results, particularly at the one-month horizon. Second, the findings depend on the evaluation period, variable definition, and forecasting loss function. The relatively small six-month MAE improvement under the main specification, together with its slight deterioration under the rolling-window specification, indicates that forecasting performance should not be summarized using a single metric. Finally, this paper evaluates incremental predictive information rather than identifying causal effects. Supply chain pressure, inventory adjustments, demand conditions, and other macroeconomic developments may influence goods prices simultaneously. The forecasting results cannot isolate the causal contribution of these mechanisms. Within these limitations, the evidence supports the conclusion that **the level of global supply chain pressure provides statistically significant incremental predictive information for U.S. goods inflation beyond its own historical dynamics in the forecasting framework considered here.**

## References

<a name="ref-1"></a> [1] BENIGNO, G., DI GIOVANNI, J., GROEN, J. J. J., et al. (2022). *The GSCPI: A New Barometer of Global Supply Chain Pressures*. Federal Reserve Bank of New York Staff Reports, No. 1017. New York: Federal Reserve Bank of New York. [Publication record](https://www.newyorkfed.org/research/staff_reports/sr1017).

<a name="ref-2"></a> [2] LIU, Z., and NGUYEN, T. L. (2023). *Global Supply Chain Pressures and U.S. Inflation*. Federal Reserve Bank of San Francisco Economic Letter, 2023-14. San Francisco: Federal Reserve Bank of San Francisco. [Publication record](https://www.frbsf.org/research-and-insights/publications/economic-letter/2023/06/global-supply-chain-pressures-and-us-inflation/).

<a name="ref-3"></a> [3] BERNANKE, B., and BLANCHARD, O. (2025). What Caused the US Pandemic-Era Inflation? *American Economic Journal: Macroeconomics*, 17(3), 1–35. [https://doi.org/10.1257/mac.20230195](https://doi.org/10.1257/mac.20230195).

<a name="ref-4"></a> [4] CLARK, T. E., and WEST, K. D. (2007). Approximately Normal Tests for Equal Predictive Accuracy in Nested Models. *Journal of Econometrics*, 138(1), 291–311. [https://doi.org/10.1016/j.jeconom.2006.05.023](https://doi.org/10.1016/j.jeconom.2006.05.023).

<a name="ref-5"></a> [5] HOLM, S. (1979). A Simple Sequentially Rejective Multiple Test Procedure. *Scandinavian Journal of Statistics*, 6(2), 65–70. [JSTOR](https://www.jstor.org/stable/4615733).

<a name="ref-6"></a> [6] STOCK, J. H., and WATSON, M. W. (2007). Why Has U.S. Inflation Become Harder to Forecast? *Journal of Money, Credit and Banking*, 39(S1), 3–33. [https://doi.org/10.1111/j.1538-4616.2007.00014.x](https://doi.org/10.1111/j.1538-4616.2007.00014.x).

<a name="ref-7"></a> [7] SAID, S. E., and DICKEY, D. A. (1984). Testing for Unit Roots in Autoregressive-Moving Average Models of Unknown Order. *Biometrika*, 71(3), 599–607. [https://doi.org/10.1093/biomet/71.3.599](https://doi.org/10.1093/biomet/71.3.599).

<a name="ref-8"></a> [8] KWIATKOWSKI, D., PHILLIPS, P. C. B., SCHMIDT, P., et al. (1992). Testing the Null Hypothesis of Stationarity Against the Alternative of a Unit Root: How Sure Are We That Economic Time Series Have a Unit Root? *Journal of Econometrics*, 54(1–3), 159–178. [https://doi.org/10.1016/0304-4076(92)90104-Y](https://doi.org/10.1016/0304-4076%2892%2990104-Y).

<a name="ref-9"></a> [9] MARCELLINO, M., STOCK, J. H., and WATSON, M. W. (2006). A Comparison of Direct and Iterated Multistep AR Methods for Forecasting Macroeconomic Time Series. *Journal of Econometrics*, 135(1–2), 499–526. [https://doi.org/10.1016/j.jeconom.2005.07.020](https://doi.org/10.1016/j.jeconom.2005.07.020).

<a name="ref-10"></a> [10] AKAIKE, H. (1974). A New Look at the Statistical Model Identification. *IEEE Transactions on Automatic Control*, 19(6), 716–723. [https://doi.org/10.1109/TAC.1974.1100705](https://doi.org/10.1109/TAC.1974.1100705).

<a name="ref-11"></a> [11] NEWEY, W. K., and WEST, K. D. (1987). A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix. *Econometrica*, 55(3), 703–708. [https://doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).

## Appendix

### Appendix A.1. Group Contributions

| Group Member | Student ID | Main Responsibilities |
| --- | --- | --- |
| Zhang Wantai | [To be completed] | Selected the research topic, located relevant literature and data, and collaborated with Jiang Ying on the empirical analysis. |
| Jiang Ying | [To be completed] | Wrote the course report, ran the empirical analysis, and produced the corresponding figures. |
| Lai Yidi | [To be completed] | Delivered the oral presentation. |
| Fu Yuanqiu | [To be completed] | Co-created the presentation slides. |
| Yang Xinying | [To be completed] | Co-created the presentation slides. |

### Appendix A.2. Use of AI-Assisted Tools

The group used Codex to assist with research-code organization, implementation of the paired forecasting procedure, and independent reproduction of forecast errors and statistical tests.

Key implementation requirements included:

- Restricting the main forecasting specification to the AR and ARX models.
- Ensuring that training observations satisfy the condition that the target month does not exceed the forecast origin.
- Applying the Holm correction to the three main forecasting-horizon p-values.

Automated checks covered training-sample cutoffs, forecast-date alignment, sensitivity to changes in future data, and independent recalculation of forecast metrics and statistical tests.

All empirical outputs and statistical results were checked against the generated data and code. The group should additionally document its own manual review, modifications, and final verification before submission.

### Appendix A.3. Lead–Lag Correlations Between the GSCPI and Goods Inflation

**Table A.1. Contemporaneous and Lead Correlations Between the GSCPI Level and Goods Inflation**

| Lead (Months) | Period      | Observations | Pearson Correlation |
| ------------- | ----------- | ------------ | ------------------- |
| 0             | Full sample | 349          | 0.334               |
| 1             | Full sample | 348          | 0.311               |
| 3             | Full sample | 346          | 0.247               |
| 6             | Full sample | 343          | 0.247               |
| 0             | Pre-2020    | 268          | 0.280               |
| 1             | Pre-2020    | 267          | 0.192               |
| 3             | Pre-2020    | 265          | 0.004               |
| 6             | Pre-2020    | 262          | 0.104               |
| 0             | 2020 onward | 81           | 0.417               |
| 1             | 2020 onward | 80           | 0.443               |
| 3             | 2020 onward | 78           | 0.457               |
| 6             | 2020 onward | 75           | 0.345               |

The descriptive correlations indicate that the relationship between supply chain pressure and future goods inflation differs across periods. In particular, the three-month lead correlation increases substantially in the post-2020 period relative to the pre-2020 period.

These correlations are calculated over the broader descriptive sample, including observations outside the model estimation and evaluation periods. They should therefore be distinguished from the forecasting results in Table 4.3, which are calculated using the paired out-of-sample forecasts and classified according to their target months.

### Appendix A.4. Replication Materials

The main replication files are provided in the project repository:

- `ar_arx_forecasts.csv`: Monthly paired forecasts generated by the AR and ARX models.
- `ar_arx_metrics.csv`: Forecast evaluation metrics, including RMSE, MAE, and mean error.
- `ar_arx_cw.csv`: Clark–West test statistics, one-sided p-values, and Holm-adjusted p-values.

The model configuration document records the selected lag orders, AIC values, training-sample boundaries, and forecast dates. The repository README provides the commands required to reproduce the empirical analysis. Independent reproduction and validation results are documented in `final_audit.md`.
