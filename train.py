import json
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
import joblib

DRY, WET, THRESH, HORIZON_MIN = 4095, 50, 35, 30

# 1. Read the file
data = json.load(open("readings.json"))
if "readings" in data:
    data = data["readings"]

df = pd.DataFrame(data.values())
print("columns:", list(df.columns), "rows:", len(df))

df["time"] = pd.to_datetime(df["ts"], unit="s")
df = df.sort_values("time").set_index("time")

# Remove old readings with wrong timestamps
df = df[df.index > "2026-01-01"]
print("rows after filter:", len(df))

# 2. One-minute average (reduces noise)
d = df["raw"].resample("1min").mean().dropna().to_frame()
d["pct"] = ((DRY - d["raw"]) / (DRY - WET) * 100).clip(0, 100)

# 3. Features (from the past)
d["delta_5"] = d["pct"] - d["pct"].shift(5)
d["delta_15"] = d["pct"] - d["pct"].shift(15)
d["hour"] = d.index.hour

# 4. Target: moisture after HORIZON_MIN minutes
d["target"] = d["pct"].shift(-HORIZON_MIN)
d = d.dropna()
print("training rows:", len(d))

X = d[["pct", "delta_5", "delta_15", "hour"]]
y = d["target"]

# 5. Time-based split: older for training, newer for testing
split = int(len(d) * 0.8)
Xtr, Xte = X[:split], X[split:]
ytr, yte = y[:split], y[split:]

# 6. Training
model = RandomForestRegressor(n_estimators=200, random_state=42)
model.fit(Xtr, ytr)

# 7. Evaluation
pred = model.predict(Xte)
print("MAE (%):", round(mean_absolute_error(yte, pred), 2))
print("Irrigation needed in", int((pred < THRESH).sum()), "of", len(pred), "test points")

# 8. Save the model
joblib.dump(model, "irrigation_model.pkl")
print("Model saved")