"""Transparent ranking engine for HS football recruiting.

Every player's overall score breaks down into three parts:
- Measurables (40%): percentile vs. players at the same position
- Production  (35%): percentile of per-game stats vs. same position
- Film        (25%): average trait grade, scaled to 100

A confidence score shows how complete the player's data is, so thin
data doesn't pretend to be precise.
"""

import sqlite3

MEASURABLES = [
    ("forty_yard_dash", False),   # lower is better
    ("shuttle", False),           # lower is better
    ("vertical_jump", True),      # higher is better
    ("bench_press_lbs", True),
    ("squat_lbs", True),
]

# Which per-game stats count as "production" for each position
PRODUCTION_STATS = {
    "QB": ["passing_yards", "passing_tds"],
    "RB": ["rushing_yards", "rushing_tds", "receiving_yards"],
    "WR": ["receiving_yards", "receptions", "receiving_tds"],
    "LB": ["tackles", "sacks"],
    "OL": ["pancake_blocks"],
    "DB": ["interceptions", "tackles"],
}

WEIGHTS = {"measurables": 0.40, "production": 0.35, "film": 0.25}


def percentile(value, peer_values, higher_is_better=True):
    """Where value ranks among peers, 0-100. Best peer scores 100, worst 0."""
    peers = [v for v in peer_values if v is not None]
    if value is None or len(peers) < 2:
        return None
    if higher_is_better:
        worse = sum(1 for v in peers if v < value)
    else:
        worse = sum(1 for v in peers if v > value)
    return round(worse / (len(peers) - 1) * 100, 1)


def weighted_overall(scores):
    """Blend component scores, re-weighting around any that are missing."""
    available = {k: v for k, v in scores.items() if v is not None}
    if not available:
        return None
    total_weight = sum(WEIGHTS[k] for k in available)
    return round(
        sum(WEIGHTS[k] * v for k, v in available.items()) / total_weight, 1
    )


def load_players(db_path="recruiting.db"):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    players = [dict(r) for r in cur.execute("SELECT * FROM players")]

    # Latest measurables row per player
    measurables = {}
    for row in cur.execute("SELECT * FROM measurables ORDER BY measured_at, id"):
        measurables[row["player_id"]] = dict(row)

    # Latest season stats per player
    stats = {}
    for row in cur.execute("SELECT * FROM season_stats ORDER BY season_year, id"):
        stats[row["player_id"]] = dict(row)

    # Film grades grouped by player
    film = {}
    for row in cur.execute("SELECT player_id, grade FROM film_grades"):
        film.setdefault(row["player_id"], []).append(row["grade"])

    conn.close()
    return players, measurables, stats, film


def rank_players(db_path="recruiting.db"):
    players, measurables, stats, film = load_players(db_path)

    # Group peer values by position for percentile comparisons
    by_position = {}
    for p in players:
        by_position.setdefault(p["position"], []).append(p)

    ranked = []
    for p in players:
        peers = by_position[p["position"]]
        m = measurables.get(p["id"], {})
        s = stats.get(p["id"], {})

        # Measurables score: average percentile across the five tests
        m_scores = []
        for field, higher in MEASURABLES:
            peer_values = [measurables.get(peer["id"], {}).get(field)
                           for peer in peers]
            score = percentile(m.get(field), peer_values, higher)
            if score is not None:
                m_scores.append(score)
        measurables_score = round(sum(m_scores) / len(m_scores), 1) if m_scores else None

        # Production score: average percentile of per-game stats
        p_scores = []
        games = s.get("games_played")
        for field in PRODUCTION_STATS.get(p["position"], []):
            def per_game(player_id, field=field):
                row = stats.get(player_id, {})
                value, g = row.get(field), row.get("games_played")
                if value is None or not g:
                    return None
                return value / g
            score = percentile(per_game(p["id"]),
                               [per_game(peer["id"]) for peer in peers], True)
            if score is not None:
                p_scores.append(score)
        production_score = round(sum(p_scores) / len(p_scores), 1) if p_scores else None

        # Film score: average grade (1-10) scaled to 100
        grades = film.get(p["id"], [])
        film_score = round(sum(grades) / len(grades) * 10, 1) if grades else None

        scores = {"measurables": measurables_score,
                  "production": production_score,
                  "film": film_score}
        overall = weighted_overall(scores)

        # Confidence: how much of the expected data we actually have
        completeness = [
            len(m_scores) / len(MEASURABLES),
            1.0 if p_scores else 0.0,
            1.0 if grades else 0.0,
        ]
        confidence = round(sum(completeness) / len(completeness) * 100)

        ranked.append({
            "id": p["id"],
            "name": f"{p['first_name']} {p['last_name']}",
            "position": p["position"],
            "class_year": p["class_year"],
            "overall": overall,
            "measurables_score": measurables_score,
            "production_score": production_score,
            "film_score": film_score,
            "confidence": confidence,
        })

    ranked.sort(key=lambda r: (r["overall"] is None, -(r["overall"] or 0)))
    return ranked


if __name__ == "__main__":
    print(f"{'Player':<22} {'Pos':<4} {'Class':<6} {'Overall':<8} "
          f"{'Meas':<6} {'Prod':<6} {'Film':<6} {'Conf'}")
    for r in rank_players()[:15]:
        print(f"{r['name']:<22} {r['position']:<4} {r['class_year']:<6} "
              f"{r['overall']:<8} {r['measurables_score']:<6} "
              f"{r['production_score']:<6} {r['film_score']:<6} {r['confidence']}%")