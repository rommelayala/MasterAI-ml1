import os

import altair as alt
import pandas as pd
import psycopg
import streamlit as st

LOW, HIGH = 0.30, 0.70  # traffic-light limits: green below LOW, red from HIGH (initial values, to tune with recall and precision)
COLORS = alt.Scale(domain=["green", "yellow", "red"], range=["#2e9e5b", "#e8b923", "#d64545"])
LIGHT_SQL = "CASE WHEN score >= %(high)s THEN 'red' WHEN score >= %(low)s THEN 'yellow' ELSE 'green' END"

st.set_page_config(page_title="Lintern Cripto Operations", layout="wide")


@st.cache_data(ttl=30)
def query(sql, params=None):
    with psycopg.connect(host=os.environ.get("DB_HOST", "db"), dbname=os.environ["POSTGRES_DB"],
                         user=os.environ["POSTGRES_USER"], password=os.environ["POSTGRES_PASSWORD"]) as conn, conn.cursor() as cur:
        cur.execute(sql, params)
        return pd.DataFrame(cur.fetchall(), columns=[c.name for c in cur.description])


st.title("Lintern Cripto Operations: suspicious transaction detection")
st.caption("Models trained on the Elliptic Bitcoin dataset. All numbers below are on the test time steps (35-49), which the models never saw in training.")

latest = query("SELECT DISTINCT ON (model_version) experiment_id, model_version, description, trained_at, metrics "
               "FROM ml.experiments ORDER BY model_version, trained_at DESC")
if latest.empty:
    st.warning("No experiments yet. Train the models: docker compose run --rm trainer")
    st.stop()

st.subheader("Model comparison")
m = pd.json_normalize(latest["metrics"])
comparison = pd.concat([latest[["model_version", "description"]], m[["recall", "precision", "f1", "tp", "fp", "fn", "tn"]]], axis=1)
st.dataframe(comparison, hide_index=True, use_container_width=True)
st.caption("We report Recall, Precision and F1, not accuracy: illicit cases are rare, so accuracy is misleading.")

version = st.selectbox("Model", latest["model_version"])
row = latest[latest["model_version"] == version].iloc[0]
experiment_id, metrics = int(row["experiment_id"]), row["metrics"]
cols = st.columns(4)
cols[0].metric("Recall (illicit found)", f"{metrics['recall']:.0%}", help="Share of illicit transactions the model catches")
cols[1].metric("Precision", f"{metrics['precision']:.0%}", help="Share of illicit calls that were really illicit")
cols[2].metric("F1", f"{metrics['f1']:.2f}")
cols[3].metric("Test transactions", f"{metrics['n_test']:,}", help=f"{metrics['illicit_in_test']} illicit")

st.subheader("Traffic light by time step")
st.caption(f"Green below {LOW}, yellow from {LOW}, red from {HIGH}. Yellow and red are the transactions an auditor should review.")
light = query(f"SELECT timestep, {LIGHT_SQL} AS light, COUNT(*)::int AS n FROM ml.test_scores WHERE experiment_id = %(id)s GROUP BY 1, 2 ORDER BY 1",
              {"id": experiment_id, "low": LOW, "high": HIGH})
totals = light.groupby("light").n.sum()
for col, name in zip(st.columns(3), ["green", "yellow", "red"]):
    col.metric(name.capitalize(), f"{int(totals.get(name, 0)):,}")
st.altair_chart(alt.Chart(light).mark_bar().encode(
    x=alt.X("timestep:O", title="Time step"), y=alt.Y("n:Q", title="Transactions"),
    color=alt.Color("light:N", scale=COLORS, legend=alt.Legend(title="Light")), tooltip=["timestep", "light", "n"]
).properties(height=300), use_container_width=True)

st.subheader("Highest-risk transactions")
st.dataframe(query("SELECT tx_id, timestep, score, label AS real_label FROM ml.test_scores WHERE experiment_id = %(id)s ORDER BY score DESC LIMIT 15",
                   {"id": experiment_id}), hide_index=True, use_container_width=True)

st.subheader("Experiment history")
history = query("SELECT experiment_id, model_version, trained_at, metrics FROM ml.experiments ORDER BY trained_at DESC LIMIT 20")
history = pd.concat([history.drop(columns="metrics"), pd.json_normalize(history["metrics"])[["recall", "precision", "f1"]]], axis=1)
st.dataframe(history, hide_index=True, use_container_width=True)
