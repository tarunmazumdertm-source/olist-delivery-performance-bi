from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

import duckdb
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Olist | Delivery & Customer Analytics", page_icon="📦", layout="wide")

NAVY, BLUE, TEAL, GOLD, RED, MUTED = "#14243A", "#2878B5", "#159A91", "#E6A23C", "#D65A5A", "#738197"
PALETTE = [BLUE, TEAL, GOLD, RED, "#8064A2", "#6B8E23", "#C47A43"]

st.markdown("""
<style>
.stApp{background:#F5F7FA}.block-container{padding-top:1.5rem;max-width:1500px}
[data-testid="stMetric"]{background:white;border:1px solid #E4EAF1;border-radius:13px;padding:15px}
.hero{background:linear-gradient(110deg,#14243A,#1E4966,#167D7A);border-radius:17px;padding:25px 29px;color:white;margin-bottom:18px}
.hero h1{color:white;font-size:1.75rem;margin:0 0 5px}.hero p{color:#DCE8F0;margin:0}
.section-title{color:#14243A;font-size:1.12rem;font-weight:700;margin:.3rem 0 .65rem}
.baseline{color:#738197;font-size:.76rem;margin-top:-10px;margin-bottom:9px}
.note-card{background:white;border:1px solid #E4EAF1;border-left:4px solid #159A91;border-radius:11px;padding:14px 16px;color:#33465C}
div[data-testid="stPlotlyChart"]{background:white;border:1px solid #E4EAF1;border-radius:13px;padding:8px}
section[data-testid="stSidebar"]{background:#EDF2F7}
</style>
""", unsafe_allow_html=True)


def find_data_dir():
    options = [Path.cwd() / "data", Path(__file__).resolve().parents[2] / "data"]
    for p in options:
        if p.is_dir() and (p / "manifest.json").exists():
            return p
    raise FileNotFoundError("Cannot find data/manifest.json. Check that the data folder is committed to GitHub.")


@st.cache_resource
def connect_parquet(data_path):
    con = duckdb.connect(":memory:")
    names = ["fact_order_fulfillment", "fact_sales_item", "fact_payment", "fact_review",
             "dim_location", "dim_order_status", "dim_delivery_status", "dim_seller", "dim_customer"]
    for name in names:
        pattern = (Path(data_path) / name / "*.parquet").as_posix()
        con.execute(f"CREATE VIEW {name} AS SELECT * FROM read_parquet('{pattern}', union_by_name=true)")
    return con


def df(sql, params=()):
    return con.execute(sql, params).fetchdf()


def one(sql, params=()):
    x = df(sql, params)
    return {} if x.empty else x.iloc[0].to_dict()


def scope(start, end, region, states):
    parts = ["f.purchase_ts >= ?", "f.purchase_ts < ?"]
    args = [start, end + timedelta(days=1)]
    if region != "All regions":
        parts.append("loc.region_name = ?")
        args.append(region)
    if states:
        parts.append("loc.state_code IN (" + ",".join(["?"] * len(states)) + ")")
        args.extend(states)
    return "WHERE " + " AND ".join(parts), tuple(args)


def money(v):
    return "—" if v is None or pd.isna(v) else f"R$ {float(v):,.2f}"


def num(v, n=2):
    return "—" if v is None or pd.isna(v) else f"{float(v):,.{n}f}"


def percent(v):
    return "—" if v is None or pd.isna(v) else f"{float(v):.2f}%"


def metric(col, label, value, baseline=None):
    col.metric(label, value)
    if baseline:
        col.markdown(f'<div class="baseline">EDA baseline: {baseline}</div>', unsafe_allow_html=True)


def layout(fig, height=350):
    fig.update_layout(height=height, margin=dict(l=18,r=18,t=42,b=18),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="white",
                      font=dict(family="Arial",color=NAVY,size=12), title_font=dict(size=15,color=NAVY),
                      legend_title_text="")
    fig.update_xaxes(showgrid=False,linecolor="#E7ECF2")
    fig.update_yaxes(gridcolor="#EDF1F5",zeroline=False)
    return fig


st.sidebar.markdown("# 📦 Olist Analytics")
st.sidebar.caption("Delivery performance · Customer satisfaction · Sales")
st.sidebar.divider()

try:
    data_dir = find_data_dir()
    con = connect_parquet(str(data_dir))
except Exception as exc:
    st.error(f"Could not load the Parquet data: {exc}")
    st.info("Check that data/manifest.json and all nine table folders are in the repository.")
    st.stop()

