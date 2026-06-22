"""
Uber Bavaria - Partner Package Ladder (standalone visual tool)
Three layout options for the same cumulative package ladder, so the best one
can be picked for the deck. Deploy:  streamlit run package_ladder_tool.py
Requirements: streamlit  (no data file needed - this is the package structure)
"""
import streamlit as st

st.set_page_config(page_title="Partner Package Ladder", layout="wide")

# ---- palette ----
INK = "#10243E"
MUTED = "#6B7689"
PANEL = "#F4F6F9"
PANEL_DARK = "#D9DEE7"
GOOD = "#2E8B57"

# unicode constants (kept out of f-string braces for pre-3.12 compatibility)
CHECK = "\u2713"
STAR = "\u2605"
DASH = "\u2014"
DOT = "\u00b7"
ARROW = "\u2192"

LEVELS = ["Essential", "Growth", "Strategic", "Flagship"]
LEVEL_RANK = {lv: i for i, lv in enumerate(LEVELS)}
LEVEL_COLOR = {"Essential": "#8A94A6", "Growth": "#2E8B57", "Strategic": "#2E5A88", "Flagship": "#B8860B"}
LEVEL_WHO = {
    "Essential": "Smaller fleets (Tier C/D)",
    "Growth": "Tier B fleets growing toward A",
    "Strategic": "Top earners (Tier A), not yet big+healthy",
    "Flagship": "Top earners that are also big & healthy",
}

# (name, category, level)  -- benefit first unlocks at `level`, then carries upward
BENEFITS = [
    # Economic
    ("Tiered commission structure", "Economic", "Essential"),
    ("Tiered driver bonuses", "Economic", "Essential"),
    ("Vehicle financing / capex subsidy", "Economic", "Growth"),
    ("Fleet weekly volume bonus", "Economic", "Growth"),
    ("Volume guarantee (ramp)", "Economic", "Growth"),
    ("Faster / same-day payout", "Economic", "Growth"),
    ("Cashback (standard rebate)", "Economic", "Growth"),
    ("Min earnings/hour (selective, at-risk)", "Economic", "Growth"),
    ("Remediation incentive (relief while fixing)", "Economic", "Growth"),
    ("Locked annual commission", "Economic", "Strategic"),
    ("Cashback review (enhanced, negotiated)", "Economic", "Flagship"),
    ("Commission review (negotiated reduction)", "Economic", "Flagship"),
    ("Earnings/hour floor (committed hours, negotiated)", "Economic", "Flagship"),
    # Operational
    ("LABO documentation support", "Operational", "Essential"),
    ("Weekly demand forecast", "Operational", "Growth"),
    ("Driver recruitment support", "Operational", "Growth"),
    ("Dispatch-quality advocacy", "Operational", "Growth"),
    ("Workshop partnerships", "Operational", "Growth"),
    ("Priority Reserve dispatch", "Operational", "Growth"),
    ("Priority special-event dispatch", "Operational", "Growth"),
    ("Live demand heat map", "Operational", "Growth"),
    ("Surge transparency & reporting", "Operational", "Growth"),
    ("Driver-level analytics (free)", "Operational", "Growth"),
    ("Parking partnerships", "Operational", "Growth"),
    ("Car branding program", "Operational", "Growth"),
    ("Branding up-front payment", "Operational", "Growth"),
    ("Priority airport dispatch", "Operational", "Strategic"),
    # Relational
    ("Recognition program", "Relational", "Essential"),
    ("Quarterly executive touchpoints", "Relational", "Growth"),
    ("Ticket priority SLA", "Relational", "Growth"),
    ("Best-practice peer network", "Relational", "Growth"),
    ("Named senior KAM", "Relational", "Strategic"),
    ("German-language hotline", "Relational", "Strategic"),
    ("Local market advisory council", "Relational", "Flagship"),
    # Strategic
    ("Regulatory voice", "Strategic", "Essential"),
    ("EV / modernization co-investment", "Strategic", "Growth"),
    ("Multi-year framework agreement", "Strategic", "Growth"),
    ("Multi-city expansion support", "Strategic", "Flagship"),
    ("Early product access", "Strategic", "Flagship"),
    ("Performance-tied annual contract", "Strategic", "Flagship"),
]
CATEGORIES = ["Economic", "Operational", "Relational", "Strategic"]


def cum_count(level):
    """benefits available AT this level (cumulative)."""
    r = LEVEL_RANK[level]
    return sum(1 for _, _, lv in BENEFITS if LEVEL_RANK[lv] <= r)


def new_at(level):
    return [(n, c) for n, c, lv in BENEFITS if lv == level]


