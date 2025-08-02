import sqlite3
import pandas as pd

def compute_differential(score, rating, slope):
    return (score - rating) * 113 / slope

def calculate_handicap(differentials):
    if len(differentials) == 0:
        return None
    return round(sum(sorted(differentials)[:min(8, len(differentials))]) / min(8, len(differentials)), 1)

def save_round(player, team, date, course, score, course_rating, slope_rating, differential, path="scores.db"):
    conn = sqlite3.connect(path)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS rounds (
        player TEXT, team TEXT, date TEXT, course TEXT,
        score INTEGER, course_rating REAL, slope_rating REAL,
        differential REAL
    )""")
    conn.execute("""
        INSERT INTO rounds (player, team, date, course, score, course_rating, slope_rating, differential)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (player, team, date, course, score, course_rating, slope_rating, differential))
    conn.commit()
    conn.close()

def load_data(path="scores.db"):
    try:
        df = pd.read_sql("SELECT * FROM rounds", sqlite3.connect(path))
        return df
    except Exception:
        return pd.DataFrame()
