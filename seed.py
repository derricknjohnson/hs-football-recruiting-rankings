import sqlite3

conn = sqlite3.connect("recruiting.db")
conn.execute("PRAGMA foreign_keys = ON")
cur = conn.cursor()

# Clear existing sample data so re-running this script is safe
for table in ["recruiting_status", "film_grades", "season_stats", "measurables", "players", "college_programs", "schools"]:
    cur.execute(f"DELETE FROM {table}")

schools = [
    ("Lakeview High", "Otsego", "MN"),
    ("Cedar Ridge High", "Allen", "TX"),
    ("Westbrook High", "Duluth", "MN"),
    ("Palm Coast High", "Jacksonville", "FL"),
]
cur.executemany("INSERT INTO schools (name, city, state) VALUES (?, ?, ?)", schools)

players = [
    # first, last, pos, class, ht_in, wt, school_id, hometown, state
    ("Marcus", "Reed", "RB", 2027, 70, 195, 1, "Otsego", "MN"),
    ("Jaylen", "Brooks", "QB", 2027, 74, 205, 2, "Allen", "TX"),
    ("Tyler", "Nguyen", "WR", 2028, 71, 175, 3, "Duluth", "MN"),
    ("Deshawn", "Carter", "LB", 2027, 73, 225, 4, "Jacksonville", "FL"),
    ("Ethan", "Kowalski", "OL", 2028, 77, 295, 1, "Elk River", "MN"),
    ("Caleb", "Ortiz", "DB", 2027, 72, 185, 2, "Plano", "TX"),
]
cur.executemany(
    """INSERT INTO players (first_name, last_name, position, class_year, height_inches, weight_lbs, school_id, hometown, state) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
    players,
)

measurables = [
    # player_id, 40, shuttle, vertical, bench, squat, date, verified
    (1, 4.52, 4.21, 34.5, 275, 405, "2026-06-15", 1),
    (2, 4.68, 4.35, 31.0, 225, 365, "2026-06-15", 1),
    (3, 4.48, 4.12, 36.0, 185, 315, "2026-07-01", 0),
    (4, 4.61, 4.28, 33.0, 315, 455, "2026-06-20", 1),
    (5, 5.21, 4.85, 26.5, 335, 495, "2026-06-15", 1),
    (6, 4.44, 4.05, 38.0, 245, 385, "2026-07-01", 0),
]
cur.executemany(
    """INSERT INTO measurables (player_id, forty_yard_dash, shuttle, vertical_jump, bench_press_lbs, squat_lbs, measured_at, verified) VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
    measurables,
)

stats = [
    # player_id, season, games, pass_yds, pass_td, int_thrown, rush_yds, rush_td,
    # rec, rec_yds, rec_td, tackles, sacks, ints, pancakes
    (1, 2026, 11, None, None, None, 1480, 18, 24, 310, 3, None, None, None, None),
    (2, 2026, 12, 3250, 34, 7, 420, 6, None, None, None, None, None, None, None),
    (3, 2026, 10, None, None, None, 85, 1, 58, 920, 11, None, None, None, None),
    (4, 2026, 11, None, None, None, None, None, None, None, None, 112, 6.5, 2, None),
    (5, 2026, 11, None, None, None, None, None, None, None, None, None, None, None, 38),
    (6, 2026, 12, None, None, None, None, None, None, None, None, 64, 1.0, 7, None),
]
cur.executemany(
    """INSERT INTO season_stats (player_id, season_year, games_played, passing_yards, passing_tds, interceptions_thrown, rushing_yards, rushing_tds, receptions, receiving_yards, receiving_tds, tackles, sacks, interceptions, pancake_blocks) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
    stats,
)

film_grades = [
    (1, "vision", 9), (1, "speed", 8), (1, "physicality", 8),
    (2, "arm_strength", 9), (2, "accuracy", 8), (2, "decision_making", 7),
    (3, "speed", 9), (3, "route_running", 8), (3, "ball_skills", 9),
    (4, "physicality", 9), (4, "technique", 8), (4, "speed", 7),
    (5, "physicality", 9), (5, "technique", 8), (5, "footwork", 7),
    (6, "coverage", 9), (6, "speed", 9), (6, "ball_skills", 8),
]
cur.executemany(
    "INSERT INTO film_grades (player_id, trait, grade) VALUES (?, ?, ?)",
    film_grades,
)

colleges = [
    ("South Dakota State", "Brookings", "SD", "FCS", "MVFC"),
    ("Minnesota", "Minneapolis", "MN", "FBS", "Big Ten"),
    ("North Dakota State", "Fargo", "ND", "FCS", "MVFC"),
    ("Texas", "Austin", "TX", "FBS", "SEC"),
]
cur.executemany(
    "INSERT INTO college_programs (name, city, state, level, conference) VALUES (?, ?, ?, ?, ?)",
    colleges,
)

recruiting = [
    # player_id, college_id, status, interest_level, offer_date
    (1, 1, "offer", "warm", "2026-09-01"),
    (1, 2, "interest", "warm", None),
    (2, 4, "interest", "cool", None),
    (4, 3, "offer", "warm", "2026-08-15"),
    (6, 2, "offer", "cool", "2026-10-01"),
]
cur.executemany(
    """INSERT INTO recruiting_status (player_id, college_id, status, interest_level, offer_date) VALUES (?, ?, ?, ?, ?)""",
    recruiting,
)

conn.commit()

rows = cur.execute(
    """SELECT p.first_name, p.last_name, p.position, s.name, m.forty_yard_dash FROM players p JOIN schools s ON s.id = p.school_id JOIN measurables m ON m.player_id = p.id ORDER BY m.forty_yard_dash"""
).fetchall()

for row in rows:
    print(row)

conn.close()
print("Seed complete.")