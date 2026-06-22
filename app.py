"""
================================================================================
BAVARIA FLEET OPERATIONS · Uber Rides Case Dashboard
================================================================================
Interview-defense artifact for the Uber Fleetpartner Growth case (Question 1).
Built on the REAL case data (178 fictional fleets) — the numbers shown are the
actual answer being defended.

Follows the Dashboard Replication Guide: one principle per tab, KPI->chart->table
->drill-down, functional colour only, caveats co-located, controls let the panel
pressure-test live.

  1. Diagnose before levering  — utilization is three stories, not one
  2. Grow with discipline       — multi-shift conversion gates + a deferred case
  3. Fleet accountability       — five-dimension scorecard, priority, CTA, 2x2
  4. Fleet economics            — defensive EUR12M vs offensive EUR3.2M, live sliders

Health thresholds are adjustable from ONE panel in the sidebar (governs tabs
1-3 consistently); defaults reproduce the verified answer.

Author: Jorge Aguilar  ·  https://portfolio.j-l-aguilar-salas.workers.dev/
================================================================================
"""
from __future__ import annotations
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Bavaria Fleet Ops · Uber Rides Case",
                   page_icon="\u25C6", layout="wide", initial_sidebar_state="expanded")

# ---- Operational palette (from the guide — restraint, not flash) ----
COLOR_INK = "#1F2937"; COLOR_MUTED = "#6B7280"
COLOR_BAD = "#991B1B"; COLOR_WARN = "#B45309"; COLOR_GOOD = "#065F46"
COLOR_ACCENT = "#1E40AF"; COLOR_PANEL = "#F3F4F6"; COLOR_PANEL_DARK = "#E5E7EB"
COLOR_BG = "#FFFFFF"


# ---- Access gate: password via Streamlit secrets. No secret set (e.g. local dev) -> open. ----
def _app_password():
    try:
        return st.secrets["app_password"]
    except Exception:
        return None


def _check_password():
    required = _app_password()
    if not required:
        return True  # no secret configured -> open (local development)
    if st.session_state.get("auth_ok"):
        return True

    def _submit():
        st.session_state["auth_ok"] = (st.session_state.get("pw_input", "") == required)

    st.markdown(f"<h3 style='color:{COLOR_INK};margin-bottom:2px;'>Bavaria Fleet Ops \u00b7 Uber Rides case</h3>",
                unsafe_allow_html=True)
    st.caption("Enter the access password to view the dashboard.")
    st.text_input("Password", type="password", key="pw_input", on_change=_submit)
    if st.session_state.get("auth_ok") is False and st.session_state.get("pw_input"):
        st.error("Incorrect password \u2014 please try again.")
    return bool(st.session_state.get("auth_ok"))


if not _check_password():
    st.stop()

TIER_COLORS = {"A": "#1E3A5F", "B": "#2E6CA8", "C": "#7FA8C9", "D": "#B8C4CF",
               "Onboarding": "#0E7490", "Churned": COLOR_MUTED}
TIER_LABEL = {"A": "A \u00b7 Strategic", "B": "B \u00b7 Growth", "C": "C \u00b7 Develop",
              "D": "D \u00b7 Tail", "Onboarding": "Onboarding", "Churned": "Churned"}
STATE_COLOR = {"Healthy": COLOR_GOOD, "Warning": COLOR_WARN, "Critical": COLOR_BAD,
               "Unknown": COLOR_MUTED, "\u2014": COLOR_MUTED}

WEEKS_PER_YEAR = 52
# Assumed share of incremental Gross Bookings the FLEET OWNER nets after Uber commission
# and driver pay. NOT in the dataset — an explicit, adjustable assumption used only to put
# the conversion pitch in the owner's own economics.
OWNER_NET = 0.15
V_DEFER = "Defer \u2014 stabilize first"   # named to avoid a backslash inside f-strings (pre-3.12)
# Threshold defaults (reproduce the verified answer)
DEF_FLOOR = 75; DEF_Q = 4.7; DEF_AR = 0.70; DEF_DECLINE = -0.10
DATA_PATH = Path(__file__).parent / "bavaria_fleet_data.csv"


@st.cache_data(show_spinner=False)
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)
    df["is_active"] = df["segment_raw"] == "active"
    df["gb_annual"] = df["gb"] * 13
    df["first_name"] = df["name"].str.split().str[0]
    return df


# ============================================================
# UI HELPERS
# ============================================================
def kpi_card(label, value, sub="", color=COLOR_INK):
    st.markdown(f"""
        <div style="background:{COLOR_BG};border:1px solid {COLOR_PANEL_DARK};
            border-left:4px solid {color};padding:14px 18px;border-radius:4px;height:100%;">
          <div style="color:{COLOR_MUTED};font-size:11px;font-weight:600;
               letter-spacing:1px;text-transform:uppercase;">{label}</div>
          <div style="color:{color};font-size:28px;font-weight:700;margin-top:4px;
               font-feature-settings:'tnum';">{value}</div>
          <div style="color:{COLOR_MUTED};font-size:12px;margin-top:4px;">{sub}</div>
        </div>""", unsafe_allow_html=True)


def section_header(title, subtitle=""):
    sub = (f'<div style="font-size:13px;color:{COLOR_MUTED};margin-top:4px;'
           f'font-style:italic;">{subtitle}</div>') if subtitle else ""
    st.markdown(f"""
        <div style="margin:28px 0 16px 0;padding-bottom:8px;border-bottom:2px solid {COLOR_INK};">
          <div style="font-size:22px;font-weight:700;color:{COLOR_INK};">{title}</div>{sub}
        </div>""", unsafe_allow_html=True)


def pattern_translation(domain_shown, transferable_to, principle):
    st.markdown(f"""
        <div style="background:{COLOR_PANEL};border-left:4px solid {COLOR_ACCENT};
             padding:14px 18px;border-radius:3px;margin:6px 0 20px 0;">
          <div style="font-size:10px;font-weight:700;color:{COLOR_ACCENT};
               letter-spacing:2px;margin-bottom:8px;">PATTERN TRANSLATION</div>
          <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;font-size:12px;">
            <div><div style="color:{COLOR_MUTED};font-weight:600;text-transform:uppercase;
                 letter-spacing:1px;font-size:10px;">Principle</div>
                 <div style="color:{COLOR_INK};margin-top:4px;">{principle}</div></div>
            <div><div style="color:{COLOR_MUTED};font-weight:600;text-transform:uppercase;
                 letter-spacing:1px;font-size:10px;">Domain shown</div>
                 <div style="color:{COLOR_INK};margin-top:4px;">{domain_shown}</div></div>
            <div><div style="color:{COLOR_MUTED};font-weight:600;text-transform:uppercase;
                 letter-spacing:1px;font-size:10px;">Applies equally to</div>
                 <div style="color:{COLOR_INK};margin-top:4px;">{transferable_to}</div></div>
          </div>
        </div>""", unsafe_allow_html=True)


def caveat(text):
    st.markdown(f"""
        <div style="background:#FFFBEB;border:1px solid #FDE68A;border-radius:3px;
             padding:10px 14px;margin:8px 0;font-size:12px;color:{COLOR_INK};">
          <span style="color:{COLOR_WARN};font-weight:700;">CAVEAT</span> &nbsp;{text}
        </div>""", unsafe_allow_html=True)


def tier_pill(tier):
    c = TIER_COLORS.get(tier, COLOR_MUTED)
    return (f'<span style="background:{c};color:#FFF;padding:2px 8px;border-radius:3px;'
            f'font-size:11px;font-weight:600;letter-spacing:0.5px;">{TIER_LABEL.get(tier,tier)}</span>')


def value_gradient(value, vmin, vmax, palette="green"):
    if pd.isna(value):
        return ""
    intensity = 0.5 if vmax == vmin else max(0.0, min(1.0, (value - vmin) / (vmax - vmin)))
    if palette == "red":
        r = int(254 + (153 - 254) * intensity); g = int(226 + (27 - 226) * intensity); b = g
    elif palette == "green":
        r = int(209 + (6 - 209) * intensity); g = int(250 + (95 - 250) * intensity); b = int(229 + (70 - 229) * intensity)
    elif palette == "blue":
        r = int(219 + (30 - 219) * intensity); g = int(234 + (64 - 234) * intensity); b = int(254 + (175 - 254) * intensity)
    else:
        return ""
    text = "#1F2937" if intensity < 0.55 else "#FFFFFF"
    return f"background-color: rgb({r},{g},{b}); color: {text};"


def state_cell(state):
    c = STATE_COLOR.get(state, COLOR_MUTED)
    pale = {"Healthy": "#D1FAE5", "Warning": "#FEF3C7", "Critical": "#FEE2E2"}.get(state, "#F3F4F6")
    return f"background-color:{pale}; color:{c}; font-weight:600;"


PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="system-ui, sans-serif", color=COLOR_INK, size=12),
    margin=dict(l=10, r=10, t=30, b=10), legend=dict(orientation="h", y=-0.18),
)


# ============================================================
# HEALTH SCORING — parameterized so thresholds are adjustable live
# ============================================================
def score_health(df, floor, q_healthy, ar_healthy, decline_crit):
    q_crit = q_healthy - 0.2
    ar_crit = ar_healthy - 0.20
    out = df.copy()

    def util(r):
        if r.segment_raw != "active": return "\u2014"
        d_ok = 20 <= r.hdw <= 50; v_ok = floor <= r.hvw <= 110
        if d_ok and v_ok: return "Healthy"
        if r.hvw < 50 or r.hdw > 55 or r.hdw < 10: return "Critical"
        return "Warning"

    def qual(r):
        if r.segment_raw != "active": return "\u2014"
        return "Healthy" if r.rating >= q_healthy else ("Critical" if r.rating < q_crit else "Warning")

    def eng(r):
        if r.segment_raw != "active": return "\u2014"
        return "Healthy" if r.ar >= ar_healthy else ("Critical" if r.ar < ar_crit else "Warning")

    def traj(r):
        if r.segment_raw != "active": return "\u2014"
        return "Healthy" if r.growth >= 0 else ("Critical" if r.growth < decline_crit else "Warning")

    def modern(r):
        if r.segment_raw != "active" or pd.isna(r.veh_age): return "\u2014" if r.segment_raw != "active" else "Unknown"
        return "Healthy" if r.veh_age <= 3 else ("Critical" if r.veh_age > 7 else "Warning")

    out["util"] = df.apply(util, axis=1)
    out["quality"] = df.apply(qual, axis=1)
    out["engagement"] = df.apply(eng, axis=1)
    out["trajectory"] = df.apply(traj, axis=1)
    out["modernization"] = df.apply(modern, axis=1)
    dims = ["util", "quality", "engagement", "trajectory", "modernization"]
    out["health_score"] = out.apply(
        lambda r: sum(1 for d in dims if r[d] == "Healthy") if r.segment_raw == "active" else np.nan, axis=1)
    out["n_critical"] = out.apply(
        lambda r: sum(1 for d in dims if r[d] == "Critical") if r.segment_raw == "active" else np.nan, axis=1)
    return out


def priority_and_cta(df, w_size=0.40, w_decline=0.30, w_frag=0.10, w_profit=0.20):
    out = df.copy()
    act = out[out.segment_raw == "active"].copy()

    def norm(s):                      # 0-1 within group; 0 when no spread
        lo, hi = s.min(), s.max()
        return (s - lo) / (hi - lo) if hi > lo else pd.Series(0.0, index=s.index)

    parts = []
    for _, g in act.groupby("tier"):
        size = norm(g.gb)
        decline = norm(g.growth.apply(lambda x: max(0.0, -x)))
        frag = norm(g.n_critical.fillna(0))
        profit = norm(g.gbph)
        idx = w_size * size + w_decline * decline + w_frag * frag + w_profit * profit
        gg = g.copy(); gg["priority_score"] = idx
        gg["priority_rank"] = gg.priority_score.rank(ascending=False, method="first")
        parts.append(gg)
    scored = pd.concat(parts) if parts else act
    out["priority_score"] = scored["priority_score"]
    out["priority_rank"] = scored["priority_rank"]

    def cta(r):
        if r.segment_raw != "active":
            return "Activate \u00b7 30-day ramp" if r.tier == "Onboarding" else "Win-back analysis"
        hs = r.health_score if pd.notna(r.health_score) else 0
        nc = r.n_critical if pd.notna(r.n_critical) else 0
        if r.tier == "D":
            return "Nurture \u00b7 promotion watch" if hs >= 3 else "Automate \u00b7 quarterly"
        if r.tier == "C":
            if r.trajectory == "Critical" or nc >= 2: return "Improve plan (90d) or exit"
            if hs >= 3:                                return "Promotion candidate \u2192 B"
            return "Monitor \u00b7 monthly"
        if nc >= 2:                     return "Escalate \u00b7 senior KAM"
        if r.trajectory == "Critical":  return "Stabilize \u00b7 diagnostic <7d"
        if r.engagement == "Critical":  return "AR fix \u00b7 worst drivers"
        if r.quality == "Critical":     return "Quality \u00b7 coaching + audits"
        if r.util != "Healthy":
            return ("Build 2nd-shift case" if r.operating_model in ("Single-driver", "Mixed")
                    else "Demand / dispatch diagnostic")
        return "Defend & grow"
    out["cta"] = out.apply(cta, axis=1)
    return out


DIM_HELP = {
    "Utilization": "Healthy: driver 20\u201350h/wk AND vehicle 75\u2013110h/wk. "
                   "Critical: vehicle <50h, or driver >55h or <10h. Else Warning.",
    "Quality": "Average driver rating. Healthy \u2265 4.7 \u00b7 Warning 4.5\u20134.7 \u00b7 Critical < 4.5 "
               "(thresholds adjustable in the sidebar).",
    "Engagement": "Average driver acceptance rate. Healthy \u2265 70% \u00b7 Warning 50\u201370% \u00b7 Critical < 50%.",
    "Trajectory": "GB growth vs prior period. Healthy \u2265 0% \u00b7 Warning \u221210% to 0% \u00b7 Critical < \u221210%.",
    "Modernization": "Vehicle age (build year). Healthy \u2264 3y \u00b7 Warning 4\u20137y \u00b7 Critical > 7y.",
    "Health": "Count of dimensions scoring Healthy, out of 5.",
    "Priority": "Weighted rank within the tier (weights set in the sidebar): size, decline "
                "severity, fragility, and profitability per hour, each scaled 0\u20131 in-tier. 1 = call first.",
    "Next action": "Single highest-priority CTA implied by the worst dimension and the operating model.",
    "GB (4w)": "Gross Bookings over the 4-week window. The tier (scale/value) axis.",
    "EUR/hr": "Gross Bookings per online hour \u2014 revenue density. Higher = an idle hour here is worth "
              "more to recover. Revenue, not margin.",
}


# ============================================================
# BENEFITS ENGINE (Q2)  \u2014 tier eligibility (ceiling) x situational trigger
# Each benefit resolves per fleet to Active / Available / Locked.
# Triggers reuse signals the dashboard already computes (no new data).
# ============================================================
TIER_ORDER = {"A": 0, "B": 1, "C": 2, "D": 3}


def _under(r, floor):     # vehicle under-used
    return pd.notna(r.hvw) and r.hvw < floor

def _single(r):
    return r.operating_model in ("Single-driver", "Mixed")

def _flag(r):             # Flagship-package fleet (exclusive perks)
    return getattr(r, "package", "") == "Flagship"

