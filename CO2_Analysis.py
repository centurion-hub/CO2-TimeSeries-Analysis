# -*- coding: utf-8 -*-

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import statsmodels.api as sm
from statsmodels.tsa.stattools import adfuller
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf

plt.style.use('fivethirtyeight')

print("Loading co2.csv ...")

df = pd.read_csv("co2.csv", parse_dates=["date"])
df["date"] = pd.to_datetime(df["date"], format="%Y%m%d")
df.set_index("date", inplace=True)

print(df.head())
print("Missing:", df.isnull().sum())

# ---- Resample Monthly ----
y = df["co2"].resample("MS").mean()
y = y.fillna(method="bfill")

# ---- Plot ----
plt.figure(figsize=(10, 6))
y.plot()
plt.title("Monthly CO₂ Levels (ppm)")
plt.xlabel("Year")
plt.ylabel("CO₂ (ppm)")
plt.show()

# ---- Rolling mean/std ----
rollingmean = y.rolling(window=12).mean()
rollingstd = y.rolling(window=12).std()

plt.figure(figsize=(10, 6))
plt.plot(y, label="Original")
plt.plot(rollingmean, label="12-month Mean", color="red")
plt.legend()
plt.show()

plt.figure(figsize=(10, 6))
plt.plot(rollingstd, label="Rolling Std", color="black")
plt.legend()
plt.show()

# ---- Seasonal Decomposition ----
deco = sm.tsa.seasonal_decompose(y, model='additive', period=12)
deco.plot()
plt.show()

# ---- ADF Test ----
def run_adf(series, name="Series"):
    print(f"\nADF for {name}")
    result = adfuller(series.dropna())
    print("ADF:", result[0])
    print("p-value:", result[1])
    for k, v in result[4].items():
        print(f"{k}: {v}")

run_adf(y, "CO₂ Monthly Series")

# ---- ACF / PACF ----
plot_acf(y.dropna(), lags=40)
plt.show()

plot_pacf(y.dropna(), lags=40)
plt.show()

# ---- SARIMAX ----
model = sm.tsa.statespace.SARIMAX(y, order=(1, 1, 1))
results = model.fit()

print(results.summary())
results.plot_diagnostics(figsize=(12, 8))
plt.show()

# ---- Forecast ----
pred = results.get_prediction(start="1998-01-01")
pred_ci = pred.conf_int()

plt.figure(figsize=(10, 6))
ax = y["1980":].plot(label="Observed")
pred.predicted_mean.plot(ax=ax, label="Forecast")
ax.fill_between(pred_ci.index, pred_ci.iloc[:,0], pred_ci.iloc[:,1], alpha=0.2)
plt.legend()
plt.show()

print("Done.")
