# Hydroelectric Power Forecasting
### Time Series Decomposition and Regression with Weather Data

End-to-end forecasting pipeline for Turkish hydroelectric generation using hourly EPIAS data (2019–2026). Covers data acquisition, variance stabilisation, classical decomposition, weather-driven regression, and held-out evaluation.

---

## Overview

Hydroelectric generation is one of the harder series to forecast — it has a strong annual cycle driven by snowmelt, but year-to-year variability from drought and flood conditions means a fixed seasonal model leaves substantial structure behind. This project builds a progressively richer model, starting from pure time features and ending at a regression model that incorporates weather covariates and lagged values.

**Series:** Hourly hydroelectric generation (reservoir + run-of-river), sourced from the EPIAS Transparency Platform  
**Period:** 2019-01-01 to 2026-02-28  
**Train / test split:** 2019–2024 for fitting, 2025–Feb 2026 as held-out evaluation

---

## What's in the Analysis

**Part 1 — Data Acquisition and Exploration**  
Downloaded via the EPIAS API, merged reservoir and run-of-river categories, checked for missing hours, and visualised the full series with annotated events (sudden inflow spikes, spring regime shifts). Box plots by hour, day, and month reveal a strong daily dispatch cycle and a dominant spring peak driven by snowmelt.

**Part 2 — Variance Stabilisation and Classical Decomposition**  
The scatter of within-day standard deviation vs. mean showed mild heteroscedasticity, addressed with a Box-Cox transformation (λ estimated via the Guerrero method). Classical additive decomposition with m=24 extracts the daily seasonal component — but the remainder ACF still shows spikes at lag 24 multiples, indicating the simple daily model doesn't fully capture the series structure.

**Part 3 — Weather Data and Regression**  
Weather data (temperature, precipitation, snowfall) was pulled from the Open-Meteo ERA5 reanalysis API for 8 locations across Turkey chosen for their hydrological relevance — northeastern basins (Artvin, Erzurum), major dam regions (Elazig, Kahramanmaras), and reference locations. Three regression models of increasing complexity:

| Model | Features | In-sample WMAPE |
|---|---|---|
| M1 | Hour + month | 35.13% |
| M2 | M1 + weather variables | 30.92% |
| M3 | M2 + lag-1, lag-24, lag-168 | **7.05%** |

Weather variables alone add limited lift — the series is much better explained by its own past values, consistent with the strong autocorrelation visible from the start.

**Part 4 — Held-Out Evaluation**  
Both a seasonal naïve baseline (repeat same hour from prior week) and the best regression model are evaluated on the 14-month test period:

| Model | Test WMAPE |
|---|---|
| Seasonal naïve | 19.25% |
| Regression (M3) | **9.82%** |

The regression model roughly halves the naïve error. The naïve baseline remains competitive in stable stretches where the weekly pattern holds — the regression model's edge shows up most clearly during unusual generation periods where past-week values are a poor guide.

---

## Key Findings

- **Lag features dominate:** Including lag-1, lag-24, and lag-168 reduced in-sample WMAPE from 31% to 7% — far more than weather variables contributed. The series is highly autocorrelated.
- **Weather effect is indirect:** Temperature and precipitation show weak direct correlations (~0.15–0.20). Their effect on generation is likely delayed — snowpack accumulation and melt happen over weeks, not hours.
- **Classical decomposition is insufficient:** The remainder ACF shows clear spikes at daily multiples, meaning a 24-hour seasonal model misses important structure. Regression with lags cleans this up substantially.
- **Year-to-year non-stationarity:** Generation levels vary noticeably across the same calendar months in different years — drought and flood conditions create variability that a fixed seasonal model cannot handle.

---

## Stack

- **Language:** Python
- **Key packages:** `pandas`, `numpy`, `statsmodels`, `scikit-learn`, `matplotlib`, `seaborn`, `requests`
- **Data sources:** [EPIAS Transparency Platform](https://seffaflik.epias.com.tr) (electricity generation), [Open-Meteo ERA5](https://open-meteo.com) (weather reanalysis)
- **Report format:** Quarto (`.qmd` → self-contained HTML)

---

## Files

| File | Description |
|---|---|
| `HW1_Decomposition.qmd` | Full analysis source (Quarto/Python) |
| `HW1_Decomposition.html` | Rendered report — open in browser |
| `epias_download.py` | Data acquisition script (requires EPIAS credentials) |
| `requirements.txt` | Python dependencies |
| `data/` | Train/test CSVs for energy and weather series |
