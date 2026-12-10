import altair as alt
import pandas as pd
import psycopg
import requests
import streamlit as st

from txcommon import env, postgres_dsn

st.set_page_config(page_title="Lintern Cripto Operations", layout="wide")
API = env("MODEL_API_URL", "http://model-api:8000")
COLORS = alt.Scale(domain=["green", "yellow", "red"], range=["#2e9e5b", "#e8b923", "#d64545"])


@st.cache_data(ttl=60)
def query(sql, params=None):
    with psycopg.connect(postgres_dsn()) as conn, conn.cursor() as cur:
        cur.execute(sql, params)
        return pd.DataFrame(cur.fetchall(), columns=[c.name for c in cur.description])


@st.cache_data(ttl=60)
def models():
    return requests.get(f"{API}/models", timeout=10).json()


st.title("Lintern Cripto Operations: crypto transaction risk")
st.caption("Medallion pipeline: bronze (raw Elliptic CSV) → silver (labelled, validated) → model API → gold (score + traffic light)")

info = models()
versions = [m["version"] for m in info["available"]]
version = st.selectbox("Model version", versions, index=versions.index(info["default"]) if info["default"] in versions else 0)
meta = next(m for m in info["available"] if m["version"] == version)

st.subheader("Model quality (test: time steps 35-49, never seen in training)")
m = meta["metrics"]
cols = st.columns(4)
cols[0].metric("Recall (illicit found)", f"{m['recall']:.0%}", help="Share of illicit transactions the model catches")
cols[1].metric("Precision", f"{m['precision']:.0%}", help="Share of red/illicit calls that were really illicit")
cols[2].metric("F1", f"{m['f1']:.2f}")
cols[3].metric("Test transactions", f"{m['n_test']:,}", help=f"{m['illicit_in_test']} illicit")
st.caption("We report Recall, Precision and F1, not accuracy: illicit cases are rare, so accuracy is misleading.")
st.dataframe(pd.DataFrame([{"model": x["version"], "recall": x["metrics"]["recall"], "precision": x["metrics"]["precision"],
                            "f1": x["metrics"]["f1"], "description": x["description"]} for x in info["available"]]),
             hide_index=True, use_container_width=True)

st.subheader("Traffic light of scored transactions")
st.caption("Includes every labelled transaction (training steps 1-34 too), so red counts look better than they would on new data. Judge quality with the test metrics above.")
light = query("SELECT timestep, light, SUM(n)::int AS n FROM gold.light_by_timestep WHERE model_version=%s GROUP BY 1,2 ORDER BY 1", (version,))
if light.empty:
    st.warning("No data yet. Run the pipeline: docker compose run --rm pipeline")
else:
    totals = light.groupby("light").n.sum()
    k = st.columns(3)
    for col, name in zip(k, ["green", "yellow", "red"]):
        col.metric(name.capitalize(), f"{int(totals.get(name, 0)):,}")
    st.altair_chart(alt.Chart(light).mark_bar().encode(
        x=alt.X("timestep:O", title="Time step"), y=alt.Y("n:Q", title="Transactions"),
        color=alt.Color("light:N", scale=COLORS, legend=alt.Legend(title="Light")), tooltip=["timestep", "light", "n"]
    ).properties(height=300), use_container_width=True)

    st.subheader("Highest-risk transactions")
    top = query("SELECT g.tx_id, s.timestep, g.score, g.light, s.label AS real_label FROM gold.transaction_risk g "
                "JOIN silver.transactions s USING (tx_id) WHERE g.model_version=%s ORDER BY g.score DESC LIMIT 15", (version,))
    st.dataframe(top, hide_index=True, use_container_width=True)

st.subheader("Bitcoin network activity (second source: mempool.space API)")
st.caption("Latest blocks fetched by the pipeline. Context about the same network the model was trained on; the model does not score these blocks.")
blocks = query("SELECT height, block_time, tx_count, median_fee_sat_vb FROM silver.btc_blocks ORDER BY height DESC LIMIT 60")
if blocks.empty:
    st.info("No blocks yet. The pipeline loads them from the public API on each run.")
else:
    k = st.columns(3)
    k[0].metric("Latest block", f"{int(blocks.height.iloc[0]):,}")
    k[1].metric("Average transactions per block", f"{blocks.tx_count.mean():,.0f}")
    k[2].metric("Median fee (sat/vB)", f"{blocks.median_fee_sat_vb.median():.1f}")
    st.altair_chart(alt.Chart(blocks).mark_bar().encode(
        x=alt.X("height:O", title="Block height", sort="descending"), y=alt.Y("tx_count:Q", title="Transactions in block"),
        tooltip=["height", "block_time", "tx_count", "median_fee_sat_vb"]).properties(height=250), use_container_width=True)

st.subheader("Pipeline runs")
st.dataframe(query("SELECT run_id, status, started_at, finished_at, stats FROM ops.pipeline_runs ORDER BY started_at DESC LIMIT 10"),
             hide_index=True, use_container_width=True)
