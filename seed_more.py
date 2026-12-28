import random
import sqlite3

random.seed(42)  # same "random" players every run, so results are predictable

conn = sqlite3.connect("recruiting.db")
conn.execute("PRAGMA foreign_keys = ON")
cur = conn.cursor()

existing = cur.execute("SELECT COUNT(*) FROM players").fetchone()[0]
if existing >= 36:
    print(f"Roster already has {existing} players. Nothing to do.")
    raise SystemExit

first_names = ["Aaron", "Blake", "Cameron", "Darius", "Eli", "Frankie",
               "Gabriel", "Hunter", "Isaiah", "Jordan", "Kaden", "Landon",
               "Mason", "Noah", "Omar", "Preston", "Quentin", "Roman",
               "Silas", "Trent", "Umar", "Victor", "Wyatt", "Xavier",
               "Yusuf", "Zane", "Andre", "Bryce", "Colton", "Devon"]
last_names = ["Adams", "Baker", "Clark", "Davis", "Evans", "Foster",
              "Garcia", "Harris", "Ingram", "Johnson", "Kelly", "Lewis",
              "Moore", "Nelson", "Owens", "Parker", "Quinn", "Rivera",
              "Smith", "Taylor", "Underwood", "Vance", "Walker", "Young",
              "Zamora", "Allen", "Brown", "Cooper", "Dixon", "Ellis"]
hometowns = [("Otsego", "MN"), ("Allen", "TX"), ("Duluth", "MN"),
             ("Jacksonville", "FL"), ("Elk River", "MN"), ("Plano", "TX"),
             ("Rochester", "MN"), ("Houston", "TX"), ("Miami", "FL"),
             ("Fargo", "ND")]

# Typical ranges per position: height, weight, 40, shuttle, vertical, bench, squat
profiles = {
    "QB": {"height": (72, 76), "weight": (195, 225), "forty": (4.60, 4.90),
           "shuttle": (4.20, 4.50), "vertical": (28, 34), "bench": (205, 275),
           "squat": (335, 425)},
    "RB": {"height": (68, 72), "weight": (185, 215), "forty": (4.45, 4.70),
           "shuttle": (4.05, 4.35), "vertical": (32, 38), "bench": (245, 325),
           "squat": (385, 475)},
    "WR": {"height": (70, 75), "weight": (170, 205), "forty": (4.40, 4.65),
           "shuttle": (4.00, 4.30), "vertical": (33, 39), "bench": (185, 265),
           "squat": (315, 405)},
    "LB": {"height": (72, 75), "weight": (215, 245), "forty": (4.55, 4.85),
           "shuttle": (4.20, 4.50), "vertical": (30, 36), "bench": (285, 365),
           "squat": (425, 515)},
    "OL": {"height": (75, 79), "weight": (275, 325), "forty": (5.00, 5.40),
           "shuttle": (4.65, 5.05), "vertical": (23, 29), "bench": (315, 405),
           "squat": (455, 555)},
    "DB": {"height": (70, 74), "weight": (175, 205), "forty": (4.40, 4.65),
           "shuttle": (3.95, 4.25), "vertical": (34, 40), "bench": (225, 305),
           "squat": (365, 455)},
}

traits = {
    "QB": ["arm_strength", "accuracy", "decision_making"],
    "RB": ["vision", "speed", "physicality"],
    "WR": ["speed", "route_running", "ball_skills"],
    "LB": ["physicality", "technique", "speed"],
    "OL": ["physicality", "technique", "footwork"],
    "DB": ["coverage", "speed", "ball_skills"],
}


def make_stats(position):
    """Return a dict of season stats that make sense for the position."""
    games = random.randint(9, 13)
    stats = {"games_played": games}
    if position == "QB":
        stats["passing_yards"] = random.randint(1800, 3600)
        stats["passing_tds"] = random.randint(16, 40)
        stats["interceptions_thrown"] = random.randint(3, 12)
        stats["rushing_yards"] = random.randint(150, 650)
        stats["rushing_tds"] = random.randint(2, 10)
    elif position == "RB":
        stats["rushing_yards"] = random.randint(700, 1800)
        stats["rushing_tds"] = random.randint(7, 24)
        stats["receptions"] = random.randint(10, 40)
        stats["receiving_yards"] = random.randint(100, 450)
        stats["receiving_tds"] = random.randint(0, 5)
    elif position == "WR":
        stats["receptions"] = random.randint(35, 85)
        stats["receiving_yards"] = random.randint(550, 1300)
        stats["receiving_tds"] = random.randint(5, 16)
    elif position == "LB":
        stats["tackles"] = random.randint(65, 135)
        stats["sacks"] = round(random.uniform(1, 9), 1)
        stats["interceptions"] = random.randint(0, 4)
    elif position == "OL":
        stats["pancake_blocks"] = random.randint(18, 55)
    elif position == "DB":
        stats["tackles"] = random.randint(35, 85)
        stats["sacks"] = round(random.uniform(0, 3), 1)
        stats["interceptions"] = random.randint(1, 9)
    return stats


name_index = 0
for position, profile in profiles.items():
    for _ in range(5):  # 5 more per position = 30 new players, 36 total
        first = first_names[name_index]
        last = last_names[name_index]
        name_index += 1
        hometown, state = random.choice(hometowns)
        class_year = random.choice([2027, 2027, 2028, 2028, 2029])
        height = random.randint(*profile["height"])
        weight = random.randint(*profile["weight"])
        school_id = random.randint(1, 4)

        cur.execute(
            """INSERT INTO players (first_name, last_name, position, class_year,
               height_inches, weight_lbs, school_id, hometown, state)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (first, last, position, class_year, height, weight,
             school_id, hometown, state),
        )
        player_id = cur.lastrowid

        cur.execute(
            """INSERT INTO measurables (player_id, forty_yard_dash, shuttle,
               vertical_jump, bench_press_lbs, squat_lbs, measured_at, verified)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (player_id,
             round(random.uniform(*profile["forty"]), 2),
             round(random.uniform(*profile["shuttle"]), 2),
             round(random.uniform(*profile["vertical"]), 1),
             random.randint(*profile["bench"]),
             random.randint(*profile["squat"]),
             "2026-06-15",
             random.choice([0, 1])),
        )

        stats = make_stats(position)
        columns = ["player_id", "season_year"] + list(stats.keys())
        placeholders = ", ".join("?" for _ in columns)
        cur.execute(
            f"INSERT INTO season_stats ({', '.join(columns)}) VALUES ({placeholders})",
            [player_id, 2026] + list(stats.values()),
        )

        for trait in traits[position]:
            cur.execute(
                "INSERT INTO film_grades (player_id, trait, grade) VALUES (?, ?, ?)",
                (player_id, trait, random.randint(6, 10)),
            )

        # About 40% of players have recruiting interest or an offer
        if random.random() < 0.4:
            status = random.choice(["interest", "offer"])
            cur.execute(
                """INSERT INTO recruiting_status (player_id, college_id, status,
                   interest_level, offer_date) VALUES (?, ?, ?, ?, ?)""",
                (player_id, random.randint(1, 4), status,
                 random.choice(["warm", "cool"]),
                 "2026-09-01" if status == "offer" else None),
            )

conn.commit()

print("Players by position:")
for position, count in cur.execute(
    "SELECT position, COUNT(*) FROM players GROUP BY position ORDER BY position"
):
    print(f"  {position}: {count}")
total = cur.execute("SELECT COUNT(*) FROM players").fetchone()[0]
print(f"Total players: {total}")

conn.close()