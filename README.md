# HS Football Recruiting Rankings

A high school football recruiting platform with **transparent player rankings**.
Instead of a black-box star rating, every player's score breaks down into
measurables, on-field production, and film grades — so you can see exactly
*why* a player ranks where he does.
**Live demo:** https://hs-football-recruiting-rankings.onrender.com

![Rankings page](docs/screenshot-rankings.png)

## Features

- **Transparent ranking engine** — overall score = measurables (40%) +
  production (35%) + film (25%), with the full breakdown shown for every player
- **Position-adjusted percentiles** — a lineman's 40 time is compared to other
  linemen, not defensive backs
- **Data confidence score** — shows how complete each player's data is, so
  thin data doesn't pretend to be precise
- **Search and filters** — by position, graduating class, state, and name
- **Player profiles** — measurables (verified vs. self-reported), season
  stats, film trait grades, and recruiting offers/interest by college
- **REST API** with auto-generated docs at `/docs`

![Player profile](docs/screenshot-profile.png)

## How the scoring works

| Component | Weight | What it measures |
|---|---|---|
| Measurables | 40% | Percentile vs. same position across 40-yard dash, shuttle, vertical, bench, and squat |
| Production | 35% | Percentile of per-game stats that fit the position (passing for QBs, rushing for RBs, tackles for LBs, pancake blocks for OL…) |
| Film | 25% | Average of 1–10 trait grades (vision, coverage, technique, etc.) |

If a component is missing, the remaining weights are re-balanced and the
confidence score drops to reflect the thinner data.

## Tech stack

- **Backend:** Python, FastAPI
- **Database:** SQLite (designed to move to PostgreSQL)
- **Frontend:** HTML, CSS, vanilla JavaScript
- **Tests:** pytest

## Run it locally

```bash
git clone https://github.com/derricknjohnson/hs-football-recruiting-rankings.git
cd hs-football-recruiting-rankings
python -m venv .venv
.venv\Scripts\Activate.ps1   # Windows
pip install -r requirements.txt
python init_db.py            # create the database tables
python seed.py               # load the first sample players
python seed_more.py          # expand to 36 sample players
uvicorn main:app --reload
```

Then open http://127.0.0.1:8000

## API endpoints

| Endpoint | Description |
|---|---|
| `GET /api/rankings` | All players ranked; filter with `?position=RB&class_year=2027` |
| `GET /api/players` | Player list; filter with `?position=`, `?state=`, `?class_year=`, `?search=` |
| `GET /api/players/{id}` | Full profile: measurables, stats, film grades, offers, ranking breakdown |

## Tests

```bash
pytest -q
```

Unit tests cover the percentile math (including lower-is-better stats like
the 40-yard dash) and the weighted scoring, including missing-data cases.

## Project structure

```
main.py            FastAPI app and API endpoints
rankings.py        Ranking engine (percentiles, weighted scores)
schema.sql         Database schema (7 tables)
init_db.py         Creates the database
seed.py            Sample players, measurables, stats, offers
seed_more.py       Generates a full 36-player sample roster
test_rankings.py   Unit tests for the ranking engine
static/            Frontend (index.html, styles.css, app.js)
```

## Roadmap

- Deploy live demo
- Side-by-side player comparison with charts
- Scout accounts with watchlists and private notes
- Add/edit player forms with photo upload
- Class-year-adjusted percentiles as the dataset grows

## Note on data

All players are fictional sample data for demonstration. Real player data
would require consent and privacy controls before publishing.

## Author

Built by Derrick Johnson — former college running back, University of
Minnesota Duluth computer science graduate.