bounds = one("SELECT MIN(CAST(purchase_ts AS DATE)) min_date, MAX(CAST(purchase_ts AS DATE)) max_date FROM fact_order_fulfillment")
min_date, max_date = bounds["min_date"], bounds["max_date"]
if isinstance(min_date, pd.Timestamp): min_date = min_date.date()
if isinstance(max_date, pd.Timestamp): max_date = max_date.date()

regions = df("""SELECT DISTINCT l.region_name FROM fact_order_fulfillment f
JOIN dim_location l ON l.location_key=f.customer_location_key
WHERE f.customer_location_key<>-1 ORDER BY l.region_name""")["region_name"].dropna().tolist()

st.sidebar.markdown("**Report filters**")
dates = st.sidebar.date_input("Purchase date range", value=(min_date,max_date), min_value=min_date,max_value=max_date)
if isinstance(dates,(tuple,list)) and len(dates)==2: start_date,end_date=dates
else: start_date=end_date=dates
region = st.sidebar.selectbox("Customer region",["All regions"]+regions)
state_sql = """SELECT DISTINCT l.state_code FROM fact_order_fulfillment f
JOIN dim_location l ON l.location_key=f.customer_location_key WHERE f.customer_location_key<>-1"""
state_args=()
if region!="All regions":
    state_sql+=" AND l.region_name=?"
    state_args=(region,)
state_sql+=" ORDER BY l.state_code"
states=df(state_sql,state_args)["state_code"].dropna().tolist()
selected_states=st.sidebar.multiselect("Customer state(s)",states,default=[])
st.sidebar.caption("Filters apply to purchase date and customer location. K12 is project-wide.")
where,params=scope(start_date,end_date,region,selected_states)
loc_join="LEFT JOIN dim_location loc ON loc.location_key=f.customer_location_key"
page=st.sidebar.radio("Dashboard page",["Executive overview","Delivery performance","Customer satisfaction"])

st.markdown('<div class="hero"><h1>Olist: From Order to Review</h1><p>How does delivery performance affect customer satisfaction and sales?</p></div>',unsafe_allow_html=True)
st.caption(f"Data source: Parquet files queried with DuckDB · {data_dir}")
st.caption(f"Selected purchase period: {start_date:%d %b %Y} – {end_date:%d %b %Y}")

kpis=one(f"""SELECT
(SELECT SUM(si.item_price) FROM fact_sales_item si JOIN fact_order_fulfillment f ON f.order_key=si.order_key {loc_join} {where} AND si.is_sales_eligible=1) k01_gmv,
(SELECT COUNT(DISTINCT f.order_id) FROM fact_order_fulfillment f {loc_join} {where} AND f.is_sales_eligible=1) k02_orders,
(SELECT SUM(p.payment_value) FROM fact_payment p JOIN fact_order_fulfillment f ON f.order_key=p.order_key {loc_join} {where} AND p.is_sales_eligible=1) payment_value""",params*3)
orders=int(kpis.get("k02_orders") or 0)
aov=(float(kpis.get("payment_value") or 0)/orders) if orders else None

delivery=one(f"""SELECT
100.0*SUM(CASE WHEN is_on_time=1 THEN 1 ELSE 0 END)/NULLIF(SUM(CASE WHEN is_delivery_kpi_eligible=1 THEN 1 ELSE 0 END),0) k04,
AVG(CASE WHEN is_delivery_kpi_eligible=1 THEN delivery_days END) k05,
AVG(CASE WHEN is_delivery_kpi_eligible=1 AND is_late=1 THEN delay_days END) k06,
100.0*SUM(CASE WHEN is_dispatch_on_time=1 THEN 1 ELSE 0 END)/NULLIF(SUM(CASE WHEN is_dispatch_on_time IS NOT NULL THEN 1 ELSE 0 END),0) k07,
AVG(CASE WHEN is_delivery_kpi_eligible=1 THEN estimate_buffer_days END) k08
FROM fact_order_fulfillment f {loc_join} {where}""",params)

reviews=one(f"""SELECT
AVG(CASE WHEN r.is_latest_for_order=1 THEN r.review_score END) k09,
100.0*SUM(CASE WHEN r.review_score<=2 THEN 1 ELSE 0 END)/NULLIF(COUNT(*),0) k10,
AVG(CASE WHEN r.is_latest_for_order=1 AND ds.status_code='ON_TIME' THEN r.review_score END)-
AVG(CASE WHEN r.is_latest_for_order=1 AND ds.status_code='LATE' THEN r.review_score END) k11
FROM fact_review r JOIN fact_order_fulfillment f ON f.order_key=r.order_key
LEFT JOIN dim_delivery_status ds ON ds.delivery_status_key=r.delivery_status_key
{loc_join} {where}""",params)
repeat=one("""SELECT 100.0*SUM(CASE WHEN is_repeat_customer=1 THEN 1 ELSE 0 END)/
NULLIF(SUM(CASE WHEN eligible_order_count>0 THEN 1 ELSE 0 END),0) k12
FROM dim_customer WHERE customer_key<>-1""")["k12"]

