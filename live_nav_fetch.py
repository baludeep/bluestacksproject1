# live_nav_fetch.py — Task 4 & 5: Fetch live NAV from mfapi.in

import requests
import pandas as pd
import time
import os

os.makedirs("data/raw", exist_ok=True)
os.makedirs("data/processed", exist_ok=True)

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

    df["date"] = pd.to_datetime(
        df["date"],
        format="%d-%m-%Y"
    )

    df["nav"] = pd.to_numeric(df["nav"])

    df["scheme_code"] = scheme_code
    df["scheme_name"] = meta["scheme_name"]

    df = df.sort_values("date").reset_index(drop=True)

    print(
        f"   Latest NAV: Rs.{df.iloc[-1]['nav']:.4f} "
        f"on {df.iloc[-1]['date'].date()}"
    )

    return df


# ─── Task 4: HDFC Large Cap ───────────────────────────────

print("=" * 55)
print("TASK 4 — HDFC Large Cap Direct")
print("=" * 55)

df_hdfc = fetch_nav(
    119018,
    "HDFC_LargeCap"
)

df_hdfc.to_csv(
    "data/raw/nav_119018_HDFC_LargeCap.csv",
    index=False
)

print(
    "   Saved: data/raw/nav_119018_HDFC_LargeCap.csv"
)

# ─── Task 5: 5 Key Large Cap Schemes ──────────────────────

print("\n" + "=" * 55)
print("TASK 5 — 5 Key Large Cap Schemes")
print("=" * 55)

SCHEMES = {
    119018: "HDFC_LargeCap",
    119598: "SBI_LargeCap",
    120586: "ICICI_LargeCap",
    118632: "Nippon_LargeCap",
    120465: "Axis_LargeCap",
    120152: "Kotak_LargeCap",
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

# ─── Combine all funds ────────────────────────────────────

combined = pd.concat(
    all_dfs,
    ignore_index=True
)

combined.to_csv(
    "data/processed/nav_history_all5.csv",
    index=False
)

# ─── Returns Summary ──────────────────────────────────────

print("\nCalculating Returns Summary...")

summary_rows = []

for df in all_dfs:

    latest_nav = df.iloc[-1]["nav"]

    def calc_return(days):

        cutoff_date = (
            df.iloc[-1]["date"]
            - pd.Timedelta(days=days)
        )

        old_rows = df[
            df["date"] <= cutoff_date
        ]

        if len(old_rows) == 0:
            return None

        old_nav = old_rows.iloc[-1]["nav"]

        return round(
            ((latest_nav - old_nav) / old_nav) * 100,
            2
        )

    summary_rows.append({

        "scheme_name":
            df["scheme_name"].iloc[0],

        "latest_nav":
            round(latest_nav, 4),

        "return_1yr":
            calc_return(365),

        "return_3yr":
            calc_return(1095),

        "return_5yr":
            calc_return(1825)

    })

returns_df = pd.DataFrame(summary_rows)

returns_df.to_csv(
    "data/processed/fund_returns_summary.csv",
    index=False
)

print("\nReturns Summary")
print(returns_df)

print(
    "\nSaved: data/processed/fund_returns_summary.csv"
)
# ─── SIP Returns Analysis ───────────────────────────────

print("\nCalculating SIP Returns...")

sip_rows = []

monthly_investment = 10000

for df in all_dfs:

    nav = df.copy()

    nav["month"] = nav["date"].dt.to_period("M")

    monthly_nav = (
        nav.groupby("month")
        .last()
        .reset_index()
    )

    total_units = 0
    total_invested = 0

    for _, row in monthly_nav.iterrows():

        units = monthly_investment / row["nav"]

        total_units += units

        total_invested += monthly_investment

    latest_nav = nav.iloc[-1]["nav"]

    final_value = total_units * latest_nav

    sip_rows.append({

        "scheme_name":
            nav["scheme_name"].iloc[0],

        "months_invested":
            len(monthly_nav),

        "total_invested":
            round(total_invested, 2),

        "final_value":
            round(final_value, 2),

        "absolute_return":
            round(
                ((final_value - total_invested)
                 / total_invested) * 100,
                2
            )
    })

sip_df = pd.DataFrame(sip_rows)

sip_df.to_csv(
    "data/processed/sip_returns.csv",
    index=False
)

print("\nSIP Returns Summary")
print(sip_df)

print(
    "\nSaved: data/processed/sip_returns.csv"
)

# ─── Final Summary ────────────────────────────────────────

print("\n" + "=" * 55)
print(f"Combined shape: {combined.shape}")
print("Saved: data/processed/nav_history_all5.csv")
print("Tasks 4 & 5 COMPLETE!")
print("=" * 55)