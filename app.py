import streamlit as st
import pandas as pd
import plotly.express as px
from handicap_utils import (
    compute_differential,
    calculate_handicap,
    load_data,
    save_round
)
from ai_insights import predict_next_score, cluster_players

DB_PATH = "scores.db"

st.set_page_config(page_title="🏌️ Golf Handicap & AI App", layout="wide")

# Background image styling
st.markdown("""
    <style>
    [data-testid="stAppViewContainer"] {
        background-image: url('https://images.unsplash.com/photo-1506744038136-46273834b3fb?auto=format&fit=crop&w=1470&q=80');
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
        filter: brightness(0.4);
        z-index: -1;
    }
    [data-testid="stSidebar"] > div:first-child {
        background-color: rgba(255, 255, 255, 0.9);
        padding: 1rem;
        border-radius: 10px;
    }
    main > div {
        background-color: rgba(255, 255, 255, 0.9) !important;
        border-radius: 10px;
        padding: 1rem 2rem;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🏌️ Golf Handicap Tracker with AI Insights")

# Sidebar input
st.sidebar.header("📋 Submit a Round")
player = st.sidebar.text_input("Player name")
team = st.sidebar.text_input("Team name (optional)", value="Individual")
date = st.sidebar.date_input("Date")
course = st.sidebar.text_input("Course name")
score = st.sidebar.number_input("Score", min_value=40, max_value=200)
course_rating = st.sidebar.number_input("Course rating (e.g. 72.5)", format="%.1f")
slope_rating = st.sidebar.number_input("Slope rating (e.g. 113)", step=1, value=113)

if st.sidebar.button("Submit Round"):
    diff = compute_differential(score, course_rating, slope_rating)
    save_round(player, team, date.isoformat(), course, int(score), float(course_rating), int(slope_rating), diff)
    st.sidebar.success("✅ Round saved!")

# Load data
df = load_data(path=DB_PATH)
if df.empty:
    st.info("No data yet. Use the sidebar to add a round.")
    st.stop()

# Player Leaderboard
st.subheader("🏅 Player Leaderboard (by Estimated Handicap)")
players = df["player"].unique()
handicaps = []
for p in players:
    diffs = df[df["player"] == p]["differential"].values
    hdcp = calculate_handicap(diffs)
    handicaps.append({"player": p, "handicap": hdcp, "rounds": len(diffs)})

hdcp_df = pd.DataFrame(handicaps).sort_values("handicap")
st.dataframe(hdcp_df.style.format({"handicap": "{:.1f}"}), use_container_width=True)

# Team leaderboard
st.subheader("👥 Team Averages")
if "team" in df.columns:
    team_scores = df.groupby("team").agg({
        "differential": "mean",
        "player": pd.Series.nunique
    }).reset_index()
    team_scores.columns = ["team", "avg_differential", "num_players"]
    st.dataframe(team_scores.sort_values("avg_differential"), use_container_width=True)

# Trend chart
st.subheader("📊 Handicap Trends Over Time")
df["date"] = pd.to_datetime(df["date"])
fig = px.line(df, x="date", y="differential", color="player", markers=True, title="Differential Over Time")
st.plotly_chart(fig, use_container_width=True)

# AI predictions
st.subheader("🤖 Predicted Next Score (AI)")
ai_preds = []
for p in players:
    player_df = df[df["player"] == p]
    pred = predict_next_score(player_df)
    ai_preds.append({"player": p, "predicted_next_score": pred})

pred_df = pd.DataFrame(ai_preds)
st.dataframe(pred_df, use_container_width=True)

# Clustering
st.subheader("🔍 Player Performance Clusters")
clusters = cluster_players(df)
if clusters:
    cluster_df = pd.DataFrame(list(clusters.items()), columns=["player", "cluster"])
    st.dataframe(cluster_df.sort_values("cluster"), use_container_width=True)
else:
    st.info("Not enough player data to generate clusters.")