if page=="Executive overview":
    st.markdown('<div class="section-title">Business performance at a glance</div>',unsafe_allow_html=True)
    cols=st.columns(4)
    metric(cols[0],"K01 · Gross merchandise value",money(kpis.get("k01_gmv")),"R$ 13,449,529.68")
    metric(cols[1],"K02 · Eligible orders",num(orders,0),"97,910 orders")
    metric(cols[2],"K03 · Average order value",money(aov),"R$ 160.22")
    metric(cols[3],"K04 · On-time delivery",percent(delivery.get("k04")),"93.21%")
    monthly=df(f"""SELECT STRFTIME(f.purchase_ts,'%Y-%m') AS "month",
SUM(CASE WHEN f.is_sales_eligible=1 THEN f.items_value ELSE 0 END) gmv,
100.0*SUM(CASE WHEN f.is_delivery_kpi_eligible=1 AND f.is_on_time=1 THEN 1 ELSE 0 END)/
NULLIF(SUM(CASE WHEN f.is_delivery_kpi_eligible=1 THEN 1 ELSE 0 END),0) on_time_pct
FROM fact_order_fulfillment f {loc_join} {where}
GROUP BY 1 ORDER BY 1""",params)
    status=df(f"""SELECT os.status_label,COUNT(*) orders FROM fact_order_fulfillment f
LEFT JOIN dim_order_status os ON os.order_status_key=f.order_status_key {loc_join} {where}
GROUP BY 1 ORDER BY 2 DESC""",params)
    left,right=st.columns([1.55,1])
    with left:
        st.markdown('<div class="section-title">Monthly sales and delivery trend</div>',unsafe_allow_html=True)
        if not monthly.empty:
            fig=go.Figure()
            fig.add_trace(go.Bar(x=monthly.month,y=monthly.gmv,name="GMV (BRL)",marker_color=BLUE,opacity=.82,yaxis="y"))
            fig.add_trace(go.Scatter(x=monthly.month,y=monthly.on_time_pct,name="On-time delivery (%)",mode="lines+markers",line=dict(color=TEAL,width=3),yaxis="y2"))
            fig.update_layout(title="GMV by purchase month and on-time delivery",yaxis=dict(title="GMV (BRL)",tickprefix="R$ "),yaxis2=dict(title="On-time (%)",overlaying="y",side="right",range=[0,100],ticksuffix="%"),legend=dict(orientation="h",y=1.12,x=0))
            st.plotly_chart(layout(fig,390),use_container_width=True)
        else: st.info("No data for the selected filters.")
    with right:
        st.markdown('<div class="section-title">Order status mix</div>',unsafe_allow_html=True)
        if not status.empty:
            fig=px.bar(status,x="orders",y="status_label",orientation="h",text="orders",color="status_label",color_discrete_sequence=PALETTE)
            fig.update_layout(showlegend=False,yaxis_title="",xaxis_title="Orders");fig.update_traces(textposition="outside")
            st.plotly_chart(layout(fig,390),use_container_width=True)
        else: st.info("No order statuses for the selected filters.")
    st.markdown('<div class="note-card"><b>How to read this page</b><br>GMV is based on eligible item prices (freight excluded). Average order value uses eligible payment value divided by eligible orders. Delivery KPIs use delivered orders with a valid delivery date.</div>',unsafe_allow_html=True)