# name, category, tier set, tag, conditional(bool), trigger(row,floor)->bool, reason
BENEFITS = [
    # ===== ECONOMIC (9) =====
    ("Locked annual commission", "Economic", {"A"}, "Cost", True,
     lambda r, f, dc: True, "Tier A \u2014 rate locked for the year"),
    ("Vehicle financing / capex subsidy", "Economic", {"A", "B"}, "Grow", True,
     lambda r, f, dc: _single(r) and _under(r, f) and r.growth >= dc,
     "Under-used + room to fund a 2nd vehicle/driver"),
    ("Fleet weekly volume bonus", "Economic", {"A", "B"}, "Grow", True,
     lambda r, f, dc: r.growth >= 0, "Positive trajectory \u2014 reward and push volume"),
    ("Faster / same-day payout", "Economic", {"A", "B"}, "Cost", True,
     lambda r, f, dc: r.drv >= 4, "Employed drivers \u2014 cash-flow relief"),
    ("Volume guarantee (ramp)", "Economic", {"A", "B", "Onboarding"}, "Grow", True,
     lambda r, f, dc: (_single(r) and _under(r, f)) or (r.tier == "Onboarding" and r.supply > 0),
     "Second-shift / activation ramp \u2014 demand floor"),
    ("Cashback (performance rebate)", "Economic", {"A", "B"}, "Grow", True,
     lambda r, f, dc: pd.notna(r.health_score) and r.health_score >= 3, "Strong operator \u2014 performance rebate"),
    ("Min earnings/hour (selective)", "Economic", {"A", "B"}, "Defend", True,
     lambda r, f, dc: r.growth < dc, "At-risk fleet \u2014 selective earnings floor"),
    ("Tiered commission structure", "Economic", {"A", "B", "C", "D"}, "Cost", False, None, None),
    ("Tiered driver bonuses", "Economic", {"A", "B", "C", "D"}, "Grow", False, None, None),
    ("Remediation incentive (cashback / commission relief)", "Economic", {"A", "B"}, "Defend", True,
     lambda r, f, dc: r.quality == "Critical" or r.engagement == "Critical",
     "AM-initiated \u2014 temporary cashback / commission relief while fixing quality or acceptance"),
    # ===== OPERATIONAL (13) =====
    ("Weekly demand forecast", "Operational", {"A", "B"}, "Grow", True,
     lambda r, f, dc: _under(r, f), "Under-used \u2014 plan shifts against demand"),
    ("Priority airport dispatch", "Operational", {"A"}, "Grow", True,
     lambda r, f, dc: r.engagement in ("Critical", "Warning"),
     "Low acceptance \u2014 route higher-margin airport trips to lift it"),
    ("Driver recruitment support", "Operational", {"A", "B", "Onboarding"}, "Grow", True,
     lambda r, f, dc: (r.operating_model == "Single-driver" and _under(r, f)) or r.tier == "Onboarding",
     "Needs drivers for a 2nd shift / activation"),
    ("Dispatch-quality advocacy", "Operational", {"A", "B"}, "Reliability", True,
     lambda r, f, dc: r.operating_model == "Multi-driver" and _under(r, f),
     "Already multi-driver but idle \u2014 demand, not staffing"),
    ("Workshop partnerships", "Operational", {"A", "B"}, "Cost", True,
     lambda r, f, dc: pd.notna(r.veh_age) and r.veh_age > 3, "Aging vehicles \u2014 cut maintenance cost"),
    ("Priority Reserve dispatch", "Operational", {"A", "B"}, "Grow", False, None, None),
    ("Priority special-event dispatch", "Operational", {"A", "B"}, "Grow", False, None, None),
    ("Live demand heat map", "Operational", {"A", "B"}, "Grow", False, None, None),
    ("Surge transparency & reporting", "Operational", {"A", "B"}, "Reliability", False, None, None),
    ("Driver-level analytics (free)", "Operational", {"A", "B"}, "Reliability", False, None, None),
    ("Parking partnerships", "Operational", {"A", "B"}, "Cost", False, None, None),
    ("Car branding program", "Operational", {"A", "B"}, "Grow", False, None, None),
    ("Branding up-front payment", "Operational", {"A", "B"}, "Grow", True,
     lambda r, f, dc: pd.notna(r.health_score) and r.health_score >= 3 and r.growth >= 0,
     "Healthy / growing \u2014 up-front cash to wrap the fleet in Uber branding"),
    ("LABO documentation support", "Operational", {"A", "B", "C", "D"}, "Reliability", False, None, None),
    # ===== RELATIONAL (7) =====
    ("Named senior KAM", "Relational", {"A"}, "Defend", True,
     lambda r, f, dc: True, "Tier A \u2014 dedicated senior KAM"),
    ("Quarterly executive touchpoints", "Relational", {"A", "B"}, "Defend", True,
     lambda r, f, dc: r.growth < 0 or (pd.notna(r.n_critical) and r.n_critical >= 2),
     "Declining / fragile \u2014 retention escalation"),
    ("German-language hotline", "Relational", {"A"}, "Reliability", False, None, None),
    ("Ticket priority SLA", "Relational", {"A", "B"}, "Reliability", False, None, None),
    ("Best-practice peer network", "Relational", {"A", "B"}, "Defend", False, None, None),
    ("Local market advisory council", "Relational", {"A"}, "Defend", True,
     lambda r, f, dc: _flag(r), "Flagship \u2014 seat on the local market advisory council"),
    ("Recognition program", "Relational", {"A", "B", "C"}, "Defend", False, None, None),
    # ===== STRATEGIC (6) =====
    ("Performance-tied annual contract", "Strategic", {"A"}, "Defend", True,
     lambda r, f, dc: _flag(r) and pd.notna(r.health_score) and r.health_score >= 3 and r.growth >= dc,
     "Flagship \u2014 lock the partnership on a performance-tied contract"),
    ("EV / modernization co-investment", "Strategic", {"A", "B"}, "Invest", True,
     lambda r, f, dc: (pd.notna(r.veh_age) and r.veh_age > 7) or
                      (pd.notna(r.health_score) and r.health_score >= 4 and r.growth > 0),
     "Old fleet to renew, or healthy+growing fleet to co-invest in EV"),
    ("Multi-city expansion support", "Strategic", {"A"}, "Grow", True,
     lambda r, f, dc: _flag(r) and pd.notna(r.health_score) and r.health_score >= 4 and r.growth > 0,
     "Flagship \u2014 healthy + growing, ready to expand"),
    ("Multi-year framework agreement", "Strategic", {"A", "B"}, "Defend", False, None, None),
    ("Early product access", "Strategic", {"A"}, "Grow", True,
     lambda r, f, dc: _flag(r), "Flagship \u2014 early access to new products"),
    ("Cashback review (Flagship)", "Strategic", {"A"}, "Grow", True,
     lambda r, f, dc: _flag(r), "Flagship \u2014 cashback rate actively reviewed and improved"),
    ("Commission review (Flagship)", "Strategic", {"A"}, "Cost", True,
     lambda r, f, dc: _flag(r), "Flagship \u2014 periodic negotiated commission revision"),
    ("Earnings/hour floor (committed hours)", "Strategic", {"A"}, "Defend", True,
     lambda r, f, dc: _flag(r), "Flagship \u2014 negotiated per-hour earnings floor on committed hours"),
    ("Regulatory voice", "Strategic", {"A", "B", "C", "D"}, "Defend", False, None, None),
]
BENEFIT_CATEGORIES = ["Economic", "Operational", "Relational", "Strategic"]
FLAGSHIP_EXCLUSIVE = {"Multi-city expansion support", "Early product access", "Local market advisory council",
                      "Performance-tied annual contract", "Cashback review (Flagship)",
                      "Commission review (Flagship)", "Earnings/hour floor (committed hours)"}
PKG_LEVELS = ["Essential", "Growth", "Strategic", "Flagship"]
PKG_LEVEL_RANK = {lv: i for i, lv in enumerate(PKG_LEVELS)}


def benefit_level(b):
    """First package level at which a benefit unlocks (cumulative ladder)."""
    name, cat, tiers = b[0], b[1], b[2]
    if name in FLAGSHIP_EXCLUSIVE:
        return "Flagship"
    if "C" in tiers or "D" in tiers:
        return "Essential"
    if "B" in tiers:
        return "Growth"
    return "Strategic"
# Provisional audit mapping: which health dimension each benefit primarily serves.
# U=Utilization Q=Quality E=Engagement T=Trajectory M=Modernization  "-"=retention/relationship/compliance
BENEFIT_DIMENSION = {
    "Locked annual commission": "-", "Vehicle financing / capex subsidy": "U",
    "Fleet weekly volume bonus": "T", "Faster / same-day payout": "E", "Volume guarantee (ramp)": "U",
    "Cashback (performance rebate)": "T", "Min earnings/hour (selective)": "T", "Tiered commission structure": "-",
    "Tiered driver bonuses": "E", "Weekly demand forecast": "U", "Priority airport dispatch": "E",
    "Driver recruitment support": "U", "Dispatch-quality advocacy": "U", "Workshop partnerships": "M",
    "Priority Reserve dispatch": "E", "Priority special-event dispatch": "E", "Live demand heat map": "U",
    "Surge transparency & reporting": "E", "Driver-level analytics (free)": "Q", "Parking partnerships": "-",
    "Car branding program": "M", "LABO documentation support": "-", "Named senior KAM": "-",
    "Quarterly executive touchpoints": "T", "German-language hotline": "-", "Ticket priority SLA": "-",
    "Best-practice peer network": "Q", "Local market advisory council": "-", "Recognition program": "-",
    "Performance-tied annual contract": "T", "EV / modernization co-investment": "M",
    "Multi-city expansion support": "T", "Multi-year framework agreement": "-", "Early product access": "-",
    "Regulatory voice": "-",
}
DIM_LABEL = {"U": "Utilization", "Q": "Quality", "E": "Engagement", "T": "Trajectory",
             "M": "Modernization", "-": "Retention / other"}
TAG_COLOR = {"Grow": COLOR_GOOD, "Cost": COLOR_ACCENT, "Defend": COLOR_BAD,
             "Reliability": COLOR_WARN, "Invest": "#0E7490"}


def benefit_state(b, row, floor, decline_crit):
    name, cat, tiers, tag, conditional, trig, reason = b
    if row.tier not in tiers:
        min_tier = min(tiers, key=lambda t: TIER_ORDER.get(t, 9))
        return "Locked", f"unlocks at Tier {min_tier}", tag
    if not conditional:
        return "Active", "tier-standard", tag          # automatic within tier
    try:
        fired = bool(trig(row, floor, decline_crit))
    except Exception:
        fired = False
    if fired:
        return "Active", reason, tag
    return "Available", "in package \u2014 not triggered", tag


# benefit -> which health dimension(s) it serves, and direction (Fix weak / reward Prize)
BENEFIT_DIM = {
    "Vehicle financing / capex subsidy": [("Utilization", "Fix")],
    "Volume guarantee (ramp)": [("Utilization", "Fix")],
    "Driver recruitment support": [("Utilization", "Fix")],
    "Weekly demand forecast": [("Utilization", "Fix")],
    "Dispatch-quality advocacy": [("Utilization", "Fix")],
    "Live demand heat map": [("Utilization", "Fix")],
    "Driver-level analytics (free)": [("Quality", "Fix")],
    "Best-practice peer network": [("Quality", "Fix")],
    "Remediation incentive (cashback / commission relief)": [("Quality", "Fix"), ("Engagement", "Fix")],
    "Priority airport dispatch": [("Engagement", "Fix")],
    "Priority Reserve dispatch": [("Engagement", "Fix")],
    "Priority special-event dispatch": [("Engagement", "Fix")],
    "Surge transparency & reporting": [("Engagement", "Fix")],
    "Min earnings/hour (selective)": [("Trajectory", "Fix")],
    "Quarterly executive touchpoints": [("Trajectory", "Fix")],
    "Fleet weekly volume bonus": [("Trajectory", "Prize")],
    "Cashback (performance rebate)": [("Trajectory", "Prize")],
    "Performance-tied annual contract": [("Trajectory", "Prize")],
    "Multi-city expansion support": [("Trajectory", "Prize")],
    "Branding up-front payment": [("Trajectory", "Prize")],
    "Workshop partnerships": [("Modernization", "Fix")],
    "EV / modernization co-investment": [("Modernization", "Fix"), ("Trajectory", "Prize")],
}
DIM_STATE_COL = {"Utilization": "util", "Quality": "quality", "Engagement": "engagement",
                 "Trajectory": "trajectory", "Modernization": "modernization"}
DIM_ORDER = ["Utilization", "Quality", "Engagement", "Trajectory", "Modernization"]
SEV_RANK = {"Critical": 0, "Warning": 1, "Healthy": 2}
# the three single-driver/under-used utilization levers we bundle into one offer
UTIL_BUNDLE = {"Vehicle financing / capex subsidy", "Volume guarantee (ramp)", "Driver recruitment support"}


def prescribe(row, floor, decline_crit):
    """Return (fixes, prizes): weak dimensions worst-first with their Fix levers, then strong dims' Prize levers."""
    fixes, prizes = [], []
    ranked = sorted(DIM_ORDER, key=lambda d: SEV_RANK.get(getattr(row, DIM_STATE_COL[d]), 9))
    for d in ranked:
        state = getattr(row, DIM_STATE_COL[d])
        if state in ("Critical", "Warning"):
            levers, bundled = [], False
            for b in BENEFITS:
                if (d, "Fix") in BENEFIT_DIM.get(b[0], []):
                    s, reason, tag = benefit_state(b, row, floor, decline_crit)
                    if s in ("Active", "Available"):
                        if b[0] in UTIL_BUNDLE:
                            if not bundled:
                                levers.append(("Second-shift readiness pack", s,
                                               "Financing + volume guarantee + driver recruitment", "Grow"))
                                bundled = True
                        else:
                            levers.append((b[0], s, reason, tag))
            fixes.append((d, state, levers))
        elif state == "Healthy":
            levers = []
            for b in BENEFITS:
                if (d, "Prize") in BENEFIT_DIM.get(b[0], []):
                    s, reason, tag = benefit_state(b, row, floor, decline_crit)
                    if s == "Active":
                        levers.append((b[0], s, reason, tag))
            if levers:
                prizes.append((d, levers))
    return fixes, prizes


def selected_off_models():
    """The offensive operating-model pool, driven by the Grow tab's selector (shared across tabs)."""
    c = st.session_state.get("off_pool_choice", "")
    if c.startswith("Single-driver only"):
        return ["Single-driver"]
    if c.startswith("Mixed only"):
        return ["Mixed"]
    return ["Single-driver", "Mixed"]


def grow_candidates(A, floor, decline_crit, models=("Single-driver", "Mixed")):
    cand = A[A.operating_model.isin(list(models))].copy()
    cand["g_hours"] = cand.hvw < floor
    cand["g_quality"] = cand.quality != "Critical"
    cand["g_ar"] = cand.engagement != "Critical"
    cand["g_traj"] = cand.growth >= decline_crit
    cand["gates_passed"] = cand[["g_hours", "g_quality", "g_ar", "g_traj"]].sum(axis=1)
    cand["verdict"] = np.where(cand.gates_passed == 4, "Scale now",
                       np.where((cand.g_hours) & (~cand.g_traj), V_DEFER, "Fix gate first"))
    return cand


def conversion_funnel_html(n_tierA, n_pool, n_scale, pool_label):
    steps = [(n_tierA, "Tier A fleets", 100, COLOR_INK),
             (n_pool, f"Offensive pool \u00b7 {pool_label}", 70, COLOR_ACCENT),
             (n_scale, "Scale-now \u00b7 pass all 4 gates", 44, COLOR_GOOD)]
    rows = ""
    for val, lab, w, col in steps:
        rows += (f'<div style="display:flex;justify-content:center;margin:5px 0;">'
                 f'<div style="width:{w}%;background:{col};color:#fff;border-radius:4px;padding:8px 14px;'
                 f'text-align:center;"><span style="font-size:20px;font-weight:700;">{val}</span>'
                 f'<span style="font-size:12px;opacity:0.92;"> \u00b7 {lab}</span></div></div>')
    return f'<div style="margin:6px 0;">{rows}</div>'


def ba_card(label, left, right, ok, sub, arrow=None):
    """Before -> after card with dynamic green/red accent."""
    color = COLOR_GOOD if ok else COLOR_BAD
    ar = arrow if arrow is not None else ("\u25b2" if ok else "\u25bc")
    rightpart = (f' <span style="color:{color};">\u2192 {right} {ar}</span>' if right else
                 f' <span style="color:{color};">{ar}</span>')
    return (f'<div style="border:1px solid {COLOR_PANEL_DARK};border-top:3px solid {color};border-radius:4px;'
            f'padding:11px 14px;background:#FFFFFF;min-height:96px;box-sizing:border-box;">'
            f'<div style="font-size:11px;font-weight:700;color:{COLOR_MUTED};letter-spacing:0.4px;'
            f'text-transform:uppercase;">{label}</div>'
            f'<div style="font-size:19px;font-weight:700;color:{COLOR_INK};margin-top:6px;">{left}{rightpart}</div>'
            f'<div style="font-size:11px;color:{COLOR_MUTED};margin-top:4px;">{sub}</div></div>')


def benefit_activation_counts(active_df, floor, decline_crit, conditional_only=True):
    counts = {}
    for b in BENEFITS:
        if conditional_only and not b[4]:
            continue
        counts[b[0]] = sum(1 for _, r in active_df.iterrows()
                           if benefit_state(b, r, floor, decline_crit)[0] == "Active")
    return counts


PACKAGE_COLOR = {"Flagship": "#1E3A5F", "Strategic": "#2E6CA8", "Growth": "#7FA8C9",
                 "Essential": "#B8C4CF", "\u2014": COLOR_MUTED}


def assign_packages(df, g):
    """g: dict of gate settings. Returns df with package / pkg_gap / flag_candidate."""
    out = df.copy()

    def flagship_fails(r):
        fails = []
        if g["cars_on"] and r.veh < g["cars_min"]:
            fails.append(f"cars {int(r.veh)}\u2192{g['cars_min']}")
        if g["drv_on"] and r.drv < g["drv_min"]:
            fails.append(f"drivers {int(r.drv)}\u2192{g['drv_min']}")
        if g["perf_on"] and (pd.isna(r.health_score) or r.health_score < g["perf_min"]):
            fails.append(f"health {0 if pd.isna(r.health_score) else int(r.health_score)}\u2192{g['perf_min']}")
        if g["util_on"] and (pd.isna(r.hvw) or r.hvw < g["util_min"]):
            fails.append(f"util {0 if pd.isna(r.hvw) else int(r.hvw)}h\u2192{g['util_min']}h")
        if g["gb_on"] and r.gb_annual < g["gb_floor"]:
            fails.append("GB below floor")
        return fails

    def size_ok(r):   # the size gates only (cars + drivers), for candidate detection
        ok = True
        if g["cars_on"] and r.veh < g["cars_min"]: ok = False
        if g["drv_on"] and r.drv < g["drv_min"]: ok = False
        return ok

    pkgs, gaps, cands = [], [], []
    for _, r in out.iterrows():
        if r.tier == "A":
            fails = flagship_fails(r)
            if not fails:
                pkgs.append("Flagship"); gaps.append("top package"); cands.append(False)
            else:
                pkgs.append("Strategic"); gaps.append("Flagship: " + ", ".join(fails))
                cands.append(size_ok(r))            # big enough, performance-short
        elif r.tier == "B":
            pkgs.append("Growth"); gaps.append("Strategic: reach Tier A (GB)"); cands.append(False)
        elif r.tier in ("C", "D"):
            pkgs.append("Essential"); gaps.append("Growth: reach Tier B (GB)"); cands.append(False)
        else:
            pkgs.append("\u2014"); gaps.append(""); cands.append(False)
    out["package"] = pkgs; out["pkg_gap"] = gaps; out["flag_candidate"] = cands
    return out


