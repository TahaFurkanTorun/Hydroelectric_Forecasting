import warnings
import requests
import pandas as pd
from dotenv import load_dotenv
import os
from pathlib import Path

warnings.filterwarnings("ignore", message="Unverified HTTPS request")
load_dotenv(".env")

USERNAME = os.getenv("EPTR_USERNAME")
PASSWORD = os.getenv("EPTR_PASSWORD")

if not USERNAME or not PASSWORD:
    raise Exception("EPTR_USERNAME veya EPTR_PASSWORD bulunamadı.")

session = requests.Session()
session.verify = False

# --- login ---
login_url = "https://giris.epias.com.tr/cas/v1/tickets"
login_headers = {
    "Content-Type": "application/x-www-form-urlencoded",
    "Accept": "text/plain",
}
login_resp = session.post(
    login_url,
    data=f"username={USERNAME}&password={PASSWORD}",
    headers=login_headers,
)
if login_resp.status_code != 201:
    raise Exception(f"Login failed. Status code: {login_resp.status_code}")

tgt = login_resp.text.strip()
print("Login successful.")

# --- endpoint ---
data_url = "https://seffaflik.epias.com.tr/electricity-service/v1/generation/data/realtime-generation"
data_headers = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "TGT": tgt,
}

# Ay ay çekelim
month_starts = pd.date_range("2019-01-01", "2026-02-01", freq="MS")

all_parts = []

for start in month_starts:
    end = (start + pd.offsets.MonthEnd(1)).replace(hour=23)
    start_str = start.strftime("%Y-%m-%dT00:00:00+03:00")
    end_str = end.strftime("%Y-%m-%dT23:00:00+03:00")

    payload = {
        "startDate": start_str,
        "endDate": end_str
    }

    print(f"Downloading {start.strftime('%Y-%m')} ...")
    resp = session.post(data_url, json=payload, headers=data_headers)

    if resp.status_code != 200:
        print(f"FAILED for {start.strftime('%Y-%m')} -> {resp.status_code}")
        print(resp.text[:300])
        continue

    json_data = resp.json()
    items = json_data.get("items", [])
    part = pd.DataFrame(items)

    if part.empty:
        print(f"No data for {start.strftime('%Y-%m')}")
        continue

    all_parts.append(part)

if not all_parts:
    raise Exception("Hiç veri çekilemedi.")

df = pd.concat(all_parts, ignore_index=True)

# Hydroelectric = dammedHydro + river
df["timestamp"] = pd.to_datetime(df["date"])
df["value"] = df["dammedHydro"] + df["river"]

df = (
    df[["timestamp", "value"]]
    .sort_values("timestamp")
    .drop_duplicates(subset="timestamp")
)

full_index = pd.date_range(
    start="2019-01-01 00:00:00+03:00",
    end="2026-02-28 23:00:00+03:00",
    freq="h"
)

df = df.set_index("timestamp").reindex(full_index)
df.index.name = "timestamp"

missing_before = int(df["value"].isna().sum())
missing_list = df.index[df["value"].isna()].tolist()

df["value"] = df["value"].interpolate(method="time")

train = df.loc["2019-01-01 00:00:00+03:00":"2024-12-31 23:00:00+03:00"].reset_index()
test = df.loc["2025-01-01 00:00:00+03:00":"2026-02-28 23:00:00+03:00"].reset_index()

outdir = Path("data")
outdir.mkdir(exist_ok=True)

train.to_csv(outdir / "epias_hourly_train.csv", index=False)
test.to_csv(outdir / "epias_hourly_test.csv", index=False)

print("\nDONE")
print("Missing hours before interpolation:", missing_before)
print("Train rows:", len(train))
print("Test rows:", len(test))
print("First 10 missing timestamps:", missing_list[:10])
print(train.head())