elif page=="Delivery performance":
    st.markdown('<div class="section-title">Delivery reliability and fulfilment efficiency</div>',unsafe_allow_html=True)
    cols=st.columns(5)
    metric(cols[0],"K04 · On-time delivery",percent(delivery.get("k04")),"93.21%")
    metric(cols[1],"K05 · Average delivery",f"{num(delivery.get('k05'))} days","12.54 days")
    metric(cols[2],"K06 · Average late days",f"{num(delivery.get('k06'))} days","10.62 days")
    metric(cols[3],"K07 · Seller dispatch compliance",percent(delivery.get("k07")),"91.06%")
    metric(cols[4],"K08 · Delivery estimate buffer",f"{num(delivery.get('k08'))} days","11.81 days")
    state=df(f"""SELECT loc.state_code,loc.state_name,
COUNT(DISTINCT CASE WHEN f.is_delivery_kpi_eligible=1 THEN f.order_id END) delivered_orders,
100.0*SUM(CASE WHEN f.is_delivery_kpi_eligible=1 AND f.is_on_time=1 THEN 1 ELSE 0 END)/
NULLIF(SUM(CASE WHEN f.is_delivery_kpi_eligible=1 THEN 1 ELSE 0 END),0) on_time_pct,
AVG(CASE WHEN f.is_delivery_kpi_eligible=1 THEN f.delivery_days END) avg_delivery_days
FROM fact_order_fulfillment f LEFT JOIN dim_location loc ON loc.location_key=f.customer_location_key
{where} GROUP BY 1,2 HAVING delivered_orders>0 ORDER BY delivered_orders DESC""",params)
    causes=df(f"""SELECT f.delay_cause,COUNT(*) late_orders,AVG(f.delay_days) avg_delay_days
FROM fact_order_fulfillment f {loc_join} {where}
AND f.is_delivery_kpi_eligible=1 AND f.is_late=1 AND f.delay_cause IS NOT NULL
GROUP BY 1 ORDER BY 2 DESC""",params)
    sellers=df(f"""SELECT s.seller_id,
COUNT(DISTINCT CASE WHEN si.is_dispatch_on_time IS NOT NULL THEN si.order_id END) eligible_dispatch_orders,
100.0*COUNT(DISTINCT CASE WHEN si.is_dispatch_on_time=1 THEN si.order_id END)/
NULLIF(COUNT(DISTINCT CASE WHEN si.is_dispatch_on_time IS NOT NULL THEN si.order_id END),0) dispatch_compliance_pct
FROM fact_sales_item si JOIN fact_order_fulfillment f ON f.order_key=si.order_key
JOIN dim_seller s ON s.seller_key=si.seller_key {loc_join} {where}
GROUP BY 1 HAVING eligible_dispatch_orders>0 ORDER BY 2 DESC LIMIT 15""",params)
    left,right=st.columns([1.25,1])
    with left:
        st.markdown('<div class="section-title">On-time delivery by customer state</div>',unsafe_allow_html=True)
        if not state.empty:
            fig=px.bar(state.sort_values("on_time_pct"),x="on_time_pct",y="state_code",orientation="h",color="on_time_pct",color_continuous_scale=["#D96B6B","#E6A23C","#159A91"],hover_data={"state_name":True,"delivered_orders":True,"avg_delivery_days":":.2f"})
            fig.update_layout(xaxis_title="On-time delivery (%)",yaxis_title="Customer state",coloraxis_showscale=False);fig.update_xaxes(range=[0,100],ticksuffix="%")
            st.plotly_chart(layout(fig,430),use_container_width=True)
        else: st.info("No delivery records for the selected filters.")
    with right:
        st.markdown('<div class="section-title">Sources of late delivery</div>',unsafe_allow_html=True)
        if not causes.empty:
            fig=px.pie(causes,names="delay_cause",values="late_orders",hole=.58,color="delay_cause",color_discrete_map={"seller":BLUE,"carrier":GOLD,"both":RED})
            fig.update_traces(textposition="inside",textinfo="label+percent");st.plotly_chart(layout(fig,430),use_container_width=True)
        else: st.info("No late-delivery cause records for the selected filters.")
    st.markdown('<div class="section-title">Seller dispatch performance · Top 15 by eligible dispatch orders</div>',unsafe_allow_html=True)
    if not sellers.empty:
        fig=px.bar(sellers,x="dispatch_compliance_pct",y="seller_id",orientation="h",color="dispatch_compliance_pct",color_continuous_scale=["#D96B6B","#E6A23C","#159A91"],hover_data={"eligible_dispatch_orders":True})
        fig.update_layout(xaxis_title="Dispatch compliance (%)",yaxis_title="Seller ID",coloraxis_showscale=False);fig.update_xaxes(range=[0,100],ticksuffix="%")
        st.plotly_chart(layout(fig,470),use_container_width=True)
    else: st.info("No seller dispatch records for the selected filters.")
    st.caption("K07 uses the earliest shipping deadline per order. Orders with the Q18/Q19 timestamp anomalies are excluded from the dispatch-compliance denominator.")