def period_compare(base, new):
    """base, new: scored DataFrames (same fleets by name). Returns Layer-1/3 period KPIs."""
    b = base.set_index("name"); n = new.set_index("name")
    ba = base[base.is_active]; na = new[new.is_active]
    res = {}
    res["gb_growth"] = na.gb.sum() / ba.gb.sum() - 1
    # Tier A GB retention: share of baseline Tier A GB still active AND still Tier A
    baseA = base[base.tier == "A"]
    keptA_gb = baseA[baseA.name.isin(new[(new.tier == "A") & new.is_active].name)].gb.sum()
    res["tierA_retention"] = keptA_gb / baseA.gb.sum() if baseA.gb.sum() else float("nan")
    # Multi-shift: Tier A fleets at/above floor, before vs after (uses the new period's Tier A)
    res["msf_base"] = int((baseA.hvw >= 75).sum())
    res["msf_new"] = int((new[new.tier == "A"].hvw >= 75).sum())
    # vehicle-based conversion: share of Tier A vehicles in fleets at/above the floor
    nA_ = new[new.tier == "A"]
    res["msv_base"] = baseA[baseA.hvw >= 75].veh.sum() / baseA.veh.sum() if baseA.veh.sum() else 0.0
    res["msv_new"] = nA_[nA_.hvw >= 75].veh.sum() / nA_.veh.sum() if nA_.veh.sum() else 0.0
    # Partner net retention: GB-weighted share of baseline active fleets still active
    na_names = set(na.name)
    still = ba[ba.name.isin(na_names)]
    res["net_retention"] = still.gb.sum() / ba.gb.sum() if ba.gb.sum() else float("nan")
    # HHI change
    hb = ((ba.gb / ba.gb.sum()) ** 2).sum(); hn = ((na.gb / na.gb.sum()) ** 2).sum()
    res["hhi_base"], res["hhi_new"], res["hhi_change"] = hb, hn, hn / hb - 1
    # Promotions vs demotions (active in both, tier changed)
    common = [x for x in ba.name if x in na_names]
    promo = dem = 0
    for nm in common:
        tb, tn = b.loc[nm, "tier"], n.loc[nm, "tier"]
        if TIER_ORDER.get(tn, 9) < TIER_ORDER.get(tb, 9): promo += 1
        elif TIER_ORDER.get(tn, 9) > TIER_ORDER.get(tb, 9): dem += 1
    res["promotions"], res["demotions"] = promo, dem
    # Guardrail metrics (GB-weighted)
    res["rating_base"] = (ba.rating * ba.gb).sum() / ba.gb.sum()
    res["rating_new"] = (na.rating * na.gb).sum() / na.gb.sum()
    res["ar_base"] = (ba.ar * ba.gb).sum() / ba.gb.sum()
    res["ar_new"] = (na.ar * na.gb).sum() / na.gb.sum()
    # Layer 2 operational (Tier A), before -> after
    bA, nA = base[base.tier == "A"], new[new.tier == "A"]
    res["utilA_base"] = bA.supply.sum() / bA.veh.sum() / 4
    res["utilA_new"] = nA.supply.sum() / nA.veh.sum() / 4
    res["arA_base"] = (bA.ar * bA.gb).sum() / bA.gb.sum()
    res["arA_new"] = (nA.ar * nA.gb).sum() / nA.gb.sum()
    res["posA_base"] = (bA.growth >= 0).mean() * 100
    res["posA_new"] = (nA.growth >= 0).mean() * 100
    res["h3A_base"] = int((bA.health_score >= 3).sum())
    res["h3A_new"] = int((nA.health_score >= 3).sum())
    # growth bridge: decompose total GB change (annualised) into organic / activations / churn
    both = set(ba.name) & set(na.name)
    res["gb_base_ann"] = ba.gb.sum() * 13
    res["gb_new_ann"] = na.gb.sum() * 13
    res["organic"] = sum(n.loc[x, "gb"] - b.loc[x, "gb"] for x in both) * 13
    res["activations"] = na[~na.name.isin(ba.name)].gb.sum() * 13
    res["churn_gb"] = -ba[~ba.name.isin(na.name)].gb.sum() * 13
    # growth contribution attributed to each fleet's STARTING (base) tier
    gbt = {}
    for _, r in ba.iterrows():
        ng = n.loc[r["name"], "gb"] if r["name"] in na_names else 0.0
        gbt[r.tier] = gbt.get(r.tier, 0.0) + (ng - r.gb) * 13
    res["growth_by_tier"] = gbt
    res["comp_base"] = {t: ba[ba.tier == t].gb.sum() * 13 for t in ["A", "B", "C", "D"]}
    res["comp_new"] = {t: na[na.tier == t].gb.sum() * 13 for t in ["A", "B", "C", "D"]}
    # per-bridge-column tier splits (organic & churn attributed to each fleet's starting tier)
    org_t = {t: 0.0 for t in ["A", "B", "C", "D"]}
    chn_t = {t: 0.0 for t in ["A", "B", "C", "D"]}
    for _, r in ba.iterrows():
        if r["name"] in na_names:
            org_t[r.tier] += (n.loc[r["name"], "gb"] - r.gb) * 13
        else:
            chn_t[r.tier] += -r.gb * 13
    act_t = {t: na[(~na.name.isin(ba.name)) & (na.tier == t)].gb.sum() * 13 for t in ["A", "B", "C", "D"]}
    res["organic_by_tier"] = org_t
    res["churn_by_tier"] = chn_t
    res["activations_by_tier"] = act_t
    return res


def offensive_staircase(full_uplift, sel_pct, actual_pct=None):
    """Rising 3-step bar: Y1 15% -> Y2 25% -> Y3 40%. Optional dashed marker at the actual level."""
    maxe = full_uplift * 0.40 if full_uplift else 1
    BAR = 120

    def bh(pct):
        return int(16 + (BAR - 16) * (full_uplift * pct / 100 / maxe)) if maxe else 16
    cols = ""
    for lab, pct in [("Y1", 15), ("Y2", 25), ("Y3", 40)]:
        e = full_uplift * pct / 100
        sel = abs(sel_pct - pct) <= 5
        col = COLOR_GOOD if sel else "#A7D3B0"
        wt = "700" if sel else "400"
        cols += (f'<div style="flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;">'
                 f'<div style="font-size:11px;font-weight:{wt};color:{COLOR_INK};">EUR{e/1e6:.1f}M</div>'
                 f'<div style="width:48px;height:{bh(pct)}px;background:{col};border-radius:3px 3px 0 0;"></div>'
                 f'<div style="font-size:10px;color:{COLOR_MUTED};margin-top:4px;">{lab} \u00b7 {pct}%</div></div>')
    marker = ""
    if actual_pct is not None and maxe:
        ae = full_uplift * actual_pct / 100
        mh = bh(actual_pct) + 20   # +20 lifts the line above the year-label band to meet the bar top
        marker = (f'<div style="position:absolute;left:0;right:0;bottom:{mh}px;border-top:2px dashed {COLOR_BAD};">'
                  f'<span style="position:absolute;right:0;top:-9px;background:{COLOR_BAD};color:#fff;'
                  f'font-size:10px;font-weight:700;padding:1px 7px;border-radius:3px;white-space:nowrap;">'
                  f'ACTUAL {actual_pct:.0f}% = EUR{ae/1e6:.1f}M</span></div>')
    return (f'<div style="position:relative;display:flex;align-items:flex-end;gap:12px;height:{BAR+34}px;">'
            f'{cols}{marker}</div>')


def defensive_bar(pool, held_frac, sub):
    """Flat level bar: green = held, red = leaking. The shape = a steady hold, no ramp."""
    held_frac = max(0.0, min(1.0, held_frac))
    return (f'<div style="position:relative;height:54px;background:{COLOR_BAD};border-radius:4px;'
            f'overflow:hidden;margin:6px 0;">'
            f'<div style="position:absolute;left:0;top:0;height:100%;width:{held_frac*100:.0f}%;'
            f'background:{COLOR_GOOD};display:flex;align-items:center;padding-left:12px;color:#fff;'
            f'font-weight:700;font-size:15px;">EUR{pool*held_frac/1e6:.1f}M held</div>'
            f'<div style="position:absolute;right:10px;top:50%;transform:translateY(-50%);color:#fff;'
            f'font-size:11px;opacity:0.9;">of EUR{pool/1e6:.0f}M</div></div>'
            f'<div style="font-size:11px;color:{COLOR_MUTED};">{sub}</div>')


# ============================================================
# LOAD + SIDEBAR (with the single threshold panel)
# ============================================================
df = load_data()

with st.sidebar:
    st.markdown(f"""<div style="font-size:20px;font-weight:700;color:{COLOR_INK};">
        BAVARIA FLEET OPS</div><div style="font-size:11px;color:{COLOR_MUTED};
        letter-spacing:1px;text-transform:uppercase;margin-top:4px;">
        Uber Rides \u00b7 Case Dashboard</div>""", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("**Built by Jorge Aguilar**")
    st.caption("Operations & GTM Leader \u00b7 Berlin \u00b7 EMEA")
    st.markdown("[Portfolio \u2192](https://portfolio.j-l-aguilar-salas.workers.dev/)")
    st.markdown("---")

    with st.expander("Adjust thresholds", expanded=False):
        st.caption("One panel governs health scoring across tabs 1\u20133. "
                   "Defaults reproduce the baseline answer.")
        floor = st.slider("Multi-shift floor (h/veh/wk)", 60, 90, DEF_FLOOR, 1)
        q_healthy = st.slider("Quality \u2014 Healthy rating \u2265", 4.4, 4.9, DEF_Q, 0.05)
        ar_healthy = st.slider("Engagement \u2014 Healthy AR \u2265", 0.50, 0.85, DEF_AR, 0.05)
        decline_crit = st.slider("Trajectory \u2014 Critical decline <", -0.20, 0.0, DEF_DECLINE, 0.01)
        if (floor, q_healthy, ar_healthy, decline_crit) != (DEF_FLOOR, DEF_Q, DEF_AR, DEF_DECLINE):
            st.caption("\u26a0\ufe0f Non-default \u2014 numbers differ from the baseline answer.")

    with st.expander("Priority weights", expanded=False):
        st.caption("How the within-tier call order is weighted. Each factor is scaled 0\u20131 inside its "
                   "tier, then combined. Raise a weight to focus there.")
        w_size = st.slider("Size (GB)", 0.0, 1.0, 0.40, 0.05)
        w_decline = st.slider("Decline severity", 0.0, 1.0, 0.30, 0.05)
        w_frag = st.slider("Fragility (criticals)", 0.0, 1.0, 0.10, 0.05)
        w_profit = st.slider("Profitability (EUR/hr)", 0.0, 1.0, 0.20, 0.05)

    with st.expander("Flagship package gates", expanded=False):
        st.caption("The top package is carved out of Tier A by size + performance. Toggle which gates apply.")
        ta_gb_floor_default = int(df[df.tier == "A"].gb_annual.min())
        cars_on = st.checkbox("Min cars", value=True, key="g_cars_on")
        cars_min = st.slider("\u2003cars \u2265", 5, 25, 15, 1, key="g_cars")
        drv_on = st.checkbox("Min drivers", value=True, key="g_drv_on")
        drv_min = st.slider("\u2003drivers \u2265", 5, 45, 20, 1, key="g_drv")
        perf_on = st.checkbox("Min performance", value=True, key="g_perf_on")
        perf_min = st.slider("\u2003health \u2265 (of 5)", 1, 5, 3, 1, key="g_perf")
        util_on = st.checkbox("Min utilization", value=False, key="g_util_on")
        util_min = st.slider("\u2003veh h/wk \u2265", 40, 90, 50, 5, key="g_util")
        gb_on = st.checkbox("Min GB floor", value=False, key="g_gb_on")
        gb_floor = st.slider("\u2003annual GB \u2265 (EUR)", 0, 3_000_000, ta_gb_floor_default, 50_000, key="g_gb")
    GATES = dict(cars_on=cars_on, cars_min=cars_min, drv_on=drv_on, drv_min=drv_min,
                 perf_on=perf_on, perf_min=perf_min, util_on=util_on, util_min=util_min,
                 gb_on=gb_on, gb_floor=gb_floor)

    with st.expander("Success targets (Q3)", expanded=False):
        st.caption("Defaults are the committed Layer 1 targets. Move them to pressure-test live; "
                   "the conversion target drives the euros it's worth.")
        t_growth = st.slider("GB growth YoY (%)", 0, 30, 18, 1)
        t_retain = st.slider("Tier A GB retention (%)", 80, 100, 95, 1)
        t_conv = int(st.session_state.get("capture_rate", 40))
        st.caption(f"Multi-shift conversion (Year 3) = **{t_conv}%** \u2014 one lever, set as the "
                   "capture rate on the Economics tab.")
        t_netret = st.slider("Partner net retention (%)", 80, 100, 92, 1)
        t_hhi = st.slider("HHI reduction (%)", 0, 20, 5, 1)
        t_pbuf = st.slider("Promotion buffer (promotions \u2265 demotions + N)", 0, 5, 0, 1)
    TARGETS = dict(growth=t_growth, retain=t_retain, conv=t_conv, netret=t_netret, hhi=t_hhi, pbuf=t_pbuf)

    st.markdown("---")
    st.markdown("**Scope**")
    st.caption(f"{len(df)} fleets \u00b7 one city (Bavaria) \u00b7 4-week window")
    st.caption(f"Total GB EUR{df.gb.sum()/1e6:.1f}M (4w) \u00b7 ~EUR{df.gb.sum()*13/1e6:.0f}M annualised")

# Recompute health + priority/CTA with the chosen thresholds
df = score_health(df, floor, q_healthy, ar_healthy, decline_crit)
df = priority_and_cta(df, w_size, w_decline, w_frag, w_profit)
df = assign_packages(df, GATES)
ACTIVE = df[df.is_active].copy()
A = df[df.tier == "A"].copy().sort_values("gb", ascending=False)

# ============================================================
# TOP BANNER
# ============================================================
st.markdown(f"""
    <div style="border-bottom:3px solid {COLOR_INK};padding-bottom:12px;margin-bottom:8px;">
      <div style="font-size:30px;font-weight:800;color:{COLOR_INK};">
        Bavaria Fleet Segmentation & Engagement Model</div>
      <div style="font-size:14px;color:{COLOR_MUTED};margin-top:4px;">
        13 fleets carry 49% of bookings \u2014 all run their vehicles below multi-shift hours,
        and 8 are declining. The model defends a EUR12M pool and unlocks a EUR3.2M lever.</div>
    </div>""", unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "1 \u00b7 Diagnose", "2 \u00b7 Grow", "3 \u00b7 Accountability", "4 \u00b7 Economics",
    "5 \u00b7 Manage", "6 \u00b7 Executive Report", "About"])

