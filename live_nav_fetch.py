# live_nav_fetch.py — Task 4 & 5: Fetch live NAV from mfapi.in
import requests
import pandas as pd
import time
import os

os.makedirs("data/raw", exist_ok=True)

# ─── Helper function ───────────────────────────────────────
def fetch_nav(scheme_code, name):
    url = f"https://api.mfapi.in/mf/{scheme_code}"
    print(f"\nFetching {name} ({scheme_code})...")

    response = requests.get(url, timeout=10)
    response.raise_for_status()
    data = response.json()

    meta = data["meta"]
    nav_data = data["data"]

    print(f"   Fund     : {meta['scheme_name']}")
    print(f"   Category : {meta['scheme_category']}")
    print(f"   Records  : {len(nav_data)} NAV entries")

    df = pd.DataFrame(nav_data)
    df.columns = ["date", "nav"]
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")
    df["nav"] = pd.to_numeric(df["nav"])
    df["scheme_code"] = scheme_code
    df["scheme_name"] = meta["scheme_name"]
    df = df.sort_values("date").reset_index(drop=True)

    print(f"   Latest NAV: Rs.{df.iloc[-1]['nav']:.4f} on {df.iloc[-1]['date'].date()}")
    return df

# ─── Task 4: HDFC Top 100 ──────────────────────────────────
print("=" * 55)
print("TASK 4 — HDFC Top 100 Direct")
print("=" * 55)

df_hdfc = fetch_nav(125497, "HDFC_Top100")
df_hdfc.to_csv("data/raw/nav_125497_HDFC_Top100.csv", index=False)
print("   Saved: data/raw/nav_125497_HDFC_Top100.csv")

# ─── Task 5: 5 key schemes ─────────────────────────────────
print("\n" + "=" * 55)
print("TASK 5 — 5 Key Large Cap Schemes")
print("=" * 55)

SCHEMES = {
    119551: "SBI_Bluechip",
    120503: "ICICI_Bluechip",
    118632: "Nippon_LargeCap",
    119092: "Axis_Bluechip",
    120841: "Kotak_Bluechip",
}

all_dfs = []

for code, name in SCHEMES.items():
    try:
        df = fetch_nav(code, name)
        fname = f"data/raw/nav_{code}_{name}.csv"
        df.to_csv(fname, index=False)
        print(f"   Saved: {fname}")
        all_dfs.append(df)
        time.sleep(2)
    except Exception as e:
        print(f"   FAILED: {e}")

# ─── Combine all 5 into one CSV ────────────────────────────
combined = pd.concat(all_dfs, ignore_index=True)
combined.to_csv("data/processed/nav_history_all5.csv", index=False)

print("\n" + "=" * 55)
print(f"Combined shape: {combined.shape}")
print("Saved: data/processed/nav_history_all5.csv")
print("Tasks 4 & 5 COMPLETE!")
print("=" * 55)