import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.cluster import KMeans

def predict_next_score(df):
    if len(df) < 3:
        return "Not enough data"
    df = df.sort_values("date")
    X = np.arange(len(df)).reshape(-1, 1)
    y = df["score"].values
    model = LinearRegression().fit(X, y)
    next_index = np.array([[len(df)]])
    return round(model.predict(next_index)[0], 1)

def cluster_players(df):
    grouped = df.groupby("player")["differential"].mean()
    if len(grouped) < 3:
        return None
    km = KMeans(n_clusters=min(3, len(grouped)), n_init=10)
    labels = km.fit_predict(grouped.values.reshape(-1, 1))
    return dict(zip(grouped.index, labels))
