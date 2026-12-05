import json
import time
import urllib.request
import joblib
import pandas as pd

DB = "https://smart-irrigation-25dcb-default-rtdb.europe-west1.firebasedatabase.app"
DRY, WET, THRESH = 4095, 50, 35
MIN_ROWS = 6

model = joblib.load("irrigation_model.pkl")


def get_json(path):
    with urllib.request.urlopen(f"{DB}/{path}.json", timeout=15) as r:
        return json.loads(r.read())


def put_json(path, obj):
    req = urllib.request.Request(
        f"{DB}/{path}.json",
        data=json.dumps(obj).encode(),
        method="PUT",
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        r.read()


def run_once():
    data = get_json('readings?orderBy="$key"&limitToLast=300')
    return data


def predict():
    url = f'{DB}/readings.json?orderBy="$key"&limitToLast=300'
    with urllib.request.urlopen(url, timeout=15) as r:
        data = json.loads(r.read())

    if not data:
        print("no readings found")
        return

    df = pd.DataFrame(data.values())
    df["time"] = pd.to_datetime(df["ts"], unit="s")
    df = df[df["time"] > "2026-01-01"].sort_values("time").set_index("time")

    d = df["raw"].resample("1min").mean().dropna().to_frame()
    if len(d) < MIN_ROWS:
        print("not enough data yet")
        return

    d["pct"] = ((DRY - d["raw"]) / (DRY - WET) * 100).clip(0, 100)
    d["delta_5"] = d["pct"] - d["pct"].shift(5)
    d["delta_15"] = d["pct"] - d["pct"].shift(15)
    d["hour"] = d.index.hour

    last = d.dropna().tail(1)
    if last.empty:
        print("not enough history for features")
        return

    X = last[["pct", "delta_5", "delta_15", "hour"]]
    current = float(last["pct"].iloc[0])
    future = float(model.predict(X)[0])
    future = max(0.0, min(100.0, future))

    need_water = (current < THRESH) or (future < THRESH)

    result = {
        "current_pct": round(current, 1),
        "predicted_pct": round(future, 1),
        "irrigate": bool(need_water),
        "updated": int(time.time()),
    }
    put_json("prediction", result)
    print(result)


while True:
    try:
        predict()
    except Exception as e:
        print("error:", e)
    time.sleep(30)