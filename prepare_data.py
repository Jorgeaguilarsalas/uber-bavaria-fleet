"""
================================================================================
BAVARIA FLEET DATA · Preparation Script
================================================================================
Reads the Uber case-study Excel file and produces a clean CSV with all derived
columns the dashboard needs: per-week utilization, operating model, Pareto tier,
five-dimension health scoring.

This is the analog of generate_data.py in the marketplace dashboard — except the
data is REAL case data (fictional fleet names, no confidentiality issue), so we
prepare it rather than synthesize it. The QA block at the bottom prints the key
patterns so we confirm the data tells the verified story BEFORE building the app.

Usage:  python prepare_data.py /path/to/exercise.xlsx
Output: bavaria_fleet_data.csv
================================================================================
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

# Reference year for vehicle age. Data holds calendar BUILD YEARS (2005-2022),
# mislabeled "Average Vehicle Age (years)". We compute age = REF_YEAR - build_year.
# REF_YEAR = max build year + 1 = 2023 (matches the verified analysis).
REF_YEAR = 2023

# Pareto tier boundaries on cumulative GB share of ACTIVE fleets
TIER_CUTS = {"A": 0.50, "B": 0.80, "C": 0.95}  # D is the remainder

def load_raw(path):
    df = pd.read_excel(path)
    df.columns = ["name", "gb", "growth", "supply", "veh", "age_raw",
                  "drv", "rating", "ar"]
    return df

def vehicle_age(v):
    try:
        return REF_YEAR - int(v)
    except (ValueError, TypeError):
        return np.nan

def operating_model(dpv):
    if dpv < 1.5:  return "Single-driver"
    if dpv < 2.0:  return "Mixed"
    return "Multi-driver"

# ---- Five-dimension health scoring (thresholds made EXPLICIT here) ----
def s_util(hdw, hvw):
    d_ok = 20 <= hdw <= 50
    v_ok = 75 <= hvw <= 110
    if d_ok and v_ok: return "Healthy"
    if hvw < 50 or hdw > 55 or hdw < 10: return "Critical"
    return "Warning"

def s_quality(r):
    return "Healthy" if r >= 4.7 else ("Critical" if r < 4.5 else "Warning")

def s_engage(ar):
    return "Healthy" if ar >= 0.70 else ("Critical" if ar < 0.50 else "Warning")

def s_traj(g):
    return "Healthy" if g >= 0 else ("Critical" if g < -0.10 else "Warning")

def s_modern(age):
    if pd.isna(age): return "Unknown"
    return "Healthy" if age <= 3 else ("Critical" if age > 7 else "Warning")

def main(xlsx_path):
    df = load_raw(xlsx_path)

    # Inactive groups by GB and growth flag
    df["segment_raw"] = np.where(
        df.gb > 0, "active",
        np.where(df.growth == 1.0, "Onboarding",
        np.where(df.growth == -1.0, "Churned", "active")))

    # Per-week metrics (4-week window → divide by 4)
    df["hdw"]  = df.supply / df.drv.replace(0, np.nan) / 4
    df["hvw"]  = df.supply / df.veh.replace(0, np.nan) / 4
    df["dpv"]  = df.drv / df.veh.replace(0, np.nan)
    df["gbph"] = df.gb / df.supply.replace(0, np.nan)
    df["veh_age"] = df.age_raw.apply(vehicle_age)

    # Pareto tiers on active fleets
    act = df[df.segment_raw == "active"].sort_values("gb", ascending=False).copy()
    act["cum_share"] = act.gb.cumsum() / act.gb.sum()
    def tier(s):
        if s <= TIER_CUTS["A"]: return "A"
        if s <= TIER_CUTS["B"]: return "B"
        if s <= TIER_CUTS["C"]: return "C"
        return "D"
    act["tier"] = act.cum_share.apply(tier)
    df["tier"] = act["tier"]
    df["tier"] = df.tier.fillna(df.segment_raw.map(
        {"Onboarding": "Onboarding", "Churned": "Churned"}))

    df["operating_model"] = df.dpv.apply(
        lambda d: operating_model(d) if pd.notna(d) else "—")

    # Health dimensions (active only; inactive get "—")
    def score_row(r):
        if r.segment_raw != "active":
            return pd.Series({k: "—" for k in
                ["util", "quality", "engagement", "trajectory", "modernization"]})
        return pd.Series({
            "util":          s_util(r.hdw, r.hvw),
            "quality":       s_quality(r.rating),
            "engagement":    s_engage(r.ar),
            "trajectory":    s_traj(r.growth),
            "modernization": s_modern(r.veh_age),
        })
    health = df.apply(score_row, axis=1)
    df = pd.concat([df, health], axis=1)

    dims = ["util", "quality", "engagement", "trajectory", "modernization"]
    df["health_score"] = df[dims].apply(
        lambda row: sum(1 for v in row if v == "Healthy")
        if row.iloc[0] != "—" else np.nan, axis=1)
    df["n_critical"] = df[dims].apply(
        lambda row: sum(1 for v in row if v == "Critical")
        if row.iloc[0] != "—" else np.nan, axis=1)

    out = Path(__file__).parent / "bavaria_fleet_data.csv"
    df.to_csv(out, index=False)

    # -------------------- QA: confirm the verified story --------------------
    a = df[df.tier == "A"]
    print(f"Rows: {len(df)}  |  Total GB (4w): EUR{df.gb.sum():,.0f}  "
          f"(annualised ~EUR{df.gb.sum()*13/1e6:.0f}M)")
    print("Tier counts:",
          df[df.segment_raw=='active'].tier.value_counts().reindex(['A','B','C','D']).to_dict())
    print("Inactive:", df.segment_raw.value_counts().reindex(['Onboarding','Churned']).to_dict())
    print(f"Tier A operating model: {a.operating_model.value_counts().to_dict()}")
    for g in ["Single-driver","Mixed","Multi-driver"]:
        s=a[a.operating_model==g]; print(f"   {g}: {len(s)} fleets, EUR{s.gb.sum():,.0f}")
    print(f"Tier A reaching 75h/veh/wk: {(a.hvw>=75).sum()} of {len(a)}")
    print(f"Tier A >=4/5 healthy: {(a.health_score>=4).sum()}")
    print(f"Tier A in decline (growth<0): {(a.growth<0).sum()}  "
          f"[critical<-10%: {(a.growth<-0.10).sum()}, warning: {((a.growth>=-0.10)&(a.growth<0)).sum()}]")
    print(f"Defensive pool (8 declining A, annualised): "
          f"EUR{a[a.growth<0].gb.sum()*13/1e6:.1f}M")
    # offensive — CORRECT annualisation
    gap = 75 - (a.supply.sum()/a.veh.sum()/4)
    hrs = gap * 52 * a.veh.sum()
    gbph = a.gb.sum()/a.supply.sum()
    print(f"Offensive (gap {gap:.1f}h x 52wk x {a.veh.sum()} veh = {hrs:,.0f}h "
          f"x EUR{gbph:.1f}/h = EUR{hrs*gbph/1e6:.1f}M; 40% capture EUR{hrs*gbph*0.4/1e6:.1f}M)")
    print(f"Saved {out.name}")

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else \
        "/mnt/user-data/uploads/20190717_-_KAM_Strategic_Accounts_Role__Driver_Growth_Team_-_Germany_-_Exercise_-_Data.xlsx"
    main(path)
