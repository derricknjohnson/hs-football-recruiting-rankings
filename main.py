import sqlite3

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from rankings import rank_players

app = FastAPI(title="HS Football Recruiting Rankings")
app.mount("/static", StaticFiles(directory="static"), name="static")


def query_db(sql, params=()):
    conn = sqlite3.connect("recruiting.db")
    conn.row_factory = sqlite3.Row
    rows = [dict(r) for r in conn.execute(sql, params)]
    conn.close()
    return rows


@app.get("/")
def home():
    return FileResponse("static/index.html")


@app.get("/api/rankings")
def rankings(position: str | None = None, class_year: int | None = None):
    """All players ranked by overall score, optionally filtered."""
    results = rank_players()
    if position:
        results = [r for r in results if r["position"] == position.upper()]
    if class_year:
        results = [r for r in results if r["class_year"] == class_year]
    return results


@app.get("/api/players")
def players(position: str | None = None, state: str | None = None,
            class_year: int | None = None, search: str | None = None):
    """Player list with optional filters, e.g. /api/players?position=RB&state=MN"""
    sql = """SELECT p.id, p.first_name, p.last_name, p.position, p.class_year,
                    p.height_inches, p.weight_lbs, p.hometown, p.state,
                    s.name AS school_name
             FROM players p
             LEFT JOIN schools s ON s.id = p.school_id
             WHERE 1=1"""
    params = []
    if position:
        sql += " AND p.position = ?"
        params.append(position.upper())
    if state:
        sql += " AND p.state = ?"
        params.append(state.upper())
    if class_year:
        sql += " AND p.class_year = ?"
        params.append(class_year)
    if search:
        sql += " AND (p.first_name LIKE ? OR p.last_name LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])
    sql += " ORDER BY p.last_name, p.first_name"
    return query_db(sql, params)


@app.get("/api/players/{player_id}")
def player_detail(player_id: int):
    """Full profile: basics, latest measurables/stats, film grades, offers."""
    rows = query_db(
        """SELECT p.*, s.name AS school_name, s.city AS school_city,
                  s.state AS school_state
           FROM players p
           LEFT JOIN schools s ON s.id = p.school_id
           WHERE p.id = ?""",
        (player_id,),
    )
    if not rows:
        raise HTTPException(status_code=404, detail="Player not found")
    player = rows[0]

    measurables = query_db(
        """SELECT * FROM measurables WHERE player_id = ?
           ORDER BY measured_at DESC, id DESC LIMIT 1""",
        (player_id,),
    )
    stats = query_db(
        """SELECT * FROM season_stats WHERE player_id = ?
           ORDER BY season_year DESC, id DESC LIMIT 1""",
        (player_id,),
    )
    player["measurables"] = measurables[0] if measurables else None
    player["season_stats"] = stats[0] if stats else None
    player["film_grades"] = query_db(
        "SELECT trait, grade, notes FROM film_grades WHERE player_id = ?",
        (player_id,),
    )
    player["recruiting"] = query_db(
        """SELECT c.name AS college, c.level, c.conference,
                  r.status, r.interest_level, r.offer_date
           FROM recruiting_status r
           JOIN college_programs c ON c.id = r.college_id
           WHERE r.player_id = ?
           ORDER BY r.status, c.name""",
        (player_id,),
    )

    # Attach this player's ranking breakdown
    for r in rank_players():
        if r["id"] == player_id:
            player["ranking"] = r
            break

    return player