# ============================================================
# TAB 1 — DIAGNOSE
# ============================================================
with tab1:
    pattern_translation(
        principle="The same KPI can hide opposite cures. Decompose the symptom before pulling a lever.",
        domain_shown="Uber fleet utilization \u00b7 vehicle-hours by operating model",
        transferable_to="Driver activation \u00b7 Account health \u00b7 Supplier capacity \u00b7 Channel mix")

    section_header("The headline everyone watches", "Tier A carries the business \u2014 and under-uses every vehicle")
    a_share = A.gb.sum() / df.gb.sum() * 100
    avg_hvw = A.supply.sum() / A.veh.sum() / 4
    c1, c2, c3, c4 = st.columns(4)
    with c1: kpi_card("Tier A GB SHARE", f"{a_share:.0f}%", f"{len(A)} of {len(df)} fleets", COLOR_ACCENT)
    with c2: kpi_card("AT MULTI-SHIFT FLOOR", f"{(A.hvw>=floor).sum()} / {len(A)}", f"reach {floor}h/veh/wk", COLOR_BAD)
    with c3: kpi_card("AVG VEHICLE HOURS", f"{avg_hvw:.0f}h", f"vs {floor}h floor", COLOR_WARN)
    with c4: kpi_card("TIER A IN DECLINE", f"{(A.growth<0).sum()} / {len(A)}", "trajectory below zero", COLOR_BAD)

    section_header("One symptom, three operating models",
                   "Low vehicle-hours means different things at different driver-per-vehicle ratios")
    cL, cR = st.columns([2, 1])
    with cL:
        fig = go.Figure()
        for om, col in [("Single-driver", "#1E3A5F"), ("Mixed", "#B45309"), ("Multi-driver", "#0E7490")]:
            sub = A[A.operating_model == om]
            fig.add_trace(go.Scatter(
                x=sub.dpv, y=sub.hvw, mode="markers+text", name=om,
                text=sub.first_name, textposition="top center", textfont=dict(size=9),
                marker=dict(size=sub.gb / 6000 + 9, color=col, line=dict(width=1, color="#FFF")),
                hovertemplate="%{text}<br>%{x:.1f} drv/veh<br>%{y:.0f} h/veh/wk<extra></extra>"))
        fig.add_hline(y=floor, line_dash="dash", line_color=COLOR_BAD,
                      annotation_text=f"{floor}h multi-shift floor", annotation_position="top left")
        fig.update_layout(**PLOTLY_LAYOUT, height=440,
                          xaxis_title="Drivers per vehicle", yaxis_title="Vehicle hours / week")
        st.plotly_chart(fig, use_container_width=True)
    with cR:
        st.markdown(f"""<div style="font-size:13px;color:{COLOR_INK};line-height:1.6;">
        <b>Bottom-left</b> (Maria, 1.0 drv/veh, 36h): one driver per vehicle. Lever: <b>add a second shift</b>.<br><br>
        <b>Top-right</b> (Elias, 4.4 drv/veh, 74h): already multi-shift, near the floor, yet collapsing
        \u221226%. Adding drivers makes it worse \u2014 lever: <b>demand</b>.<br><br>
        Same low-utilization symptom. Opposite cure. A flat "raise utilization" target mis-prescribes
        half the tier.</div>""", unsafe_allow_html=True)

    section_header("The split, with the prescribed lever", "")
    grp = (A.groupby("operating_model")
           .agg(Fleets=("name", "count"), GB_4w=("gb", "sum"),
                Avg_dpv=("dpv", "mean"), Avg_hvw=("hvw", "mean")).reindex(
                ["Single-driver", "Mixed", "Multi-driver"]).reset_index())
    grp["Lever"] = ["Add second shift", "Diagnose vehicle-by-vehicle", "Fix demand, not staffing"]
    show = pd.DataFrame({
        "Operating model": grp.operating_model, "Fleets": grp.Fleets,
        "GB (4w)": grp.GB_4w.map(lambda v: f"EUR{v:,.0f}"),
        "Avg drv/veh": grp.Avg_dpv.round(1), "Avg veh h/wk": grp.Avg_hvw.round(0), "Lever": grp.Lever})
    st.dataframe(show, hide_index=True, use_container_width=True)

    _pool = grow_candidates(A, floor, decline_crit)
    _multi = A[A.operating_model == "Multi-driver"]
    st.markdown(f"""
    <div style="text-align:center;margin:14px 0 4px;">
      <div style="display:inline-block;background:{COLOR_INK};color:#fff;border-radius:6px;padding:10px 22px;">
        <span style="font-size:22px;font-weight:700;">{len(A)}</span>
        <span style="font-size:13px;opacity:0.9;"> &middot; Tier A fleets</span></div>
      <div style="width:2px;height:18px;background:{COLOR_PANEL_DARK};margin:0 auto;"></div>
      <div style="display:flex;justify-content:center;gap:60px;position:relative;">
        <div style="position:absolute;top:0;left:25%;right:25%;height:2px;background:{COLOR_PANEL_DARK};"></div>
      </div>
      <div style="display:flex;justify-content:center;gap:24px;margin-top:0;">
        <div style="flex:1;max-width:320px;background:{COLOR_GOOD};color:#fff;border-radius:6px;padding:12px 16px;">
          <div style="font-size:20px;font-weight:700;">{len(_pool)} &middot; single-driver + mixed</div>
          <div style="font-size:12px;opacity:0.95;margin-top:3px;">Convert to multi-shift \u2192 the offensive lever
          (read on in the <b>Grow tab</b>)</div></div>
        <div style="flex:1;max-width:320px;background:{COLOR_MUTED};color:#fff;border-radius:6px;padding:12px 16px;">
          <div style="font-size:20px;font-weight:700;">{len(_multi)} &middot; multi-driver</div>
          <div style="font-size:12px;opacity:0.95;margin-top:3px;">Already run extra shifts \u2014 fix demand,
          not staffing</div></div>
      </div>
    </div>""", unsafe_allow_html=True)
    st.caption(f"The {len(A)} Tier A fleets split by operating model: the {len(_pool)} single-driver + mixed fleets "
               "are the multi-shift candidates we'll try to convert; the 4 multi-driver fleets already run extra "
               "shifts. The Grow tab takes those candidates and decides which are ready to scale.")

    section_header("Why this matters", "")
    st.markdown(f"""<div style="font-size:14px;color:{COLOR_INK};line-height:1.7;">
    A utilization dashboard that stops at "Tier A vehicles run at 53h/week" pushes the team to chase one
    number. The decomposition shows that number is three different problems. Six single-driver fleets have
    genuine second-shift headroom \u2014 the offensive lever. The four already-multi-driver fleets have a demand
    problem; sending a KAM to "recruit more drivers" there fixes nothing. Diagnosing the mechanism before
    assigning the lever is the difference between a target and a plan.</div>""", unsafe_allow_html=True)

# ============================================================
# TAB 2 — GROW
# ============================================================
with tab2:
    pattern_translation(
        principle="Eligibility is necessary, not sufficient. Scale only what passes every gate.",
        domain_shown="Uber multi-shift conversion \u00b7 which Tier A fleets to push first",
        transferable_to="Market entry \u00b7 Account expansion \u00b7 Territory selection \u00b7 Capex allocation")

    om_map = {"Single-driver + Mixed (9)": ["Single-driver", "Mixed"],
              "Single-driver only (6)": ["Single-driver"], "Mixed only (3)": ["Mixed"]}
    om_choice = st.radio("Offensive pool (carried from the Diagnose split)", list(om_map), horizontal=True,
                         key="off_pool_choice",
                         help="This also scopes the offensive euros on the Economics and Executive Report tabs.")
    models = om_map[om_choice]
    cand = grow_candidates(A, floor, decline_crit, models)
    n_scale = int((cand.verdict == "Scale now").sum())

    section_header("From the Diagnose split to scale-now", "13 Tier A \u2192 the offensive pool \u2192 the fleets ready today")
    st.markdown(conversion_funnel_html(len(A), len(cand), n_scale, om_choice.rsplit(" (", 1)[0].lower()),
                unsafe_allow_html=True)
    st.caption("These come straight from the Diagnose split: 13 Tier A fleets, minus the 4 already multi-driver, "
               "leaves the single-driver + mixed offensive pool. Switch the pool above to re-scope everything below.")

    # utilization gap tied to the floor (dynamic to the selected pool) \u2014 same math as the Economics tab
    cur = cand.supply.sum() / cand.veh.sum() / 4 if cand.veh.sum() else 0.0
    gap = max(0.0, floor - cur)
    gbph_g = st.session_state.get("gbph_TierA", round(A.gb.sum() / A.supply.sum()) if A.supply.sum() else 0)
    full_up = gap * WEEKS_PER_YEAR * cand.veh.sum() * gbph_g
    u1, u2, u3 = st.columns(3)
    with u1: kpi_card("POOL UTILIZATION", f"{cur:.0f}h", f"{len(cand)} fleets \u00b7 {int(cand.veh.sum())} vehicles", COLOR_ACCENT)
    with u2: kpi_card("GAP TO FLOOR", f"{gap:.1f}h", f"to the {floor}h multi-shift floor", COLOR_WARN)
    with u3: kpi_card("FULL UPLIFT (pool)", f"EUR{full_up/1e6:.1f}M", "gap \u00d7 hours \u00d7 EUR/hr \u2014 offensive ceiling", COLOR_GOOD)
    st.caption("The offensive opportunity for the selected pool, before capture rate \u2014 same math as the Economics "
               "tab, scoped to these fleets. Pick single-driver and the gap widens: those 6 fleets are the most under-used.")

    section_header("The conversion funnel", "Single-driver and mixed fleets are the offensive pool")
    c1, c2, c3, c4 = st.columns(4)
    with c1: kpi_card("CANDIDATE FLEETS", f"{len(cand)}", "single-driver + mixed", COLOR_ACCENT)
    with c2: kpi_card("PASS ALL 4 GATES", f"{(cand.verdict=='Scale now').sum()}", "scale now", COLOR_GOOD)
    with c3: kpi_card("DEFERRED", f"{(cand.verdict==V_DEFER).sum()}",
                      "eligible on hours, declining", COLOR_WARN)
    with c4: kpi_card("FIX GATE FIRST", f"{(cand.verdict=='Fix gate first').sum()}",
                      "quality or AR critical", COLOR_BAD)

    section_header("Four gates per candidate", "Each fleet must clear all four to be a scale-now target")
    g = cand.sort_values("gb", ascending=False).copy()
    YES, NO = "\u2713", "\u2717"
    gate_tbl = pd.DataFrame({
        "Fleet": g.first_name, "GB (4w)": g.gb.round(0), "Veh h/wk": g.hvw.round(0),
        "Under-used": np.where(g.g_hours, YES, NO), "Quality OK": np.where(g.g_quality, YES, NO),
        "AR OK": np.where(g.g_ar, YES, NO), "Not declining": np.where(g.g_traj, YES, NO),
        "Growth": (g.growth * 100).round(1), "Verdict": g.verdict})

    def tick_cell(v):
        if v == YES: return f"background-color:#D1FAE5; color:{COLOR_GOOD}; font-weight:700; text-align:center;"
        if v == NO:  return f"background-color:#FEE2E2; color:{COLOR_BAD}; font-weight:700; text-align:center;"
        return ""
    gate_cols = ["Under-used", "Quality OK", "AR OK", "Not declining"]
    gate_help = {
        "Under-used": f"Vehicle hours below the {floor}h floor \u2014 room for a second shift.",
        "Quality OK": "Rating not in Critical band.", "AR OK": "Acceptance rate not in Critical band.",
        "Not declining": f"Growth at or above the {decline_crit*100:.0f}% critical-decline line."}
    styled = (gate_tbl.style
              .map(lambda v: value_gradient(v, 0, gate_tbl["GB (4w)"].max(), "blue"), subset=["GB (4w)"])
              .map(tick_cell, subset=gate_cols)
              .format({"GB (4w)": "{:,.0f}", "Veh h/wk": "{:.0f}", "Growth": "{:+.1f}%"}))
    st.dataframe(styled, hide_index=True, use_container_width=True,
                 column_config={k: st.column_config.Column(help=gate_help[k]) for k in gate_cols})

    caveat("Growth is read as <b>month-over-month</b> per the data header (\u201cvs. last month\u201d); the case PDF "
           "says \u201cvs. last 6 months.\u201d On the 6-month reading the decline gate tightens ~6\u00d7 and more fleets defer.")

    section_header("The deferred case", "Why Katharina is eligible on paper but must not be scaled yet")
    kat = cand[cand.first_name == "Katharina"]
    if len(kat):
        k = kat.iloc[0]
        st.markdown(f"""<div style="background:{COLOR_PANEL};border-left:4px solid {COLOR_WARN};
            padding:14px 18px;border-radius:3px;font-size:14px;color:{COLOR_INK};line-height:1.7;">
            <b>Katharina Chauffeur GmbH</b> \u2014 single-driver, {k.hvw:.0f}h/veh/wk (below the {floor}h floor),
            quality {k.rating:.2f}, AR {k.ar*100:.0f}%. On a hours-gap screen it looks like a prime second-shift
            candidate. But trajectory is <b>{k.growth*100:.0f}%</b> \u2014 free-fall. Adding a second shift to a
            collapsing fleet pours supply into a demand hole. The disciplined move: <b>stabilize first</b>,
            convert later. Eligibility on one gate is not a green light.</div>""", unsafe_allow_html=True)

    section_header("Why this matters", "")
    st.markdown(f"""<div style="font-size:14px;color:{COLOR_INK};line-height:1.7;">
    The offensive lever is real, but spraying it across every fleet below the floor wastes KAM time and risks
    reputation. The gates force sequencing: scale the fleets healthy enough to absorb growth, stabilize the
    ones eligible on capacity but failing on quality, engagement, or trajectory. A senior operator is judged
    on the deferrals as much as the green lights.</div>""", unsafe_allow_html=True)