else:
    st.markdown('<div class="section-title">Customer experience and repeat behaviour</div>',unsafe_allow_html=True)
    cols=st.columns(4)
    metric(cols[0],"K09 · Average latest review",f"{num(reviews.get('k09'))} / 5","4.09 / 5")
    metric(cols[1],"K10 · Poor review rate",percent(reviews.get("k10")),"14.63% · all valid reviews")
    metric(cols[2],"K11 · On-time vs late review gap",f"{num(reviews.get('k11'))} stars","2.02 stars")
    metric(cols[3],"K12 · Repeat customer rate",percent(repeat),"3.04% · project-wide")
    distribution=df(f"""SELECT r.review_score,COUNT(*) review_count FROM fact_review r
JOIN fact_order_fulfillment f ON f.order_key=r.order_key {loc_join} {where}
AND r.is_latest_for_order=1 GROUP BY 1 ORDER BY 1""",params)
    by_delivery=df(f"""SELECT ds.status_label,ds.status_code,AVG(r.review_score) avg_review_score,
100.0*SUM(CASE WHEN r.review_score<=2 THEN 1 ELSE 0 END)/NULLIF(COUNT(*),0) poor_review_pct,
COUNT(*) latest_reviews FROM fact_review r JOIN fact_order_fulfillment f ON f.order_key=r.order_key
JOIN dim_delivery_status ds ON ds.delivery_status_key=r.delivery_status_key {loc_join} {where}
AND r.is_latest_for_order=1 GROUP BY 1,2 ORDER BY 3 DESC""",params)
    duration=df(f"""SELECT CASE WHEN f.delivery_days<=7 THEN '0–7 days'
WHEN f.delivery_days<=14 THEN '8–14 days' WHEN f.delivery_days<=21 THEN '15–21 days'
ELSE '22+ days' END delivery_band,AVG(r.review_score) avg_review_score,COUNT(*) latest_reviews
FROM fact_review r JOIN fact_order_fulfillment f ON f.order_key=r.order_key {loc_join} {where}
AND r.is_latest_for_order=1 AND f.is_delivery_kpi_eligible=1
GROUP BY 1 ORDER BY MIN(f.delivery_days)""",params)
    left,right=st.columns([1,1.25])
    with left:
        st.markdown('<div class="section-title">Latest review score distribution</div>',unsafe_allow_html=True)
        if not distribution.empty:
            fig=px.bar(distribution,x="review_score",y="review_count",text="review_count",color="review_score",color_continuous_scale=["#D96B6B","#E6A23C","#159A91"])
            fig.update_layout(xaxis_title="Review score (1–5)",yaxis_title="Latest reviews",coloraxis_showscale=False);fig.update_xaxes(dtick=1);fig.update_traces(textposition="outside")
            st.plotly_chart(layout(fig,360),use_container_width=True)
        else: st.info("No latest reviews for the selected filters.")
    with right:
        st.markdown('<div class="section-title">Review score by delivery outcome</div>',unsafe_allow_html=True)
        if not by_delivery.empty:
            fig=px.bar(by_delivery,x="status_label",y="avg_review_score",color="status_code",text=by_delivery["avg_review_score"].round(2),color_discrete_map={"ON_TIME":TEAL,"LATE":RED,"NOT_DELIVERED":MUTED,"INCONSISTENT":GOLD},hover_data={"latest_reviews":True,"poor_review_pct":":.2f"})
            fig.update_layout(xaxis_title="Delivery status",yaxis_title="Average review score");fig.update_yaxes(range=[0,5.3]);fig.update_traces(textposition="outside")
            st.plotly_chart(layout(fig,360),use_container_width=True)
        else: st.info("No review outcomes for the selected filters.")
    st.markdown('<div class="section-title">Average review score by delivery time</div>',unsafe_allow_html=True)
    if not duration.empty:
        fig=px.bar(duration,x="delivery_band",y="avg_review_score",text=duration["avg_review_score"].round(2),color="avg_review_score",color_continuous_scale=["#D96B6B","#E6A23C","#159A91"],hover_data={"latest_reviews":True})
        fig.update_layout(xaxis_title="Purchase-to-delivery time",yaxis_title="Average latest review score",coloraxis_showscale=False);fig.update_yaxes(range=[0,5.3]);fig.update_traces(textposition="outside")
        st.plotly_chart(layout(fig,340),use_container_width=True)
    else: st.info("No delivered reviews for the selected filters.")
    st.markdown('<div class="note-card"><b>Interpretation note</b><br>K09 and K11 use the latest review per order. K10 uses all valid review rows. K12 is project-wide and does not change with the date or location filters.</div>',unsafe_allow_html=True)

st.divider()
st.caption("GR05 · Olist BI & Big Data Analytics · Source: exported Olist Data Mart Parquet files. Dashboard queries are read-only.")
