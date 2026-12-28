CREATE TABLE IF NOT EXISTS schools (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    city TEXT,
    state TEXT
);

CREATE TABLE IF NOT EXISTS players (
    id INTEGER PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    position TEXT NOT NULL,
    class_year INTEGER NOT NULL,
    height_inches INTEGER,
    weight_lbs INTEGER,
    school_id INTEGER REFERENCES schools(id),
    hometown TEXT,
    state TEXT,
    photo_url TEXT,
    hudl_url TEXT,
    youtube_url TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS measurables (
    id INTEGER PRIMARY KEY,
    player_id INTEGER NOT NULL REFERENCES players(id),
    forty_yard_dash REAL,
    shuttle REAL,
    vertical_jump REAL,
    bench_press_lbs INTEGER,
    squat_lbs INTEGER,
    measured_at TEXT,
    verified INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS season_stats (
    id INTEGER PRIMARY KEY,
    player_id INTEGER NOT NULL REFERENCES players(id),
    season_year INTEGER NOT NULL,
    games_played INTEGER,
    passing_yards INTEGER,
    passing_tds INTEGER,
    interceptions_thrown INTEGER,
    rushing_yards INTEGER,
    rushing_tds INTEGER,
    receptions INTEGER,
    receiving_tds INTEGER,
    receiving_yards INTEGER,
    tackles INTEGER,
    sacks REAL,
    interceptions INTEGER,
    pancake_blocks INTEGER
);

CREATE TABLE IF NOT EXISTS film_grades (
    id INTEGER PRIMARY KEY,
    player_id INTEGER NOT NULL REFERENCES players(id),
    trait TEXT NOT NULL,
    grade INTEGER NOT NULL CHECK (grade BETWEEN 1 AND 10),
    notes TEXT,
    graded_at TEXT
);

CREATE TABLE IF NOT EXISTS college_programs (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    city TEXT,
    state TEXT,
    level TEXT,
    conference TEXT
);

CREATE TABLE IF NOT EXISTS recruiting_status (
    id INTEGER PRIMARY KEY,
    player_id INTEGER NOT NULL REFERENCES players(id),
    college_id INTEGER NOT NULL REFERENCES college_programs(id),
    status TEXT NOT NULL DEFAULT 'interest',
    interest_level TEXT,
    offer_date TEXT,
    notes TEXT,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (player_id, college_id)
);