# ---------------------------------------------------------------- matrix
def matrix_html():
    head = (f"<th style='text-align:left;padding:9px 12px;font-size:12px;color:{MUTED};'>Benefit</th>")
    for lv in LEVELS:
        head += (f"<th style='padding:9px 10px;font-size:12px;color:#fff;background:{LEVEL_COLOR[lv]};"
                 f"text-align:center;'>{lv}<br><span style='font-weight:400;opacity:.85;font-size:10px;'>"
                 f"{cum_count(lv)} benefits</span></th>")
    body = ""
    for cat in CATEGORIES:
        body += (f"<tr><td colspan='5' style='background:{PANEL};font-weight:700;font-size:11px;color:{INK};"
                 f"letter-spacing:.6px;text-transform:uppercase;padding:6px 12px;'>{cat}</td></tr>")
        for n, c, lv in [b for b in BENEFITS if b[1] == cat]:
            excl = lv == "Flagship"
            rowbg = "#FCF6E8" if excl else "#fff"
            tag = (f" <span style='color:{LEVEL_COLOR['Flagship']};font-weight:700;font-size:10px;'>"
                   f"{STAR} FLAGSHIP-ONLY</span>" if excl else "")
            cells = f"<td style='padding:7px 12px;font-size:13px;color:{INK};background:{rowbg};'>{n}{tag}</td>"
            for col in LEVELS:
                on = LEVEL_RANK[col] >= LEVEL_RANK[lv]
                mark = (f"<span style='color:{LEVEL_COLOR[col]};font-weight:700;font-size:15px;'>{CHECK}</span>"
                        if on else f"<span style='color:{PANEL_DARK};'>{DOT}</span>")
                cells += f"<td style='text-align:center;background:{rowbg};'>{mark}</td>"
            body += f"<tr style='border-bottom:1px solid {PANEL_DARK};'>{cells}</tr>"
    return (f"<table style='width:100%;border-collapse:collapse;border:1px solid {PANEL_DARK};border-radius:6px;"
            f"overflow:hidden;'><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>")


# ---------------------------------------------------------------- cards
def cards_html():
    cards = ""
    for i, lv in enumerate(LEVELS):
        col = LEVEL_COLOR[lv]
        prev = LEVELS[i - 1] if i > 0 else None
        header = f"The base {DASH} every fleet:" if prev is None else f"Everything in {prev}, plus:"
        items = ""
        for n, c in new_at(lv):
            star = (f"<span style='color:{col};font-weight:700;'>{STAR}</span> " if lv == "Flagship" else
                    f"<span style='color:{col};'>{CHECK}</span> ")
            items += (f"<div style='font-size:12px;color:{INK};margin:4px 0;line-height:1.4;'>{star}{n}</div>")
        flagship_ring = (f"box-shadow:0 0 0 2px {col};" if lv == "Flagship" else "")
        excl_tag = (f"<div style='display:inline-block;background:{col};color:#fff;font-size:9px;font-weight:700;"
                    f"padding:2px 8px;border-radius:10px;letter-spacing:.5px;margin-top:4px;'>EXCLUSIVE TIER</div>"
                    if lv == "Flagship" else "")
        cards += (
            f"<div style='border:1px solid {PANEL_DARK};border-top:4px solid {col};border-radius:8px;"
            f"padding:16px 16px 18px;background:#fff;{flagship_ring}'>"
            f"<div style='font-size:13px;font-weight:800;color:{col};letter-spacing:1px;'>{lv.upper()}</div>"
            f"<div style='font-size:11px;color:{MUTED};min-height:30px;margin-top:2px;'>{LEVEL_WHO[lv]}</div>"
            f"<div style='font-size:26px;font-weight:800;color:{INK};margin-top:6px;'>{cum_count(lv)}"
            f"<span style='font-size:12px;color:{MUTED};font-weight:500;'> benefits total</span></div>"
            f"{excl_tag}"
            f"<div style='font-size:11px;font-weight:700;color:{MUTED};margin:12px 0 4px;text-transform:uppercase;"
            f"letter-spacing:.4px;'>{header}</div>{items}</div>")
    return f"<div style='display:grid;grid-template-columns:repeat(4,1fr);gap:14px;align-items:start;'>{cards}</div>"


# ---------------------------------------------------------------- page
st.markdown(f"<h2 style='color:{INK};margin-bottom:2px;'>Partner Package Ladder</h2>"
            f"<div style='color:{MUTED};font-size:14px;margin-bottom:4px;'>Four cumulative levels {DASH} each keeps "
            f"everything below it and adds more. Bookings (tier) set the level; Flagship also requires big + healthy, "
            f"and unlocks {sum(1 for b in BENEFITS if b[2]=='Flagship')} exclusive premium benefits.</div>",
            unsafe_allow_html=True)
st.caption("Standalone visual tool \u2014 three layout options for the same ladder. Pick one for the deck.")

t1, t2, t3 = st.tabs(["\u2460  Comparison matrix", "\u2461  Pricing cards", "\u2462  Hybrid (recommended)"])

with t1:
    st.markdown("**Every benefit \u00d7 every package.** The Flagship-only rows (shaded) are the proof that "
                "Flagship genuinely outranks Strategic.")
    st.markdown(matrix_html(), unsafe_allow_html=True)
    st.caption(f"{CHECK} included at that level and every level to its right  {DOT}  shaded rows = Flagship-exclusive")

with t2:
    st.markdown("**The ladder as a pricing page.** Each card adds to the one before it; the Flagship card carries "
                "the exclusive top.")
    st.markdown(cards_html(), unsafe_allow_html=True)

with t3:
    st.markdown("**Cards for the story, matrix for the proof.** Lead with the ladder; full grid one click away.")
    st.markdown(cards_html(), unsafe_allow_html=True)
    with st.expander("Compare all benefits across packages (full matrix)"):
        st.markdown(matrix_html(), unsafe_allow_html=True)
