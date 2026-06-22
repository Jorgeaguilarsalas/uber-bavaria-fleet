# Bavaria Fleet Operations — Uber Rides Case Dashboard

Interactive answer to Question 1 of the Uber Fleetpartner Growth case:
segment the Bavaria fleet base and define the engagement model per segment.
Built as an interview-defense artifact — a "let me show you" tool, not a deck.

**Live demo:** _add Streamlit Cloud URL after deploy_

## Four principle tabs
1. **Diagnose before levering** — utilization decomposed by operating model; the
   "same symptom, opposite cure" insight (single-driver → add a shift; multi-driver → fix demand).
2. **Grow with discipline** — multi-shift conversion gates, with one deliberate
   "eligible-but-deferred" case (Katharina: stabilize trajectory before scaling).
3. **Fleet accountability** — five-dimension health scorecard across all 178 fleets,
   tier filter, value-graded table, per-fleet drill-down.
4. **Fleet economics** — defensive €12M decline pool vs offensive €3.7M multi-shift
   lever, with live sliders (floor, capture rate, GB/hour) for real-time pressure-testing.

## Run locally
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python prepare_data.py /path/to/exercise.xlsx   # regenerates bavaria_fleet_data.csv
streamlit run app.py
```
The committed `bavaria_fleet_data.csv` is already built, so the app runs without the Excel file.

## Files
- `app.py` — the dashboard
- `prepare_data.py` — reads the exercise spreadsheet, derives metrics + health scores, writes the CSV
- `bavaria_fleet_data.csv` — prepared dataset (178 fleets)

Built by Jorge Aguilar · https://portfolio.j-l-aguilar-salas.workers.dev/