# ============================================================
# TAB 3 — ACCOUNTABILITY
# ============================================================
with tab3:
    pattern_translation(
        principle="A scoring framework is not a report \u2014 it is the commercial conversation, made objective.",
        domain_shown="Uber fleet partners \u00b7 five-dimension health across six segments",
        transferable_to="Key accounts \u00b7 Drivers \u00b7 Suppliers \u00b7 Channel partners \u00b7 Regions")

    section_header("Coverage at a glance", "Time follows bookings, not fleet count")
    managed = ACTIVE[ACTIVE.tier.isin(["A", "B", "C"])]
    c1, c2, c3, c4 = st.columns(4)
    with c1: kpi_card("TOTAL FLEETS", f"{len(df)}", "across six segments", COLOR_INK)
    with c2: kpi_card("ACTIVELY MANAGED", f"{len(managed)}", "Tier A\u2013C get KAM time", COLOR_ACCENT)
    with c3: kpi_card("GB IN TIER A+B", f"{df[df.tier.isin(['A','B'])].gb.sum()/df.gb.sum()*100:.0f}%",
                      "from 21% of fleets", COLOR_GOOD)
    with c4: kpi_card("ON AUTOMATION", f"{(df.tier=='D').sum()}", "Tail Watch \u2014 oversight only", COLOR_MUTED)

    section_header("What makes a Tier A an A", "Tiers are Pareto cuts on cumulative GB \u2014 here is where the lines fall")
    cE, cT = st.columns([2, 1])
    with cE:
        act_sorted = ACTIVE.sort_values("gb", ascending=False).reset_index(drop=True)
        cum = act_sorted.gb.cumsum() / act_sorted.gb.sum() * 100
        rank = np.arange(1, len(act_sorted) + 1)
        figp = go.Figure()
        figp.add_trace(go.Scatter(x=rank, y=cum, mode="lines", line=dict(color=COLOR_ACCENT, width=2),
                                  fill="tozeroy", fillcolor="rgba(30,64,175,0.06)", name="Cumulative GB"))
        for y, lab in [(50, "A ends \u2014 50%"), (80, "B ends \u2014 80%"), (95, "C ends \u2014 95%")]:
            figp.add_hline(y=y, line_dash="dot", line_color=COLOR_MUTED,
                           annotation_text=lab, annotation_position="right")
        figp.update_layout(**PLOTLY_LAYOUT, height=360,
                           xaxis_title="Fleet rank by GB (largest first)", yaxis_title="Cumulative GB share (%)")
        st.plotly_chart(figp, use_container_width=True)
    with cT:
        rows = []
        for t in ["A", "B", "C", "D"]:
            s = ACTIVE[ACTIVE.tier == t]
            rows.append((TIER_LABEL[t], len(s), s.gb.sum() / df.gb.sum() * 100))
        st.markdown("<div style='font-size:13px;'>", unsafe_allow_html=True)
        for lab, n, sh in rows:
            st.markdown(f"""<div style="display:flex;justify-content:space-between;padding:6px 0;
                border-bottom:1px solid {COLOR_PANEL_DARK};">
                <span><b>{lab}</b></span><span style="color:{COLOR_MUTED};">{n} fleets \u00b7 {sh:.0f}% GB</span></div>""",
                        unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        st.caption("A fleet is Tier A purely because it sits inside the first 50% of cumulative bookings \u2014 "
                   "scale/value, decided before any health judgement.")

    section_header("Value \u00d7 performance \u2192 action", "Where every fleet sits \u2014 move the cutoff, click a box to drill in")
    st.markdown(f"""<div style="font-size:13px;color:{COLOR_INK};line-height:1.6;margin-bottom:6px;">
    Horizontal = <b>value</b> (GB, log scale; the dotted line is the Tier A/B vs C/D boundary).
    Vertical = <b>performance</b> (health out of 5). The euros in each box, not the fleet count, are the
    story: most value sits in big-but-weak fleets.</div>""", unsafe_allow_html=True)

    hc = st.slider("A fleet counts as healthy at \u2265 N of 5 dimensions", 1, 5, 3, 1,
                   help="Moves the horizontal split. Higher bar = fewer fleets count as healthy.")
    actx = ACTIVE.copy()
    hi_val = actx.tier.isin(["A", "B"])
    val_boundary = actx[hi_val].gb.min()
    actx["quad"] = np.where(hi_val & (actx.health_score >= hc), "RETAIN",
                    np.where(hi_val & (actx.health_score < hc), "OPTIMIZE",
                    np.where(~hi_val & (actx.health_score >= hc), "GROW", "TRIAGE")))
    qmeta = {"RETAIN": (COLOR_GOOD, "High value, healthy \u2014 protect & deepen"),
             "OPTIMIZE": (COLOR_WARN, "High value, weak \u2014 fix before it leaks"),
             "GROW": (COLOR_ACCENT, "Lower value, healthy \u2014 promotion candidates"),
             "TRIAGE": (COLOR_MUTED, "Low value, weak \u2014 light touch or exit")}

    actx["yj"] = actx.health_score + np.random.default_rng(1).uniform(-0.16, 0.16, len(actx))
    figq = go.Figure()
    for qn, (c, _) in qmeta.items():
        s = actx[actx.quad == qn]
        figq.add_trace(go.Scatter(
            x=s.gb, y=s.yj, mode="markers", name=qn,
            marker=dict(size=9, color=c, opacity=0.75, line=dict(width=0.5, color="#FFF")),
            text=s.first_name, customdata=s.health_score,
            hovertemplate="%{text}<br>EUR%{x:,.0f} GB (4w)<br>health %{customdata:.0f}/5<extra></extra>"))
    figq.add_vline(x=val_boundary, line_dash="dot", line_color=COLOR_INK,
                   annotation_text="A/B \u2502 C/D", annotation_position="top")
    figq.add_hline(y=hc - 0.5, line_dash="dot", line_color=COLOR_INK)
    figq.update_xaxes(type="log", title="GB, 4w (log) \u2192 value")
    figq.update_yaxes(title="Health (of 5) \u2192 performance", range=[-0.6, 5.6], dtick=1)
    figq.update_layout(**PLOTLY_LAYOUT, height=400)
    st.plotly_chart(figq, use_container_width=True)

    cols = st.columns(4)
    for col, qn in zip(cols, ["RETAIN", "OPTIMIZE", "GROW", "TRIAGE"]):
        c, desc = qmeta[qn]; s = actx[actx.quad == qn]
        with col:
            st.markdown(f"""<div style="border:1px solid {COLOR_PANEL_DARK};border-top:4px solid {c};
                border-radius:4px;padding:12px 16px;">
                <div style="font-size:13px;font-weight:700;color:{c};letter-spacing:1px;">{qn}</div>
                <div style="font-size:26px;font-weight:700;color:{COLOR_INK};">{len(s)}<span style="font-size:13px;
                color:{COLOR_MUTED};font-weight:400;"> fleets \u00b7 EUR{s.gb.sum()*13/1e6:.1f}M/yr</span></div>
                <div style="font-size:12px;color:{COLOR_MUTED};margin-top:2px;min-height:32px;">{desc}</div></div>""",
                        unsafe_allow_html=True)

    sel = st.selectbox("List the fleets in section", ["OPTIMIZE", "RETAIN", "GROW", "TRIAGE"], index=0,
                       help="Updates live with the thresholds and cutoff above. Priority is the rank within the fleet's tier.")
    s = actx[actx.quad == sel].sort_values(["tier", "priority_rank"])
    st.markdown(f"**{sel}** \u2014 {len(s)} fleets \u00b7 EUR{s.gb.sum()*13/1e6:.1f}M/yr annualised")
    if len(s):
        drill = pd.DataFrame({"Fleet": s.first_name, "Tier": s.tier,
                              "Priority (in tier)": s.priority_rank, "GB (4w)": s.gb.round(0),
                              "EUR/hr": s.gbph.round(1), "Health": s.health_score, "Next action": s.cta})
        st.dataframe(drill.style
                     .map(lambda v: value_gradient(v, 0, s.gb.max(), "blue"), subset=["GB (4w)"])
                     .map(lambda v: value_gradient(v, s.gbph.min(), s.gbph.max(), "green") if pd.notna(v) else "", subset=["EUR/hr"])
                     .map(lambda v: value_gradient(v, 0, 5, "green") if pd.notna(v) else "", subset=["Health"])
                     .format({"GB (4w)": "{:,.0f}", "EUR/hr": "{:.1f}", "Health": "{:.0f}/5", "Priority (in tier)": "{:.0f}"}),
                     hide_index=True, use_container_width=True)
    st.caption("Value = Tier A/B vs C/D \u00b7 Performance = health \u2265 cutoff. Same Retain / Optimize / Grow / "
               "Low-priority logic as the framework note, on the data that exists \u2014 GB, not margin (see About).")

    section_header("The scorecard", "Sortable \u00b7 filter by tier \u00b7 priority + next action per fleet \u00b7 hover a header for its rule")
    pick = st.selectbox("Show segment", ["All active", "A", "B", "C", "D", "Onboarding", "Churned"], index=0)

    if pick == "Onboarding":
        sc = df[df.tier == "Onboarding"].sort_values("supply", ascending=False).copy()
        sc["Stage"] = np.where(sc.supply > 0, "Online, not converting", "Registered \u2014 not yet online")
        sc["Action"] = np.where(sc.supply > 0, "Diagnose first-trip blocker", "Get drivers online")
        stuck = int((sc.supply > 0).sum())
        st.markdown(f"""<div style="background:#FFFBEB;border-left:4px solid {COLOR_WARN};
            padding:12px 16px;border-radius:3px;font-size:14px;color:{COLOR_INK};line-height:1.6;">
            <b>The activation problem:</b> {stuck} of {len(sc)} onboarding fleets already have drivers
            <i>online</i> but logged <b>zero bookings</b> \u2014 they are stuck at first-trip conversion, not
            waiting to ramp. The other {len(sc)-stuck} are registered but not yet online. No GB exists yet,
            so these are ranked by online hours, not bookings.</div>""", unsafe_allow_html=True)
        ob = pd.DataFrame({"Fleet": sc.first_name, "Cars": sc.veh, "Drivers": sc.drv,
                           "Online hrs (4w)": sc.supply.round(0), "Stage": sc.Stage, "Action": sc.Action})

        def stage_cell(v):
            if v == "Online, not converting":
                return f"background-color:#FEF3C7;color:{COLOR_WARN};font-weight:600;"
            return f"color:{COLOR_MUTED};"
        st.dataframe(ob.style
                     .map(lambda v: value_gradient(v, 0, ob["Online hrs (4w)"].max(), "blue") if pd.notna(v) else "",
                          subset=["Online hrs (4w)"])
                     .map(stage_cell, subset=["Stage"])
                     .format({"Online hrs (4w)": "{:.0f}"}),
                     hide_index=True, use_container_width=True, height=460)
        st.caption("A fleet high on online hours with zero trips is the urgent case \u2014 the demand or first-trip "
                   "path is blocked. Registered-not-online fleets just need their first shift activated.")

    elif pick == "Churned":
        sc = df[df.tier == "Churned"].sort_values("supply", ascending=False).copy()
        st.markdown(f"""<div style="background:{COLOR_PANEL};border-left:4px solid {COLOR_MUTED};
            padding:12px 16px;border-radius:3px;font-size:14px;color:{COLOR_INK};line-height:1.6;">
            <b>{len(sc)} churned fleets</b> \u2014 bookings collapsed to zero (\u2212100%), only residual online hours
            left. Not a growth target: a one-time win-back / root-cause review that feeds the retention playbook.</div>""",
                    unsafe_allow_html=True)
        ch = pd.DataFrame({"Fleet": sc.first_name, "Cars": sc.veh, "Drivers": sc.drv,
                           "Residual hrs (4w)": sc.supply.round(0)})
        st.dataframe(ch, hide_index=True, use_container_width=True)

    else:
        sc = ACTIVE if pick == "All active" else df[df.tier == pick]
        sc = sc.sort_values(["tier", "priority_rank"]).copy()
        tbl = pd.DataFrame({
            "Fleet": sc.first_name, "Tier": sc.tier, "Priority": sc.priority_rank,
            "GB (4w)": sc.gb.round(0), "EUR/hr": sc.gbph.round(1), "Health": sc.health_score,
            "Utilization": sc.util, "Quality": sc.quality, "Engagement": sc.engagement,
            "Trajectory": sc.trajectory, "Modernization": sc.modernization, "Next action": sc.cta})
        gbmax = tbl["GB (4w)"].max()
        ephmin, ephmax = tbl["EUR/hr"].min(), tbl["EUR/hr"].max()
        dim_cols = ["Utilization", "Quality", "Engagement", "Trajectory", "Modernization"]
        styled = (tbl.style
                  .map(lambda v: value_gradient(v, 0, gbmax, "blue"), subset=["GB (4w)"])
                  .map(lambda v: value_gradient(v, ephmin, ephmax, "green") if pd.notna(v) else "", subset=["EUR/hr"])
                  .map(lambda v: value_gradient(v, 0, 5, "green") if pd.notna(v) else "", subset=["Health"])
                  .map(state_cell, subset=dim_cols)
                  .format({"GB (4w)": "{:,.0f}", "EUR/hr": "{:.1f}", "Health": "{:.0f}/5", "Priority": "{:.0f}"}))
        colcfg = {c: st.column_config.Column(help=DIM_HELP[c]) for c in
                  dim_cols + ["Health", "Priority", "Next action", "GB (4w)", "EUR/hr"] if c in DIM_HELP}
        st.dataframe(styled, hide_index=True, use_container_width=True, height=460, column_config=colcfg)

        with st.expander("What the columns mean"):
            for k in ["GB (4w)", "Priority", "Health", "Utilization", "Quality",
                      "Engagement", "Trajectory", "Modernization", "Next action"]:
                st.markdown(f"**{k}** \u2014 {DIM_HELP[k]}")

        with st.expander("How priority time is allocated (and why)"):
            st.markdown(f"""
**The tier sets the cadence; priority sets the order within it.** Tier A all gets weekly senior-KAM
contact \u2014 priority answers who is Monday-morning vs Thursday. It is a weighted blend of four factors,
each scaled 0\u20131 inside the tier (weights are adjustable in the sidebar):

`priority = w\u00b7Size + w\u00b7Decline + w\u00b7Fragility + w\u00b7Profitability(EUR/hr)`

\u2022 **Size (GB)** \u2014 a problem at a big fleet moves the business more.
\u2022 **Decline severity** \u2014 a shrinking fleet leaks money weekly, so it jumps the queue.
\u2022 **Fragility (criticals)** \u2014 more broken dimensions = more urgent.
\u2022 **Profitability (EUR/hr)** \u2014 an idle hour at a high-earning fleet is worth more to recover; this breaks
ties toward the more profitable fleet.

Default weights are size-led (0.40 / 0.30 / 0.10 / 0.20), which puts Marie first in Tier A. Raise the
decline weight and the steep decliners rise; raise profitability and the high-EUR/hr fleets rise. The
weights are a strategy choice, not law \u2014 and like the value axis, profitability here is revenue/hour,
not margin/hour.""")

    section_header("Why this matters", "")
    st.markdown(f"""<div style="font-size:14px;color:{COLOR_INK};line-height:1.7;">
    The scorecard turns "how are our fleets doing?" into a defined action per fleet, and the priority rank
    answers the next question \u2014 inside one tier, who does the KAM call first? Because tiers are scale (GB) and
    health is operational, a big fleet can sit in Tier A and still score 0/5: that is exactly the largest fleet,
    and exactly why concentration plus weak health, not size alone, is the headline risk.</div>""",
                unsafe_allow_html=True)

# ============================================================
# TAB 4 — ECONOMICS
# ============================================================
with tab4:
    pattern_translation(
        principle="Every operational lever carries a euro figure \u2014 and survives a calculator.",
        domain_shown="Uber Tier A \u00b7 defensive decline pool vs offensive multi-shift uplift",
        transferable_to="Account P&L \u00b7 Retention vs expansion \u00b7 Capex sizing \u00b7 Unit economics")

    section_header("Two levers, both in euros", "Stabilize the leak, then unlock the headroom")
    pool_choice = st.radio("Scope the opportunity", ["Tier A", "Tier B", "Tier A + B"],
                           index=0, horizontal=True, key="pool_choice",
                           help="Every number below re-pools from the chosen set: EUR/hour, current hours, "
                                "gap and car count all change.")
    POOL = {"Tier A": df[df.tier == "A"], "Tier B": df[df.tier == "B"],
            "Tier A + B": df[df.tier.isin(["A", "B"])]}[pool_choice]
    pool_key = pool_choice.replace(" ", "").replace("+", "")
    st.caption("**A = expand** proven capacity (commit now) \u00b7 **B = build** capacity (fill first shifts, "
               "then second-shift those that qualify \u2014 higher risk) \u00b7 **A+B = the full ceiling**.")

    defensive = POOL[POOL.growth < 0].gb.sum() * 13
    gbph_pool = POOL.gb.sum() / POOL.supply.sum()

    c1, c2, c3 = st.columns(3)
    with c1: kpi_card("DEFENSIVE POOL", f"EUR{defensive/1e6:.1f}M",
                      f"{(POOL.growth<0).sum()} {pool_choice} fleets in decline (annualised)", COLOR_BAD)
    with c2: kpi_card(f"CURRENT {pool_choice.upper()} GB", f"EUR{POOL.gb.sum()*13/1e6:.0f}M", "annualised", COLOR_INK)
    with c3: kpi_card("GB / SUPPLY HOUR", f"EUR{gbph_pool:.1f}", f"{pool_choice} weighted average", COLOR_ACCENT)

    section_header("Offensive sizing \u2014 move the sliders", "Floor is set in the sidebar; capture and EUR/hr are here")
    s1, s2 = st.columns(2)
    with s1: capture = st.slider("Realistic capture rate = Year-3 conversion (%)", 10, 100, 40, 5, key="capture_rate")
    with s2: gbph_slider = st.slider("GB per supply hour (EUR)", 30, 50, int(round(gbph_pool)), 1, key=f"gbph_{pool_key}")
    st.caption(f"This **one capture rate** is the multi-shift conversion target used everywhere (sidebar + Executive "
               f"Report). Every converted hour is worth ~EUR{gbph_slider} (GB per supply hour) \u2014 that is the "
               "multiplier turning idle hours into euros.")

    if pool_choice != "Tier A":
        caveat("The 40% capture default was calibrated on Tier A, which is operationally fitter. Tier B fleets "
               "are weaker, so 40% is optimistic here \u2014 a large gap can mean a fleet that has not filled its "
               "<i>first</i> shift, not a second-shift candidate. Treat this as the ceiling and dial capture down.")

    # offensive = multi-shift, scoped to the operating-model pool chosen on the Grow tab
    _models = selected_off_models()
    OFF = POOL[POOL.operating_model.isin(_models)]
    cur_hvw = OFF.supply.sum() / OFF.veh.sum() / 4 if OFF.veh.sum() else 0.0
    gap = max(0.0, floor - cur_hvw)
    incr_hours = gap * WEEKS_PER_YEAR * OFF.veh.sum()       # CORRECT annualisation (x52 weeks)
    uplift = incr_hours * gbph_slider
    realistic = uplift * capture / 100

    st.caption(f"Offensive pool = the {len(OFF)} {' + '.join(_models).lower()} {pool_choice} fleets "
               f"({int(OFF.veh.sum())} vehicles), set by the Grow tab. Multi-driver fleets already run extra shifts, "
               "so they're excluded.")
    m1, m2, m3 = st.columns(3)
    with m1: kpi_card("UTILIZATION GAP", f"{gap:.1f}h", f"{cur_hvw:.0f}h current \u2192 {floor}h floor", COLOR_WARN)
    with m2: kpi_card("FULL UPLIFT", f"EUR{uplift/1e6:.1f}M", f"{incr_hours:,.0f} incremental hours/yr", COLOR_ACCENT)
    with m3: kpi_card("REALISTIC CAPTURE", f"EUR{realistic/1e6:.1f}M", f"at {capture}% (Year-3 run-rate)", COLOR_GOOD)

    # 3-year proportional ramp: the capture rate is the Year-3 end-state, phased over 3 years
    y1p = capture * 15 / 40; y2p = capture * 25 / 40; y3p = capture
    y1e = uplift * y1p / 100 / 1e6; y2e = uplift * y2p / 100 / 1e6; y3e = uplift * y3p / 100 / 1e6
    st.markdown(f"""<div style="background:{COLOR_PANEL};border-left:4px solid {COLOR_GOOD};border-radius:3px;
        padding:10px 14px;margin:6px 0;font-size:13px;color:{COLOR_INK};line-height:1.6;">
        <b>The offensive is a 3-year ramp</b> \u2014 you can't convert a whole base in one year. The {capture}% capture
        is the <b>Year-3 end-state</b>; it phases in:&nbsp; Year 1 ({y1p:.0f}%) EUR{y1e:.1f}M &nbsp;\u00b7&nbsp;
        Year 2 ({y2p:.0f}%) EUR{y2e:.1f}M &nbsp;\u00b7&nbsp; <b>Year 3 ({y3p:.0f}%) EUR{y3e:.1f}M</b>.
        The defensive pool, by contrast, is held <b>every quarter</b> \u2014 it has no ramp.</div>""",
                unsafe_allow_html=True)

    fig = go.Figure(go.Waterfall(
        orientation="v", measure=["absolute", "relative", "relative"],
        x=[f"Current {pool_choice} GB", "Multi-shift uplift", "Realistic (captured)"],
        y=[POOL.gb.sum()*13, 0, realistic],
        text=[f"EUR{POOL.gb.sum()*13/1e6:.1f}M", f"+EUR{uplift/1e6:.1f}M", f"+EUR{realistic/1e6:.1f}M"],
        textposition="outside", connector=dict(line=dict(color=COLOR_PANEL_DARK)),
        increasing=dict(marker_color=COLOR_GOOD), totals=dict(marker_color=COLOR_INK)))
    fig.update_layout(**PLOTLY_LAYOUT, height=360, yaxis_title="Annualised GB (EUR)")
    st.plotly_chart(fig, use_container_width=True)

    caveat("Uplift assumes incremental hours convert at the current Tier A GB-per-hour. New supply at the "
           "margin may earn less, so the capture rate (not the GB/hour) carries the conservatism. The 40% "
           "default reflects that not every fleet will convert.")

    section_header("Why this matters", "")
    st.markdown(f"""<div style="font-size:14px;color:{COLOR_INK};line-height:1.7;">
    The two levers compete for the same KAM hours, so both are priced. The defensive pool is the annualised
    GB of the declining Tier A fleets \u2014 the trajectory to stabilize; halving the average decline retains
    roughly EUR1M a year. The offensive lever is under-used vehicle capacity: at the floor and 40% capture it
    is about EUR3.2M. The sliders exist because the panel will challenge the floor and the capture rate \u2014 the
    annualisation is hours \u00d7 52 weeks, so it holds up on a calculator.</div>""", unsafe_allow_html=True)

# ============================================================
# TAB 5 — MANAGE  (Q2 packages/benefits + Q3 Layer 2 operational)
# ============================================================
with tab5:
    pattern_translation(
        principle="The operational cockpit: what each fleet earns, what lever to pull, what the team tracks weekly.",
        domain_shown="Uber Bavaria \u00b7 packages, benefit activation, and Layer 2 operational health",
        transferable_to="Partner / customer success \u00b7 portfolio management \u00b7 field operations")

    section_header("Fleet console \u2014 one fleet at a time", "Diagnose a fleet, see what it's leaving on the table, and the prescribed levers")
    fleet = st.selectbox("Fleet", df[df.is_active | (df.tier == "Onboarding")].sort_values(["tier", "priority_rank"]).name.tolist(), index=0)
    row = df[df.name == fleet].iloc[0]
    d1, d2 = st.columns([1, 1])
    with d1:
        st.markdown(f"**{row['name']}** &nbsp; {tier_pill(row.tier)}", unsafe_allow_html=True)
        st.caption(f"{row.operating_model} \u00b7 {row.veh:.0f} vehicles \u00b7 {row.drv:.0f} drivers "
                   f"\u00b7 EUR{row.gb:,.0f} GB (4w)")
        for dim, lab, val in [
            ("util", "Utilization", f"{row.hdw:.0f}h drv / {row.hvw:.0f}h veh per wk"),
            ("quality", "Service Quality", f"rating {row.rating:.2f}"),
            ("engagement", "Engagement", f"AR {row.ar*100:.0f}%"),
            ("trajectory", "Trajectory", f"growth {row.growth*100:+.1f}%"),
            ("modernization", "Modernization", f"age {row.veh_age:.0f}y" if pd.notna(row.veh_age) else "age unknown")]:
            stt = row[dim]
            st.markdown(f"""<div style="display:flex;justify-content:space-between;
                border-left:3px solid {STATE_COLOR.get(stt,COLOR_MUTED)};padding:6px 12px;margin:4px 0;
                background:{COLOR_PANEL};border-radius:2px;font-size:13px;">
                <span><b>{lab}</b> &nbsp;<span style="color:{COLOR_MUTED};">{val}</span></span>
                <span style="color:{STATE_COLOR.get(stt,COLOR_MUTED)};font-weight:700;">{stt}</span></div>""",
                        unsafe_allow_html=True)
    with d2:
        if row.is_active:
            st.markdown(f"""<div style="font-size:13px;color:{COLOR_INK};line-height:1.7;">
                <b>Within-tier priority:</b> #{row.priority_rank:.0f} in Tier {row.tier}.<br>
                <b>Health:</b> {row.health_score:.0f} of 5 healthy, {row.n_critical:.0f} critical.<br><br>
                <b>Next action:</b> {row.cta}<br><br>
                <b>GB per supply hour:</b> EUR{row.gbph:.1f} \u2014
                {'above' if row.gbph>=40 else 'around'} the Tier A benchmark.</div>""", unsafe_allow_html=True)

            # --- What she's leaving on the table: floor-gap graphic + money grid ---
            gap_car = max(0.0, floor - row.hvw)
            if row.operating_model in ("Single-driver", "Mixed") and gap_car > 0:
                pct = min(100.0, row.hvw / floor * 100) if floor else 0.0
                car_wk = gap_car * row.gbph
                car_mo, car_yr = car_wk * 4.33, car_wk * 52
                fl_wk = car_wk * row.veh
                fl_mo, fl_yr = fl_wk * 4.33, fl_wk * 52

                def _eu(v):
                    return f"EUR{v:,.0f}"
                st.markdown(f"""<div style="margin-top:10px;">
                  <div style="display:flex;justify-content:space-between;font-size:12px;color:{COLOR_MUTED};">
                    <span>Current <b style="color:{COLOR_INK};">{row.hvw:.0f}h</b>/veh/wk</span>
                    <span>Floor <b style="color:{COLOR_INK};">{floor}h</b></span></div>
                  <div style="background:#FEE2E2;border-radius:6px;height:22px;overflow:hidden;margin-top:3px;">
                    <div style="width:{pct:.0f}%;background:{COLOR_GOOD};height:100%;"></div></div>
                  <div style="text-align:center;font-size:12px;color:{COLOR_WARN};margin-top:3px;">
                    gap {gap_car:.0f}h/veh \u2014 the headroom to the floor</div></div>""", unsafe_allow_html=True)

                hdr = f'display:grid;grid-template-columns:1.4fr 1fr 1fr 1fr;'
                st.markdown(f"""<div style="margin-top:10px;border:1px solid {COLOR_PANEL_DARK};border-radius:4px;
                    overflow:hidden;font-size:13px;">
                  <div style="{hdr}background:{COLOR_INK};color:#fff;font-weight:700;">
                    <div style="padding:7px 10px;">Left on the table</div>
                    <div style="padding:7px 10px;text-align:right;">/ week</div>
                    <div style="padding:7px 10px;text-align:right;">/ month</div>
                    <div style="padding:7px 10px;text-align:right;">/ year</div></div>
                  <div style="{hdr}border-top:1px solid {COLOR_PANEL_DARK};">
                    <div style="padding:7px 10px;color:{COLOR_MUTED};">Per car</div>
                    <div style="padding:7px 10px;text-align:right;">{_eu(car_wk)}</div>
                    <div style="padding:7px 10px;text-align:right;">{_eu(car_mo)}</div>
                    <div style="padding:7px 10px;text-align:right;">{_eu(car_yr)}</div></div>
                  <div style="{hdr}border-top:1px solid {COLOR_PANEL_DARK};background:{COLOR_PANEL};font-weight:700;">
                    <div style="padding:7px 10px;">Whole fleet ({row.veh:.0f} cars)</div>
                    <div style="padding:7px 10px;text-align:right;">{_eu(fl_wk)}</div>
                    <div style="padding:7px 10px;text-align:right;">{_eu(fl_mo)}</div>
                    <div style="padding:7px 10px;text-align:right;color:{COLOR_GOOD};">{_eu(fl_yr)}</div></div>
                </div>""", unsafe_allow_html=True)
                st.caption(f"Incremental bookings if {row.first_name} runs every car up to the {floor}h floor \u2014 "
                           f"her own EUR{row.gbph:.0f}/supply-hour \u00d7 the {gap_car:.0f}h gap. Move the floor slider "
                           f"and these update; it's the same hours\u2192euros logic as the Economics tab, where it's "
                           f"summed across the whole pool. At ~{OWNER_NET*100:.0f}% owner net, the fleet's "
                           f"{_eu(fl_yr)}/yr is ~{_eu(fl_yr*OWNER_NET)}/yr of owner profit.")
            elif row.operating_model == "Multi-driver":
                st.caption("Already multi-driver \u2014 low utilization here is a demand problem, not a staffing "
                           "one. The second-shift pitch does not apply; surface dispatch / demand support instead.")
        else:
            st.info(f"{row.tier} segment \u2014 analytical / onboarding track, not scored on the health framework.")

    if row.is_active or row.tier == "Onboarding":
        section_header("Package & benefits in action",
                       f"What {row.first_name} earns now \u2014 package by tier+size+performance, levers by situation")
        if row.package != "\u2014":
            pc = PACKAGE_COLOR.get(row.package, COLOR_MUTED)
            cand = (f" <span style='background:#FEF3C7;color:{COLOR_WARN};padding:1px 6px;border-radius:3px;"
                    f"font-size:10px;font-weight:700;'>FLAGSHIP CANDIDATE</span>" if row.flag_candidate else "")
            st.markdown(f"""<div style="display:flex;align-items:center;gap:12px;margin-bottom:6px;">
                <span style="background:{pc};color:#FFF;padding:4px 14px;border-radius:4px;font-weight:700;
                font-size:14px;letter-spacing:0.5px;">{row.package.upper()} PACKAGE</span>
                <span style="font-size:12px;color:{COLOR_MUTED};">Next level \u2192 {row.pkg_gap}</span>{cand}</div>""",
                        unsafe_allow_html=True)

        layout = st.radio("Benefits view", ["A \u00b7 Prescription + full catalog", "B \u00b7 Prescription only"],
                          horizontal=True, key="ben_layout",
                          help="A keeps the by-category catalog under the prescription; B shows only the "
                               "worst-dimension-first prescription.")

        if row.is_active:
            fixes, prizes = prescribe(row, floor, decline_crit)
            st.markdown(f"<div style='font-size:12px;font-weight:700;color:{COLOR_MUTED};letter-spacing:0.5px;"
                        f"text-transform:uppercase;margin-bottom:4px;'>Fix this first \u2014 weakest dimensions</div>",
                        unsafe_allow_html=True)
            any_weak = False
            for d, state, levers in fixes:
                if state not in ("Critical", "Warning"):
                    continue
                any_weak = True
                accent = COLOR_BAD if state == "Critical" else COLOR_WARN
                chips = ""
                for nm, s, reason, tag in levers:
                    op = "1" if s == "Active" else "0.55"
                    chips += (f"<div style='opacity:{op};font-size:12px;color:{COLOR_INK};margin-top:3px;'>"
                              f"\u2192 <b>{nm}</b> <span style='color:{COLOR_MUTED};'>\u2014 {reason}</span></div>")
                if not levers:
                    chips = f"<div style='font-size:12px;color:{COLOR_MUTED};margin-top:3px;'>no mapped lever</div>"
                st.markdown(f"""<div style="border-left:4px solid {accent};background:{COLOR_PANEL};
                    border-radius:3px;padding:8px 12px;margin:5px 0;">
                    <span style="font-weight:700;color:{accent};">{d} \u00b7 {state}</span>{chips}</div>""",
                            unsafe_allow_html=True)
            if not any_weak:
                st.success("All five dimensions healthy \u2014 no fixes needed; see the rewards below.")
            if prizes:
                pz = ""
                for d, levers in prizes:
                    names = ", ".join(nm for nm, s, reason, tag in levers)
                    pz += f"<div style='font-size:12px;color:{COLOR_INK};margin-top:3px;'>\u2605 <b>{d}</b> strong \u2192 {names}</div>"
                st.markdown(f"""<div style="border-left:4px solid {COLOR_GOOD};background:#ECFDF5;border-radius:3px;
                    padding:8px 12px;margin:5px 0;"><span style="font-weight:700;color:{COLOR_GOOD};">
                    Earned rewards</span>{pz}</div>""", unsafe_allow_html=True)
            st.caption("Generated from the fleet's five dimension states (slider-driven): weakest first, each with "
                       "the levers mapped to it. Strong dimensions earn Prize rewards.")

        if layout.startswith("A"):
            st.markdown("<div style='height:6px;'></div>", unsafe_allow_html=True)
            show_std = st.checkbox("Show tier-standard benefits", value=False,
                               help="Off = only the conditional levers that respond to this fleet's situation. "
                                    "On = also the automatic tier-standard package.")
            bcols = st.columns(4)
            for col, cat in zip(bcols, BENEFIT_CATEGORIES):
                with col:
                    st.markdown(f"<div style='font-size:11px;font-weight:700;color:{COLOR_MUTED};"
                                f"letter-spacing:1px;text-transform:uppercase;'>{cat}</div>", unsafe_allow_html=True)
                    for b in [x for x in BENEFITS if x[1] == cat]:
                        conditional = b[4]
                        if not conditional and not show_std:
                            continue
                        state, reason, tag = benefit_state(b, row, floor, decline_crit)
                        if state == "Active" and conditional:
                            bg, fg, mark = "#D1FAE5", COLOR_GOOD, "\u25cf"
                        elif state == "Active":               # tier-standard, active
                            bg, fg, mark = COLOR_PANEL, COLOR_INK, "\u25aa"
                        elif state == "Available":
                            bg, fg, mark = COLOR_PANEL, COLOR_MUTED, "\u25cb"
                        else:
                            bg, fg, mark = "#F9FAFB", "#C0C4CC", "\U0001F512"
                        tagchip = (f"<span style='font-size:9px;color:{TAG_COLOR.get(tag,COLOR_MUTED)};"
                                   f"font-weight:700;'>{tag.upper()}</span>" if state == "Active" and conditional else "")
                        st.markdown(f"""<div style="background:{bg};border-radius:3px;padding:5px 8px;margin:3px 0;">
                            <div style="font-size:12px;color:{fg};font-weight:600;">{mark} {b[0]} {tagchip}</div>
                            <div style="font-size:10px;color:{COLOR_MUTED};">{reason}</div></div>""",
                                    unsafe_allow_html=True)
            st.caption("\u25cf Active lever (situation-triggered) \u00b7 \u25aa tier-standard \u00b7 \u25cb available, not triggered "
                       "\u00b7 \U0001F512 locked. Two fleets in one tier show different active levers \u2014 that is the engine.")

    # ---------- PACKAGES ----------
    section_header("Partner packages", "What each fleet earns \u2014 GB sets the tier, size + performance unlock Flagship")
    pkg_order = ["Flagship", "Strategic", "Growth", "Essential"]
    PKG_DESC = {
        "Flagship": "Top earners that are also big & healthy \u2014 the full benefit stack, exclusive.",
        "Strategic": "Top earners by bookings (Tier A), not yet big/healthy enough for Flagship.",
        "Growth": "The next layer (Tier B) \u2014 solid fleets to help grow into Tier A.",
        "Essential": "Smaller fleets (Tier C/D) \u2014 the standard, mostly automated package."}
    pc1, pc2, pc3, pc4 = st.columns(4)
    for col, pk in zip([pc1, pc2, pc3, pc4], pkg_order):
        s = df[df.package == pk]
        with col:
            st.markdown(f"""<div style="border:1px solid {COLOR_PANEL_DARK};border-top:3px solid {PACKAGE_COLOR[pk]};
                border-radius:4px;padding:14px 16px 16px;min-height:188px;box-sizing:border-box;">
                <div style="font-size:12px;font-weight:700;color:{PACKAGE_COLOR[pk]};letter-spacing:1.2px;">{pk.upper()}</div>
                <div style="font-size:30px;font-weight:700;color:{COLOR_INK};line-height:1.1;margin-top:6px;">{len(s)}</div>
                <div style="font-size:12px;color:{COLOR_MUTED};margin-bottom:10px;">fleets \u00b7 EUR{s.gb.sum()*13/1e6:.1f}M/yr</div>
                <div style="font-size:11px;color:{COLOR_MUTED};line-height:1.45;">{PKG_DESC[pk]}</div></div>""",
                        unsafe_allow_html=True)

    st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
    with st.expander("What's in each package \u2014 the benefit ladder", expanded=False):
        by_level = {lv: [] for lv in PKG_LEVELS}
        for b in BENEFITS:
            by_level[benefit_level(b)].append(b[0])
        prev_lv = {"Essential": "\u2014", "Growth": "Essential", "Strategic": "Growth", "Flagship": "Strategic"}
        lcols = st.columns(4)
        for col, lv in zip(lcols, PKG_LEVELS):
            with col:
                items = "".join(f"<div style='font-size:11px;color:{COLOR_INK};margin-top:3px;line-height:1.3;'>"
                                f"+ {n}</div>" for n in by_level[lv]) or \
                        f"<div style='font-size:11px;color:{COLOR_MUTED};margin-top:3px;'>(no new additions)</div>"
                star = " \u2605 exclusive" if lv == "Flagship" else ""
                border = f"2px solid {PACKAGE_COLOR[lv]}" if lv == "Flagship" else f"1px solid {COLOR_PANEL_DARK}"
                st.markdown(f"""<div style="border:{border};border-top:3px solid {PACKAGE_COLOR[lv]};
                    border-radius:4px;padding:11px 12px;min-height:260px;box-sizing:border-box;">
                    <div style="font-size:12px;font-weight:700;color:{PACKAGE_COLOR[lv]};letter-spacing:1px;">{lv.upper()}</div>
                    <div style="font-size:10px;color:{COLOR_MUTED};margin-bottom:6px;">Everything in {prev_lv[lv]}, plus:{star}</div>
                    {items}</div>""", unsafe_allow_html=True)
        st.caption("Cumulative ladder: each package keeps everything below it and adds the rows shown. "
                   "The Flagship additions (\u2605) are exclusive to Flagship fleets \u2014 that is what makes it richer "
                   "than Strategic, not just a label.")

        if st.checkbox("Compare all benefits across packages (full grid)", value=False):
            rows = ""
            for cat in BENEFIT_CATEGORIES:
                rows += (f"<tr><td colspan='5' style='background:{COLOR_PANEL};font-weight:700;font-size:11px;"
                         f"color:{COLOR_MUTED};text-transform:uppercase;letter-spacing:0.5px;padding:5px 8px;'>{cat}</td></tr>")
                for b in [x for x in BENEFITS if x[1] == cat]:
                    lvl = benefit_level(b)
                    cells = ""
                    for lv in PKG_LEVELS:
                        chk = "\u2713" if PKG_LEVEL_RANK[lv] >= PKG_LEVEL_RANK[lvl] else ""
                        clr = PACKAGE_COLOR[lv] if chk else "#E5E7EB"
                        cells += f"<td style='text-align:center;color:{clr};font-weight:700;'>{chk}</td>"
                    shade = "background:#FEF3C7;" if b[0] in FLAGSHIP_EXCLUSIVE else ""
                    rows += (f"<tr style='{shade}border-bottom:1px solid #F1F2F4;'>"
                             f"<td style='padding:4px 8px;font-size:12px;color:{COLOR_INK};'>{b[0]}</td>{cells}</tr>")
            head = "".join(f"<th style='text-align:center;font-size:11px;color:{PACKAGE_COLOR[lv]};"
                           f"padding:4px 6px;'>{lv}</th>" for lv in PKG_LEVELS)
            st.markdown(f"""<table style="width:100%;border-collapse:collapse;font-size:12px;">
                <thead><tr><th style="text-align:left;padding:4px 8px;color:{COLOR_MUTED};font-size:11px;">Benefit</th>
                {head}</tr></thead><tbody>{rows}</tbody></table>""", unsafe_allow_html=True)
            st.caption("\u2713 = included at that package and above (cumulative). Shaded rows are the Flagship-exclusive set.")

    show_pkg = st.selectbox("Show fleets in package", pkg_order, index=0)
    sp = df[df.package == show_pkg].sort_values("gb", ascending=False)
    st.caption(f"{show_pkg} \u2014 {PKG_DESC[show_pkg]}  ({len(sp)} fleets)")
    if len(sp):
        pt = pd.DataFrame({"Fleet": sp.first_name, "Tier": sp.tier, "Cars": sp.veh, "Drivers": sp.drv,
                           "GB (4w)": sp.gb.round(0), "Health": sp.health_score, "Next level \u2192": sp.pkg_gap})
        row_h = 36
        st.dataframe(pt.style
                     .map(lambda v: value_gradient(v, 0, pt["GB (4w)"].max(), "blue"), subset=["GB (4w)"])
                     .map(lambda v: value_gradient(v, 0, 5, "green") if pd.notna(v) else "", subset=["Health"])
                     .format({"GB (4w)": "{:,.0f}", "Health": "{:.0f}/5"}),
                     hide_index=True, use_container_width=True,
                     height=min(40 + row_h * len(pt), 460))

    section_header("Level-up candidates", "Who's next in line for the package above \u2014 and what unlocks it")
    cand_for = st.selectbox("Candidates for", ["Flagship", "Strategic", "Growth"], index=0)
    if cand_for == "Flagship":
        cc = df[df.flag_candidate].sort_values("gb", ascending=False)
        gapcol = cc.pkg_gap
        note = "Strategic fleets that clear the size gates but miss performance \u2014 the dashboard names what each must close."
    elif cand_for == "Strategic":
        cc = df[df.tier == "B"].sort_values("gb", ascending=False).head(5)
        cut = df[df.tier == "A"].gb.min()
        gapcol = cc.gb.map(lambda g: f"reach Tier A: +EUR{(cut-g):,.0f} GB (4w)")
        note = "Top Tier B fleets by GB \u2014 closest to the Tier A (Strategic) cut."
    else:
        cc = df[df.tier == "C"].sort_values("gb", ascending=False).head(5)
        cut = df[df.tier == "B"].gb.min()
        gapcol = cc.gb.map(lambda g: f"reach Tier B: +EUR{(cut-g):,.0f} GB (4w)")
        note = "Top Tier C fleets by GB \u2014 closest to the Tier B (Growth) cut."
    if len(cc):
        ct = pd.DataFrame({"Fleet": cc.first_name, "Tier": cc.tier, "Cars": cc.veh, "Drivers": cc.drv,
                           "GB (4w)": cc.gb.round(0), "Health": cc.health_score,
                           f"What unlocks {cand_for}": gapcol.values})
        st.dataframe(ct.style
                     .map(lambda v: value_gradient(v, 0, ct["GB (4w)"].max(), "blue"), subset=["GB (4w)"])
                     .map(lambda v: value_gradient(v, 0, 5, "green") if pd.notna(v) else "", subset=["Health"])
                     .format({"GB (4w)": "{:,.0f}", "Health": "{:.0f}/5"}),
                     hide_index=True, use_container_width=True)
        st.caption(note + " These promotions feed the tier-migration KPI (Layer 2) and the concentration target (Layer 1).")
    else:
        st.info(f"No candidates for {cand_for} under the current gates.")

    # ---------- BENEFIT UTILIZATION (Q3 Layer 2B #9) + LADDER ----------
    section_header("Benefit utilization", "How far each situational lever reaches \u2014 against an adjustable target")
    charted = [b for b in BENEFITS if b[4] and b[0] not in FLAGSHIP_EXCLUSIVE]
    udata = []
    for b in charted:
        name, cat, tiers = b[0], b[1], b[2]
        elig = ACTIVE[ACTIVE.tier.isin(tiers)]
        if len(elig) == 0:
            continue
        active = sum(1 for _, r in elig.iterrows() if benefit_state(b, r, floor, decline_crit)[0] == "Active")
        udata.append({"name": name, "eco": cat == "Economic", "active": active,
                      "elig": len(elig), "pct": active / len(elig) * 100})
    maxn = max((d["elig"] for d in udata), default=1)

    uc1, uc2, uc3 = st.columns([1.3, 1, 1])
    with uc1:
        tmode = st.radio("Target by", ["% of eligible", "Number of fleets"], horizontal=True, key="util_tmode")
    pct_mode = tmode.startswith("%")
    with uc2:
        tgt_std = (st.slider("Target \u00b7 standard (%)", 0, 100, 50, 5, key="util_std_p") if pct_mode
                   else st.slider("Target \u00b7 standard (fleets)", 0, maxn, min(8, maxn), 1, key="util_std_n"))
    with uc3:
        tgt_eco = (st.slider("Target \u00b7 economic (%)", 0, 100, 30, 5, key="util_eco_p") if pct_mode
                   else st.slider("Target \u00b7 economic (fleets)", 0, maxn, min(5, maxn), 1, key="util_eco_n"))

    udata.sort(key=lambda d: d["pct"])
    def _val(d):
        return d["pct"] if pct_mode else d["active"]
    def _tgt(d):
        return tgt_eco if d["eco"] else tgt_std
    def _color(d):
        if _val(d) >= _tgt(d):
            return COLOR_GOOD
        return COLOR_WARN if _val(d) >= _tgt(d) * 0.5 else COLOR_BAD
    suffix = "%" if pct_mode else ""
    fig = go.Figure(go.Bar(
        x=[_val(d) for d in udata],
        y=[("\u20ac " if d["eco"] else "") + d["name"] for d in udata],
        orientation="h", marker_color=[_color(d) for d in udata],
        text=[f"{d['active']}/{d['elig']} \u00b7 {d['pct']:.0f}%" for d in udata], textposition="outside"))
    fig.add_vline(x=tgt_std, line_dash="dash", line_color=COLOR_INK,
                  annotation_text=f"standard target {tgt_std}{suffix}", annotation_position="top")
    if tgt_eco != tgt_std:
        fig.add_vline(x=tgt_eco, line_dash="dot", line_color=COLOR_ACCENT,
                      annotation_text=f"economic target {tgt_eco}{suffix}", annotation_position="bottom")
    xttl = "% of eligible fleets reached" if pct_mode else "number of fleets reached"
    fig.update_layout(**PLOTLY_LAYOUT, height=560, xaxis_title=xttl,
                      xaxis=dict(range=[0, 115 if pct_mode else maxn + 3]), yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Each bar shows <b>fleets reached / eligible</b> and the percentage. Switch the target between a "
               "<b>percentage</b> of eligible fleets or an absolute <b>number of fleets</b>, and set it with the "
               "sliders \u2014 the dashed/dotted lines show the target. <b>\u20ac-marked levers are economic</b> "
               "(expensive for Uber), so they carry a separate, lower target. Green = meets its target \u00b7 amber = "
               "within half \u00b7 red = below. The 7 Flagship-exclusive perks are intentionally narrow and excluded "
               "here; the 16 tier-standard benefits are automatic (100%).")

    with st.expander("Benefit catalog audit \u2014 all 40, by dimension served", expanded=False):
        rows = []
        for nm, cat, tiers, tag, cond, trig, reason in BENEFITS:
            tierstr = "".join(sorted(list(tiers), key=lambda t: ("ABCD".index(t) if t in "ABCD" else 9)))
            rows.append({"Benefit": nm, "Category": cat, "Tiers": tierstr,
                         "Type": "Conditional" if cond else "Tier-standard",
                         "Fires on": reason if reason else "always (within tier)",
                         "Serves": DIM_LABEL[BENEFIT_DIMENSION.get(nm, "-")]})
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        cov = {}
        for nm, cat, tiers, tag, cond, trig, reason in BENEFITS:
            if cond:
                d = BENEFIT_DIMENSION.get(nm, "-")
                cov[d] = cov.get(d, 0) + 1
        cov_rows = [{"Dimension": DIM_LABEL[k], "Conditional levers": cov.get(k, 0)}
                    for k in ["U", "Q", "E", "T", "M", "-"]]
        st.markdown("**Coverage \u2014 responsive (conditional) levers per dimension:**")
        st.dataframe(pd.DataFrame(cov_rows), hide_index=True, use_container_width=True)
        st.caption("Coverage map: Utilization and Trajectory are richly served; Quality and Engagement now have "
                   "conditional levers too (driver analytics, dispatch, the remediation incentive) \u2014 the gaps "
                   "we closed. \u201cServes\u201d is the working dimension mapping behind the Fix/Prize prescription.")

    section_header("Why this matters", "")
    st.markdown(f"""<div style="font-size:14px;color:{COLOR_INK};line-height:1.7;">
    This is the operational cockpit: packages decide what a fleet <i>earns</i> (GB tier, with size and performance
    unlocking Flagship); the conditional levers decide what we <i>pull</i> for its situation; and Layer 2 tracks
    the leading indicators the KAM moves week to week. The headline scoreboard and its guardrails live in the
    Executive Report.</div>""", unsafe_allow_html=True)


# ============================================================
# TAB 6 — EXECUTIVE REPORT  (Q3 Layer 1 headlines + Layer 3 guardrails, with period upload)
# ============================================================
with tab6:
    pattern_translation(
        principle="The leadership scoreboard: five headline outcomes, each guarded by a counter-metric.",
        domain_shown="Uber Bavaria \u00b7 Layer 1 headlines + Layer 3 guardrails, measurable once a second period exists",
        transferable_to="Board / leadership reporting \u00b7 OKR review \u00b7 any KPI program with guardrails")

    st.markdown(f"""<div style="background:{COLOR_PANEL};border-left:4px solid {COLOR_ACCENT};
        padding:14px 18px;border-radius:3px;font-size:14px;color:{COLOR_INK};line-height:1.7;">
        <b>Success.</b> Bavaria grows year-over-year while staying healthy \u2014 Tier A stabilizes, Tier B promotes
        up, concentration eases, quality holds. The <b>EUR3.2M offensive lever</b> captured, the <b>EUR12M
        defensive pool</b> stabilized, every headline guarded by a counter-metric.
        <span style="color:{COLOR_MUTED};">Q1 diagnosed \u00b7 Q2 delivered \u00b7 Q3 measures.</span></div>""",
                unsafe_allow_html=True)

    aa = ACTIVE; tot = aa.gb.sum()
    hhi = float(((aa.gb / tot) ** 2).sum())
    A_ = df[df.tier == "A"]
    util_A = A_.supply.sum() / A_.veh.sum() / 4
    a_at_floor = int((A_.hvw >= floor).sum())
    # scope follows the Economics "Scope the opportunity" toggle
    scope = st.session_state.get("pool_choice", "Tier A")
    POOL_E = {"Tier A": df[df.tier == "A"], "Tier B": df[df.tier == "B"],
              "Tier A + B": df[df.tier.isin(["A", "B"])]}.get(scope, df[df.tier == "A"])
    util_pool = POOL_E.supply.sum() / POOL_E.veh.sum() / 4 if POOL_E.veh.sum() else 0.0
    # use the SAME GB/hr the Economics slider is set to (else fall back to exact), so the two tabs agree
    gbph_key = "gbph_" + scope.replace(" ", "").replace("+", "")
    gbph_used = st.session_state.get(gbph_key, round(POOL_E.gb.sum() / POOL_E.supply.sum()) if POOL_E.supply.sum() else 0)
    gbph_A = st.session_state.get("gbph_TierA", round(A_.gb.sum() / A_.supply.sum()) if A_.supply.sum() else 0)

    # ---------- LAYER 1 ----------
    ref_view = st.radio("Show reference table", ["Hide", "Layer 1 \u00b7 Headlines", "Layer 3 \u00b7 Guardrails"],
                        horizontal=True, index=0,
                        help="The KPI definitions are reference. Show one on request to keep the report clean.")
    L1 = pd.DataFrame([
        ["Bavaria GB growth (YoY)", f"+{TARGETS['growth']}% constant currency", "needs Year-1 data",
         "matches Uber Q2'25 Mobility (16% rep / 18% cc)"],
        ["Tier A GB retention", f"\u2265 {TARGETS['retain']}% / year", "needs Year-1 data",
         "the EUR12M defensive thesis, as one number"],
        ["Multi-shift conversion", f"\u2192 {TARGETS['conv']}% of Tier A vehicles (Y3)", f"{a_at_floor}/13 at floor today",
         "the EUR3.2M offensive thesis"],
        ["Partner net retention", f"\u2265 {TARGETS['netret']}% (GB-weighted)", "needs Year-1 data",
         "is the loyalty mechanism working?"],
        ["Concentration (HHI)", f"\u2212{TARGETS['hhi']}% over 12 months", f"{hhi:.3f} today",
         "base becoming more resilient"],
    ], columns=["Headline KPI", "Target", "Baseline now", "What it measures"])
    if ref_view == "Layer 1 \u00b7 Headlines":
        st.dataframe(L1, hide_index=True, use_container_width=True)

    # ---------- TARGETS -> ECONOMICS BRIDGE (with multi-shift year ramp) ----------
    section_header("What the targets are worth", "Two levers, two clocks \u2014 one you build, one you hold")
    OFF_E = POOL_E[POOL_E.operating_model.isin(selected_off_models())]
    util_off = OFF_E.supply.sum() / OFF_E.veh.sum() / 4 if OFF_E.veh.sum() else 0.0
    full_uplift = max(0.0, floor - util_off) * WEEKS_PER_YEAR * OFF_E.veh.sum() * gbph_used
    defensive_pool = POOL_E[POOL_E.growth < 0].gb.sum() * 13
    conv = TARGETS["conv"]
    st.caption(f"Scoped to **{scope}** \u2014 set on the Economics tab's \u201cScope the opportunity\u201d toggle. "
               "Stabilize the leak (defensive), then unlock the headroom (offensive).")
    cL, cR = st.columns(2)
    with cL:
        st.markdown(f"""<div style="font-size:13px;font-weight:700;color:{COLOR_GOOD};">OFFENSIVE \u00b7 multi-shift</div>
            <div style="font-size:12px;color:{COLOR_MUTED};margin-bottom:6px;">money we <b>build</b> \u2014 a 3-year ramp ({scope})</div>""",
                    unsafe_allow_html=True)
        st.markdown(offensive_staircase(full_uplift, conv), unsafe_allow_html=True)
    with cR:
        st.markdown(f"""<div style="font-size:13px;font-weight:700;color:{COLOR_BAD};">DEFENSIVE \u00b7 {scope} held</div>
            <div style="font-size:12px;color:{COLOR_MUTED};margin-bottom:6px;">money we <b>protect</b> \u2014 every quarter, not a ramp</div>""",
                    unsafe_allow_html=True)
        st.markdown(defensive_bar(defensive_pool, TARGETS["retain"] / 100,
                    f"hold \u2265 {TARGETS['retain']}% of the EUR{defensive_pool/1e6:.0f}M decline pool \u2014 ongoing from day one"),
                    unsafe_allow_html=True)
    st.markdown(f"""<div style="background:{COLOR_PANEL};border-left:4px solid {COLOR_ACCENT};border-radius:3px;
        padding:10px 14px;margin-top:10px;font-size:13px;color:{COLOR_INK};line-height:1.6;">
        <b>Two clocks.</b> Left \u2014 the staircase \u2014 is money we <b>build</b> over three years (15% \u2192 25% \u2192 40%
        of {scope} vehicles); the EUR{full_uplift*0.40/1e6:.1f}M end-state is the Year-3 run-rate. Right \u2014 the level
        bar \u2014 is money we <b>protect every quarter</b> from day one; there is no 3-year version of it. Top-line
        growth target <b>+{TARGETS['growth']}%</b> is where both roll up. The offensive lever is the
        <b>same lever</b> as the Economics tab's capture rate.</div>""", unsafe_allow_html=True)

    # ---------- LAYER 3 ----------
    L3 = pd.DataFrame([
        [f"GB growth +{TARGETS['growth']}%", "Rating \u2265 4.7", "growth bought via quality degradation"],
        [f"Multi-shift {TARGETS['conv']}%", "Driver earnings/hr maintained", "forced multi-shift hurts drivers"],
        [f"Tier A retention \u2265 {TARGETS['retain']}%", "\u2265 3/5 healthy fleets in Tier A", "hanging on to fleets that should churn"],
        [f"Net retention \u2265 {TARGETS['netret']}%", "Promotions \u2265 demotions", "retention via demotion"],
        [f"HHI \u2212{TARGETS['hhi']}%", "Tier B \u2192 A promotions at target", "diversification via Tier A loss"],
    ], columns=["Headline", "Counter-metric", "Failure mode caught"])
    if ref_view == "Layer 3 \u00b7 Guardrails":
        st.dataframe(L3.style.map(lambda v: f"color:{COLOR_BAD};font-style:italic;", subset=["Failure mode caught"]),
                     hide_index=True, use_container_width=True)

    # ---------- PERIOD-OVER-PERIOD: upload next-period data ----------
    section_header("Measure it \u00b7 upload next-period data", "The retention / growth / HHI KPIs become live once a 2nd period exists (e.g. one year on)")
    st.markdown(f"""<div style="font-size:13px;color:{COLOR_INK};line-height:1.6;margin-bottom:8px;">
    Three Layer 1 KPIs need a before-and-after a single snapshot can't give. Upload a next-period file (e.g. end of Year 1)
    (same format as the case data) and they compute live. A simulated Q2 file ships with the dashboard
    (<code>bavaria_fleet_data_Q2.csv</code>) so you can see the whole system update.</div>""", unsafe_allow_html=True)
    up = st.file_uploader("Next-period data (CSV, same schema \u2014 e.g. end of Year 1)", type=["csv"])
    if up is not None:
        try:
            newraw = pd.read_csv(up)
            newraw["is_active"] = newraw["segment_raw"] == "active"
            newraw["gb_annual"] = newraw["gb"] * 13
            newraw["first_name"] = newraw["name"].str.split().str[0]
            newdf = score_health(newraw, floor, q_healthy, ar_healthy, decline_crit)
            cmp = period_compare(df, newdf)

            UP = "\u25b2"; DN = "\u25bc"

            def tgt_card(col, label, val, target, good_up, disp, target_txt):
                # color + arrow are RELATIVE TO TARGET, not to last quarter
                meets = (val >= target) if good_up else (val <= target)
                arrow = UP if val >= target else DN
                color = COLOR_GOOD if meets else COLOR_BAD
                with col:
                    kpi_card(label, f"{disp} {arrow}", f"{target_txt} \u00b7 {'meets' if meets else 'misses'}", color)

            section_header("Period-over-period results", "Measured value vs your target (adjust targets in the sidebar)")
            offA = A_[A_.operating_model.isin(selected_off_models())]
            util_offA = offA.supply.sum() / offA.veh.sum() / 4 if offA.veh.sum() else 0.0
            full_uplift = max(0.0, floor - util_offA) * WEEKS_PER_YEAR * offA.veh.sum() * gbph_A
            defensive_pool = A_[A_.growth < 0].gb.sum() * 13
            held_eur = defensive_pool * cmp["tierA_retention"]
            captured_eur = full_uplift * cmp["msv_new"]
            MS_Y1 = 15  # Year-1 milestone (Q3 ramp: 15/25/40)

            m1, m2, m3 = st.columns(3)
            tgt_card(m1, "GB GROWTH (YoY)", cmp["gb_growth"], TARGETS["growth"] / 100, True,
                     f"{cmp['gb_growth']*100:+.0f}%", f"target +{TARGETS['growth']}%")
            tgt_card(m2, "TIER A RETENTION", cmp["tierA_retention"], TARGETS["retain"] / 100, True,
                     f"{cmp['tierA_retention']*100:.0f}% = EUR{held_eur/1e6:.1f}M", f"of EUR{defensive_pool/1e6:.0f}M held")
            tgt_card(m3, "PARTNER NET RETENTION", cmp["net_retention"], TARGETS["netret"] / 100, True,
                     f"{cmp['net_retention']*100:.0f}%", f"target \u2265 {TARGETS['netret']}%")
            m4, m5, m6 = st.columns(3)
            # multi-shift: VEHICLE-based, compared to the Year-1 milestone (15%)
            tgt_card(m4, "MULTI-SHIFT (vehicles)", cmp["msv_new"], MS_Y1 / 100, True,
                     f"{cmp['msv_new']*100:.0f}% = EUR{captured_eur/1e6:.1f}M", f"Year-1 target {MS_Y1}%")
            tgt_card(m5, "CONCENTRATION (HHI)", cmp["hhi_change"], -TARGETS["hhi"] / 100, False,
                     f"{cmp['hhi_change']*100:+.0f}%", f"target \u2212{TARGETS['hhi']}%")
            pd_ok = cmp["promotions"] >= cmp["demotions"] + TARGETS["pbuf"]
            pd_arrow = UP if pd_ok else DN
            buf_txt = f"\u2265 demotions +{TARGETS['pbuf']}" if TARGETS["pbuf"] else "\u2265 demotions"
            with m6: kpi_card("PROMOTIONS vs DEMOTIONS", f"{cmp['promotions']} : {cmp['demotions']} {pd_arrow}",
                              f"guardrail: promotions {buf_txt} \u00b7 {'holds' if pd_ok else 'breached'}",
                              COLOR_GOOD if pd_ok else COLOR_BAD)

            # ----- growth bridge: stacked BY TIER in every column -----
            section_header(f"Where the +{cmp['gb_growth']*100:.0f}% growth comes from",
                           "Each column split by tier \u2014 the offensive lever is one slice, not the whole")
            cols = ["Base GB", "Organic growth", "Activations", "Churn", "New GB"]
            cb, cn = cmp["comp_base"], cmp["comp_new"]
            org_t, act_t, chn_t = cmp["organic_by_tier"], cmp["activations_by_tier"], cmp["churn_by_tier"]
            per_tier = {t: [cb[t], org_t[t], act_t[t], chn_t[t], cn[t]] for t in ["A", "B", "C", "D"]}
            col_tot = [cmp["gb_base_ann"], cmp["organic"], cmp["activations"], cmp["churn_gb"], cmp["gb_new_ann"]]
            figb = go.Figure()
            for t in ["A", "B", "C", "D"]:
                figb.add_trace(go.Bar(name=f"Tier {t}", x=cols, y=per_tier[t], marker_color=TIER_COLORS[t]))
            # totals as annotations on top of each column
            for x, tot in zip(cols, col_tot):
                figb.add_annotation(x=x, y=tot if tot >= 0 else 0, yshift=12, showarrow=False,
                                    text=f"EUR{tot/1e6:.1f}M", font=dict(size=12, color=COLOR_INK))
            figb.update_layout(**PLOTLY_LAYOUT, height=400, barmode="relative",
                               yaxis_title="Annualised GB (EUR)")
            st.plotly_chart(figb, use_container_width=True)
            st.caption("Every column split by tier. The story is in <b>Organic growth</b>: Tier B is the biggest "
                       "segment there \u2014 mid-tier fleets growing faster than the giants \u2014 which is why concentration "
                       "(HHI) eases. Base and New look like a near-constant split because tiers are <i>defined</i> by "
                       "GB cut-offs, so the composition is fixed by construction; the growth column is what varies.")

            with st.expander("Show growth contribution by starting tier (side-by-side)", expanded=False):
                gbt = cmp["growth_by_tier"]; tot_g = sum(gbt.values()) or 1
                tiers_o = [t for t in ["A", "B", "C", "D"] if t in gbt]
                figt = go.Figure(go.Bar(
                    x=[f"Tier {t}" for t in tiers_o], y=[gbt[t] for t in tiers_o],
                    marker_color=[TIER_COLORS[t] for t in tiers_o],
                    text=[f"EUR{gbt[t]/1e6:+.1f}M<br>{gbt[t]/tot_g*100:.0f}%" for t in tiers_o],
                    textposition="outside"))
                figt.update_layout(**PLOTLY_LAYOUT, height=320, yaxis_title="Growth contribution (EUR)",
                                   title="Growth contribution by starting tier")
                st.plotly_chart(figt, use_container_width=True)
                st.caption("Each fleet's net GB change attributed to the tier it <i>started</i> in.")

            captured_eur2 = full_uplift * cmp["msv_new"]
            st.markdown(f"""<div style="background:{COLOR_PANEL};border-left:4px solid {COLOR_ACCENT};border-radius:3px;
                padding:10px 14px;font-size:13px;color:{COLOR_INK};line-height:1.6;">
                <b>Why these numbers don't add up to each other \u2014 they measure different things.</b>
                The <b>+{cmp['gb_growth']*100:.0f}% (EUR{(cmp['gb_new_ann']-cmp['gb_base_ann'])/1e6:.1f}M)</b> is the
                whole base's top line. The <b>multi-shift offensive (EUR{captured_eur2/1e6:.1f}M)</b> is just one
                <i>slice</i> of the organic growth \u2014 the rest is base demand, price, and the promoted fleets growing.
                The <b>defensive EUR{(defensive_pool*cmp['tierA_retention'])/1e6:.1f}M held</b> is <i>not</i> growth at
                all \u2014 it is loss <i>avoided</i>, sitting inside the base, not on top of it.</div>""",
                        unsafe_allow_html=True)

            # ----- plan -> actual, in the same euros & shapes -----
            section_header("Plan \u2192 actual", "The same two levers, now measured \u2014 build vs hold")
            pcL, pcR = st.columns(2)
            with pcL:
                st.markdown(f"""<div style="font-size:13px;font-weight:700;color:{COLOR_GOOD};">OFFENSIVE \u2014 actual</div>
                    <div style="font-size:12px;color:{COLOR_MUTED};margin-bottom:6px;">
                    {cmp['msv_new']*100:.0f}% of Tier A vehicles converted \u00b7 plan: {MS_Y1}% in Year 1</div>""",
                            unsafe_allow_html=True)
                st.markdown(offensive_staircase(full_uplift, cmp["msv_new"] * 100,
                            actual_pct=cmp["msv_new"] * 100), unsafe_allow_html=True)
                st.caption(f"Captured EUR{captured_eur/1e6:.1f}M of the EUR{full_uplift/1e6:.1f}M full uplift this period.")
            with pcR:
                st.markdown(f"""<div style="font-size:13px;font-weight:700;color:{COLOR_BAD};">DEFENSIVE \u2014 actual</div>
                    <div style="font-size:12px;color:{COLOR_MUTED};margin-bottom:6px;">
                    held {cmp['tierA_retention']*100:.0f}% of the decline pool \u00b7 target \u2265 {TARGETS['retain']}%</div>""",
                            unsafe_allow_html=True)
                st.markdown(defensive_bar(defensive_pool, cmp["tierA_retention"],
                            f"vs plan: EUR{defensive_pool*TARGETS['retain']/100/1e6:.1f}M at the {TARGETS['retain']}% target"),
                            unsafe_allow_html=True)
            st.caption("Same shapes as the plan above: the staircase shows what we built, the level bar what we held \u2014 "
                       "now filled with the measured period, not the target.")

            hhi_ok = cmp["hhi_change"] < 0
            section_header("Guardrails held?", "Layer 3 counter-metrics, measured \u2014 green = held, red = breached")
            g1, g2, g3, g4 = st.columns(4)
            with g1:
                ok = cmp["rating_new"] >= 4.7
                st.markdown(ba_card("Rating (GB-wtd)", f"{cmp['rating_base']:.2f}", f"{cmp['rating_new']:.2f}", ok,
                            "held \u2265 4.7" if ok else "below 4.7",
                            arrow=(UP if cmp["rating_new"] >= cmp["rating_base"] else DN)), unsafe_allow_html=True)
            with g2:
                ok = cmp["ar_new"] >= cmp["ar_base"]
                st.markdown(ba_card("Acceptance (GB-wtd)", f"{cmp['ar_base']*100:.0f}%", f"{cmp['ar_new']*100:.0f}%",
                            ok, "improving" if ok else "slipping"), unsafe_allow_html=True)
            with g3:
                st.markdown(ba_card("Promotions : demotions", f"{cmp['promotions']} : {cmp['demotions']}", "", pd_ok,
                            "promotions hold the line" if pd_ok else "retention via demotion",
                            arrow=(UP if pd_ok else DN)), unsafe_allow_html=True)
            with g4:
                ok = cmp["promotions"] > 0 and hhi_ok
                st.markdown(ba_card("HHI via growth", f"{cmp['hhi_base']:.3f}", f"{cmp['hhi_new']:.3f}", ok,
                            "fell via promotions, not Tier A loss" if ok else "check the source",
                            arrow=(DN if cmp["hhi_new"] < cmp["hhi_base"] else UP)), unsafe_allow_html=True)

            section_header("Layer 2 \u00b7 operational, before \u2192 after", "The leading indicators the KAM moves \u2014 now measured")
            o1, o2, o3, o4 = st.columns(4)
            with o1:
                ok = cmp["utilA_new"] >= cmp["utilA_base"]
                st.markdown(ba_card("Tier A utilization", f"{cmp['utilA_base']:.0f}h", f"{cmp['utilA_new']:.0f}h",
                            ok, "target 65h"), unsafe_allow_html=True)
            with o2:
                ok = cmp["arA_new"] >= cmp["arA_base"]
                st.markdown(ba_card("Tier A acceptance", f"{cmp['arA_base']*100:.0f}%", f"{cmp['arA_new']*100:.0f}%",
                            ok, "target 65%"), unsafe_allow_html=True)
            with o3:
                ok = cmp["posA_new"] >= cmp["posA_base"]
                st.markdown(ba_card("Positive-growth share", f"{cmp['posA_base']:.0f}%", f"{cmp['posA_new']:.0f}%",
                            ok, "target 70%"), unsafe_allow_html=True)
            with o4:
                ok = cmp["h3A_new"] >= cmp["h3A_base"]
                st.markdown(ba_card("Tier A health \u22653/5", f"{cmp['h3A_base']}/13", f"{cmp['h3A_new']}/13",
                            ok, "rising"), unsafe_allow_html=True)
            st.success("Period loaded \u2014 all three layers now measured: headline (Layer 1), guardrails (Layer 3), "
                       "and operational (Layer 2) above.")
        except Exception as e:
            st.error(f"Couldn't read that file as a period dataset. Use the same schema as the case data. ({e})")
    else:
        st.info("No period uploaded \u2014 showing targets only. Upload the simulated Q2 file to see the KPIs compute.")


# ============================================================

# ============================================================
# ABOUT
# ============================================================
with tab7:
    section_header("About this dashboard", "Provenance, method, and the data-integrity calls")
    st.markdown(f"""<div style="font-size:14px;color:{COLOR_INK};line-height:1.8;">
    Built for the Uber Fleetpartner Growth case (Question 1), on the real exercise data \u2014 178 fleets,
    fictional names, one 4-week window \u2014 so the figures shown <i>are</i> the answer.<br><br>
    <b>Segmentation.</b> Tiers are Pareto cuts on cumulative GB share of active fleets (A \u2264 50%, B \u2264 80%,
    C \u2264 95%, D the tail). Onboarding (+100% growth, zero GB) and Churned (\u2212100%) are held out separately.<br><br>
    <b>Operating model.</b> Single-driver &lt;1.5 drivers/vehicle, Mixed 1.5\u20132.0, Multi-driver \u22652.0.<br><br>
    <b>Five health dimensions.</b> Thresholds below are the defaults; the sidebar panel adjusts the
    multi-shift floor, quality cut, AR cut, and critical-decline line live across tabs 1\u20133.</div>""",
                unsafe_allow_html=True)
    thresh = pd.DataFrame({
        "Dimension": ["Utilization", "Service Quality", "Engagement (AR)", "Trajectory", "Modernization"],
        "Healthy": ["drv 20\u201350h AND veh \u2265 floor (75h)", "\u2265 4.7", "\u2265 70%", "\u2265 0%", "\u2264 3 yrs"],
        "Warning": ["one metric off", "4.5\u20134.7", "50\u201370%", "\u221210% to 0%", "4\u20137 yrs"],
        "Critical": ["veh <50h or drv >55h/<10h", "< 4.5", "< 50%", "< \u221210%", "> 7 yrs"]})
    st.dataframe(thresh, hide_index=True, use_container_width=True)
    st.markdown(f"""<div style="font-size:14px;color:{COLOR_INK};line-height:1.8;">
    <br><b>Priority rank</b> within a tier = fleet GB, weighted up by decline severity and the number of
    critical dimensions. It answers "inside this tier, who does the KAM call first?"<br><br>
    <b>Data-integrity calls (surfaced, not buried).</b><br>
    \u2022 The column labelled "Average Vehicle Age (years)" holds calendar <b>build years</b> (2005\u20132022);
    age = 2023 \u2212 build year. Five fleets have null build years \u2192 Modernization "Unknown".<br>
    \u2022 The data header reads "GB Growth (vs. last month)" while the case PDF says "vs. last 6 months";
    trajectory thresholds assume month-over-month.<br>
    \u2022 31 fleets show zero GB \u2014 split into 26 Onboarding (+100%) and 5 Churned (\u2212100%).<br><br>
    <b>Stack.</b> Streamlit \u00b7 pandas \u00b7 plotly. Data prepared by <code>prepare_data.py</code>; the app loads
    the CSV and recomputes health live from the chosen thresholds.<br><br>
    Built by Jorge Aguilar \u00b7
    <a href="https://portfolio.j-l-aguilar-salas.workers.dev/">portfolio.j-l-aguilar-salas.workers.dev</a>
    </div>""", unsafe_allow_html=True)
