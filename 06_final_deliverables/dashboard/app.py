
from __future__ import annotations

from datetime import timedelta
from pathlib import Path

import duckdb
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# ============================================================
# 1. APPLICATION CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Olist | Business Intelligence",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

VERSION = "2.1"

NAVY = "#14243A"
BLUE = "#2878B5"
TEAL = "#159A91"
GOLD = "#E6A23C"
RED = "#D65A5A"
MUTED = "#738197"
BACKGROUND = "#F5F7FA"
WHITE = "#FFFFFF"

PALETTE = [
    BLUE,
    TEAL,
    GOLD,
    RED,
    "#8064A2",
    "#6B8E23",
    "#C47A43",
]

DELIVERY_COLORS = {
    "ON_TIME": TEAL,
    "LATE": RED,
    "NOT_DELIVERED": MUTED,
    "INCONSISTENT": GOLD,
}

REVIEW_COLORS = {
    "1": RED,
    "2": "#E58C79",
    "3": GOLD,
    "4": "#83AD91",
    "5": TEAL,
}

BASELINES = {
    "K01": "R$ 13,449,529.68",
    "K02": "97,910",
    "K03": "R$ 160.22",
    "K04": "93.21%",
    "K05": "12.54 days",
    "K06": "10.62 days",
    "K07": "91.06%",
    "K08": "11.81 days",
    "K09": "4.09 / 5",
    "K10": "14.63%",
    "K11": "2.02 stars",
    "K12": "3.04%",
}

TARGETS = {
    "K03": 165.0,
    "K04": 95.0,
    "K05": 10.0,
    "K06": 7.0,
    "K07": 95.0,
    "K08": (5.0, 8.0),
    "K09": 4.2,
    "K10": 12.0,
    "K12": 5.0,
}


# ============================================================
# 2. DASHBOARD DESIGN SYSTEM
# ============================================================

st.markdown(
    """
    <style>

    .stApp {
        background: #F5F7FA;
        color: #14243A;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1600px;
    }

    section[data-testid="stSidebar"] {
        background: #EDF2F7;
        border-right: 1px solid #DDE5EE;
    }

    .brand {
        font-size: 1.55rem;
        font-weight: 750;
        color: #14243A;
        margin-bottom: 4px;
    }

    .brand-subtitle {
        font-size: 0.82rem;
        color: #738197;
        line-height: 1.5;
    }

    .hero {
        background: linear-gradient(
            110deg,
            #14243A,
            #1E4966,
            #167D7A
        );
        border-radius: 14px;
        padding: 20px 25px;
        margin-bottom: 12px;
        color: white;
    }

    .hero h1 {
        color: white;
        font-size: 1.65rem;
        margin: 0 0 6px;
        padding: 0;
    }

    .hero p {
        color: #DCE8F0;
        font-size: 0.88rem;
        margin: 0;
    }

    .eyebrow {
        font-size: 0.68rem;
        font-weight: 700;
        letter-spacing: 1.6px;
        text-transform: uppercase;
        color: #B8DAD8;
        margin-bottom: 6px;
    }

    .section-title {
        font-size: 1.12rem;
        font-weight: 700;
        color: #14243A;
        margin: 18px 0 5px;
    }

    .section-description {
        color: #738197;
        font-size: 0.82rem;
        margin-bottom: 12px;
    }

    .filter-summary {
        background: #FFFFFF;
        border: 1px solid #E1E7EF;
        border-radius: 9px;
        padding: 10px 14px;
        font-size: 0.82rem;
        color: #52647B;
        margin-bottom: 14px;
    }

    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E1E7EF;
        border-radius: 12px;
        padding: 15px;
        min-height: 180px;
        margin-bottom: 6px;
        box-sizing: border-box;
    }

    .kpi-code {
        font-size: 0.68rem;
        font-weight: 700;
        color: #738197;
        letter-spacing: 0.7px;
    }

    .kpi-label {
        font-size: 0.82rem;
        font-weight: 600;
        color: #52647B;
        min-height: 36px;
        margin-top: 4px;
    }

    .kpi-value {
        font-size: clamp(1.25rem, 2vw, 1.85rem);
        font-weight: 750;
        color: #14243A;
        margin: 5px 0;
        overflow-wrap: anywhere;
        line-height: 1.2;
    }

    .kpi-target {
        font-size: 0.76rem;
        color: #52647B;
        margin-top: 7px;
    }

    .kpi-baseline {
        font-size: 0.70rem;
        color: #738197;
        border-top: 1px solid #EDF1F5;
        padding-top: 8px;
        margin-top: 10px;
    }

    .kpi-gap {
        font-size: 0.76rem;
        font-weight: 650;
        margin-top: 5px;
    }

    .insight-card {
        background: #FFFFFF;
        border: 1px solid #DDE7EE;
        border-left: 4px solid #159A91;
        border-radius: 10px;
        padding: 14px 17px;
        margin: 10px 0 16px;
        color: #33465C;
        font-size: 0.88rem;
        line-height: 1.6;
    }

    .insight-title {
        color: #14243A;
        font-weight: 700;
        margin-bottom: 4px;
    }

    .note-card {
        background: #FFFFFF;
        border: 1px solid #E1E7EF;
        border-radius: 10px;
        padding: 13px 16px;
        color: #52647B;
        font-size: 0.82rem;
        line-height: 1.6;
        margin-top: 10px;
    }

    div[data-testid="stPlotlyChart"] {
        background: #FFFFFF;
        border: 1px solid #E1E7EF;
        border-radius: 12px;
        padding: 8px;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid #E1E7EF;
        border-radius: 10px;
    }

    .footer {
        font-size: 0.75rem;
        color: #738197;
        line-height: 1.6;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 3. DATA CONNECTION
# ============================================================

def find_data_dir():

    options = [
        Path.cwd() / "data",
        Path(__file__).resolve().parents[2] / "data",
    ]

    for path in options:
        if path.is_dir() and (path / "manifest.json").exists():
            return path

    raise FileNotFoundError(
        "Cannot find data/manifest.json. "
        "Check that the data folder is committed to GitHub."
    )


@st.cache_resource
def connect_parquet(data_path):

    connection = duckdb.connect(":memory:")

    names = [
        "fact_order_fulfillment",
        "fact_sales_item",
        "fact_payment",
        "fact_review",
        "dim_location",
        "dim_order_status",
        "dim_delivery_status",
        "dim_seller",
        "dim_customer",
    ]

    for name in names:

        pattern = (
            Path(data_path) / name / "*.parquet"
        ).as_posix()

        pattern = pattern.replace("'", "''")

        connection.execute(
            f"""
            CREATE VIEW {name} AS
            SELECT *
            FROM read_parquet(
                '{pattern}',
                union_by_name=true
            )
            """
        )

    return connection


@st.cache_data(ttl=600, show_spinner=False)
def query_data(data_path, sql, params=()):

    connection = connect_parquet(data_path)

    # A separate cursor avoids sharing query results
    # between concurrent dashboard sessions.
    cursor = connection.cursor()

    try:
        return cursor.execute(sql, params).fetchdf()
    finally:
        cursor.close()


def df(sql, params=()):
    return query_data(str(data_dir), sql, tuple(params))


def one(sql, params=()):

    result = df(sql, params)

    if result.empty:
        return {}

    return result.iloc[0].to_dict()


# ============================================================
# 4. FORMATTING AND DESIGN HELPERS
# ============================================================

def valid(value):
    return value is not None and not pd.isna(value)


def money(value):

    if not valid(value):
        return "—"

    return f"R$ {float(value):,.2f}"


def compact_money(value):

    if not valid(value):
        return "—"

    value = float(value)

    if abs(value) >= 1_000_000:
        return f"R$ {value / 1_000_000:,.2f}M"

    if abs(value) >= 1_000:
        return f"R$ {value / 1_000:,.1f}K"

    return money(value)


def num(value, decimals=2):

    if not valid(value):
        return "—"

    return f"{float(value):,.{decimals}f}"


def percent(value):

    if not valid(value):
        return "—"

    return f"{float(value):.2f}%"


def with_unit(value, unit, decimals=2):

    if not valid(value):
        return "—"

    return f"{float(value):,.{decimals}f} {unit}"


def section(title, description=None):

    st.markdown(
        f'<div class="section-title">{title}</div>',
        unsafe_allow_html=True,
    )

    if description:
        st.markdown(
            f'<div class="section-description">'
            f'{description}</div>',
            unsafe_allow_html=True,
        )


def insight(title, message):

    st.markdown(
        f"""
        <div class="insight-card">
            <div class="insight-title">{title}</div>
            {message}
        </div>
        """,
        unsafe_allow_html=True,
    )


def note(message):

    st.markdown(
        f'<div class="note-card">{message}</div>',
        unsafe_allow_html=True,
    )


def kpi_card(
    column,
    code,
    label,
    display_value,
    actual=None,
    target=None,
    direction="higher",
    unit="",
    target_label=None,
    baseline=None,
):

    color = MUTED
    gap_text = "Reference KPI"

    if target is not None and valid(actual):

        actual = float(actual)

        if isinstance(target, tuple):

            lower, upper = target

            if lower <= actual <= upper:
                color = TEAL
                gap_text = "Within target range"

            elif actual > upper:
                color = RED
                gap_text = (
                    f"{actual - upper:.2f} "
                    f"{unit} above target"
                )

            else:
                color = RED
                gap_text = (
                    f"{lower - actual:.2f} "
                    f"{unit} below target"
                )

        else:

            difference = actual - float(target)

            achieved = (
                difference >= 0
                if direction == "higher"
                else difference <= 0
            )

            color = TEAL if achieved else RED

            if abs(difference) < 0.000001:
                gap_text = "Target met"

            elif achieved:
                gap_text = (
                    f"Target met · "
                    f"{abs(difference):.2f} {unit}"
                )

            elif direction == "higher":
                gap_text = (
                    f"{abs(difference):.2f} "
                    f"{unit} below target"
                )

            else:
                gap_text = (
                    f"{abs(difference):.2f} "
                    f"{unit} above target"
                )

    elif not valid(actual) and target is not None:
        gap_text = "No eligible data"

    elif code == "K11":
        gap_text = "Monitor review difference"

    elif code in ("K01", "K02"):
        gap_text = "Growth target requires YoY comparison"

    target_html = ""

    if target_label:
        target_html = (
            f'<div class="kpi-target">'
            f'Target: {target_label}</div>'
        )

    baseline = baseline or BASELINES.get(code, "—")

    column.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-code">{code}</div>
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{display_value}</div>
            {target_html}
            <div class="kpi-gap" style="color:{color}">
                {gap_text}
            </div>
            <div class="kpi-baseline">
                Project baseline: {baseline}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def chart_layout(fig, height=360):

    fig.update_layout(
        height=height,
        autosize=True,
        margin=dict(l=20, r=25, t=35, b=35),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=WHITE,
        font=dict(
            family="Arial",
            color=NAVY,
            size=12,
        ),
        title_font=dict(
            size=14,
            color=NAVY,
        ),
        legend_title_text="",
        hoverlabel=dict(
            bgcolor=WHITE,
            font_color=NAVY,
        ),
        separators=".,",
    )

    fig.update_xaxes(
        showgrid=False,
        linecolor="#E1E7EF",
        automargin=True,
    )

    fig.update_yaxes(
        gridcolor="#EDF1F5",
        zeroline=False,
        automargin=True,
    )

    return fig


def show_chart(fig, height=360):

    st.plotly_chart(
        chart_layout(fig, height),
        use_container_width=True,
        config={
            "displaylogo": False,
            "scrollZoom": False,
            "modeBarButtonsToRemove": [
                "lasso2d",
                "select2d",
            ],
        },
    )


def performance_colors(values, target):

    return [
        TEAL if valid(value) and value >= target else RED
        for value in values
    ]


def add_target_line(fig, target, axis="y"):

    settings = dict(
        line_dash="dash",
        line_color=MUTED,
        line_width=1.5,
        annotation_text=f"Target {target:g}%",
        annotation_font_color=MUTED,
    )

    if axis == "x":
        fig.add_vline(x=target, **settings)
    else:
        fig.add_hline(y=target, **settings)


# ============================================================
# 5. LOAD DATA AND SIDEBAR FILTERS
# ============================================================

try:

    data_dir = find_data_dir()

    connect_parquet(str(data_dir))

except Exception as exc:

    st.error(f"Could not load the dashboard data: {exc}")

    st.info(
        "Check that data/manifest.json and all nine "
        "Parquet table folders exist."
    )

    st.stop()


bounds = one(
    """
    SELECT
        MIN(CAST(purchase_ts AS DATE)) AS min_date,
        MAX(CAST(purchase_ts AS DATE)) AS max_date
    FROM fact_order_fulfillment
    """
)

if not valid(bounds.get("min_date")):
    st.error("No valid purchase dates were found.")
    st.stop()

min_date = pd.Timestamp(bounds["min_date"]).date()
max_date = pd.Timestamp(bounds["max_date"]).date()


def reset_filters():

    st.session_state["purchase_dates"] = (
        min_date,
        max_date,
    )

    st.session_state["customer_region"] = "All regions"
    st.session_state["customer_states"] = []


def reset_states():
    st.session_state["customer_states"] = []


st.sidebar.markdown(
    """
    <div class="brand">📦 Olist Analytics</div>
    <div class="brand-subtitle">
        Business Intelligence<br>
        Delivery · Customer Experience · Sales
    </div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.divider()

st.sidebar.markdown("**Dashboard navigation**")

page = st.sidebar.radio(
    "Select dashboard page",
    [
        "Executive overview",
        "Delivery performance",
        "Customer satisfaction",
    ],
    label_visibility="collapsed",
)

st.sidebar.divider()

st.sidebar.markdown("**Report filters**")

dates = st.sidebar.date_input(
    "Purchase date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
    key="purchase_dates",
)

if isinstance(dates, (tuple, list)):

    if len(dates) != 2:

        st.info(
            "Please select both the start date "
            "and the end date."
        )

        st.stop()

    start_date, end_date = dates

else:
    start_date = end_date = dates


regions = df(
    """
    SELECT DISTINCT l.region_name
    FROM fact_order_fulfillment f
    JOIN dim_location l
        ON l.location_key = f.customer_location_key
    WHERE f.customer_location_key <> -1
    ORDER BY l.region_name
    """
)["region_name"].dropna().tolist()


region = st.sidebar.selectbox(
    "Customer region",
    ["All regions"] + regions,
    key="customer_region",
    on_change=reset_states,
)

state_sql = """
    SELECT DISTINCT l.state_code
    FROM fact_order_fulfillment f
    JOIN dim_location l
        ON l.location_key = f.customer_location_key
    WHERE f.customer_location_key <> -1
"""

state_args = ()

if region != "All regions":

    state_sql += " AND l.region_name = ?"
    state_args = (region,)

state_sql += " ORDER BY l.state_code"

states = df(
    state_sql,
    state_args,
)["state_code"].dropna().tolist()

selected_states = st.sidebar.multiselect(
    "Customer state(s)",
    states,
    default=[],
    key="customer_states",
)

st.sidebar.button(
    "Reset filters",
    on_click=reset_filters,
    use_container_width=True,
)

st.sidebar.caption(
    "Filters apply to purchase date and customer location. "
    "K12 remains project-wide."
)

st.sidebar.divider()

st.sidebar.caption(
    "GR05 · BI & Big Data Analytics"
)

st.sidebar.caption(
    f"Dashboard version {VERSION}"
)


# ============================================================
# 6. ANALYSIS SCOPE
# ============================================================

def scope(start, end, selected_region, state_list):

    parts = [
        "f.purchase_ts >= ?",
        "f.purchase_ts < ?",
    ]

    args = [
        start,
        end + timedelta(days=1),
    ]

    if selected_region != "All regions":

        parts.append("loc.region_name = ?")
        args.append(selected_region)

    if state_list:

        placeholders = ",".join(
            ["?"] * len(state_list)
        )

        parts.append(
            f"loc.state_code IN ({placeholders})"
        )

        args.extend(state_list)

    return (
        "WHERE " + " AND ".join(parts),
        tuple(args),
    )


where, params = scope(
    start_date,
    end_date,
    region,
    selected_states,
)

loc_join = """
    LEFT JOIN dim_location loc
        ON loc.location_key = f.customer_location_key
"""


# ============================================================
# 7. SHARED DASHBOARD HEADER
# ============================================================

st.markdown(
    """
    <div class="hero">
        <div class="eyebrow">
            Business Intelligence · GR05
        </div>
        <h1>Olist: From Order to Review</h1>
        <p>
            How is delivery performance associated with
            customer satisfaction and sales outcomes?
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

state_label = (
    ", ".join(selected_states)
    if selected_states
    else "All states"
)

st.markdown(
    f"""
    <div class="filter-summary">
        <b>Purchase period:</b>
        {start_date:%d %b %Y} – {end_date:%d %b %Y}
        &nbsp; | &nbsp;
        <b>Region:</b> {region}
        &nbsp; | &nbsp;
        <b>States:</b> {state_label}
    </div>
    """,
    unsafe_allow_html=True,
)

population = one(
    f"""
    SELECT
        COUNT(DISTINCT f.order_id) AS scoped_orders,
        COUNT(
            DISTINCT CASE
                WHEN f.is_delivery_kpi_eligible = 1
                THEN f.order_id
            END
        ) AS delivered_orders
    FROM fact_order_fulfillment f
    {loc_join}
    {where}
    """,
    params,
)

scoped_count = int(
    population.get("scoped_orders") or 0
)

delivered_count = int(
    population.get("delivered_orders") or 0
)

st.caption(
    f"Selected population: {scoped_count:,} orders · "
    f"{delivered_count:,} delivery-eligible orders"
)

if scoped_count == 0:

    st.warning(
        "No orders match the selected filters. "
        "Please change or reset the filters."
    )

    st.stop()


# ============================================================
# 8. KPI QUERY FUNCTIONS
# ============================================================

def get_sales_kpis():

    result = one(
        f"""
        SELECT

        (
            SELECT SUM(si.item_price)
            FROM fact_sales_item si
            JOIN fact_order_fulfillment f
                ON f.order_key = si.order_key
            {loc_join}
            {where}
            AND si.is_sales_eligible = 1
        ) AS k01_gmv,

        (
            SELECT COUNT(DISTINCT f.order_id)
            FROM fact_order_fulfillment f
            {loc_join}
            {where}
            AND f.is_sales_eligible = 1
        ) AS k02_orders,

        (
            SELECT SUM(p.payment_value)
            FROM fact_payment p
            JOIN fact_order_fulfillment f
                ON f.order_key = p.order_key
            {loc_join}
            {where}
            AND p.is_sales_eligible = 1
        ) AS payment_value
        """,
        params * 3,
    )

    orders = int(result.get("k02_orders") or 0)

    payment_value = result.get("payment_value")

    result["k03_aov"] = (
        float(payment_value) / orders
        if orders and valid(payment_value)
        else None
    )

    return result


def get_delivery_kpis():

    return one(
        f"""
        SELECT

            100.0 * SUM(
                CASE
                    WHEN is_delivery_kpi_eligible = 1
                    AND is_on_time = 1
                    THEN 1 ELSE 0
                END
            ) / NULLIF(
                SUM(
                    CASE
                        WHEN is_delivery_kpi_eligible = 1
                        THEN 1 ELSE 0
                    END
                ), 0
            ) AS k04,

            AVG(
                CASE
                    WHEN is_delivery_kpi_eligible = 1
                    THEN delivery_days
                END
            ) AS k05,

            AVG(
                CASE
                    WHEN is_delivery_kpi_eligible = 1
                    AND is_late = 1
                    THEN delay_days
                END
            ) AS k06,

            100.0 * SUM(
                CASE
                    WHEN is_dispatch_on_time = 1
                    THEN 1 ELSE 0
                END
            ) / NULLIF(
                SUM(
                    CASE
                        WHEN is_dispatch_on_time IS NOT NULL
                        THEN 1 ELSE 0
                    END
                ), 0
            ) AS k07,

            AVG(
                CASE
                    WHEN is_delivery_kpi_eligible = 1
                    THEN estimate_buffer_days
                END
            ) AS k08

        FROM fact_order_fulfillment f
        {loc_join}
        {where}
        """,
        params,
    )


def get_review_kpis():

    return one(
        f"""
        SELECT

            AVG(
                CASE
                    WHEN r.is_latest_for_order = 1
                    THEN r.review_score
                END
            ) AS k09,

            100.0 * SUM(
                CASE
                    WHEN r.review_score <= 2
                    THEN 1 ELSE 0
                END
            ) / NULLIF(COUNT(*), 0) AS k10,

            AVG(
                CASE
                    WHEN r.is_latest_for_order = 1
                    AND ds.status_code = 'ON_TIME'
                    THEN r.review_score
                END
            )
            -
            AVG(
                CASE
                    WHEN r.is_latest_for_order = 1
                    AND ds.status_code = 'LATE'
                    THEN r.review_score
                END
            ) AS k11

        FROM fact_review r

        JOIN fact_order_fulfillment f
            ON f.order_key = r.order_key

        LEFT JOIN dim_delivery_status ds
            ON ds.delivery_status_key = r.delivery_status_key

        {loc_join}
        {where}
        """,
        params,
    )


def get_repeat_customer_rate():

    result = one(
        """
        SELECT

            100.0 * SUM(
                CASE
                    WHEN is_repeat_customer = 1
                    THEN 1 ELSE 0
                END
            ) / NULLIF(
                SUM(
                    CASE
                        WHEN eligible_order_count > 0
                        THEN 1 ELSE 0
                    END
                ), 0
            ) AS k12

        FROM dim_customer
        WHERE customer_key <> -1
        """
    )

    return result.get("k12")


# ============================================================
# 9. PAGE 1 — EXECUTIVE OVERVIEW
# ============================================================

if page == "Executive overview":

    sales = get_sales_kpis()
    delivery = get_delivery_kpis()

    section(
        "Executive overview",
        "Business performance, sales outcomes "
        "and delivery reliability.",
    )

    cols = st.columns(4)

    kpi_card(
        cols[0],
        "K01",
        "Gross merchandise value",
        compact_money(sales.get("k01_gmv")),
        actual=sales.get("k01_gmv"),
        target_label="+10% YoY",
    )

    kpi_card(
        cols[1],
        "K02",
        "Eligible orders",
        num(sales.get("k02_orders"), 0),
        actual=sales.get("k02_orders"),
        target_label="+10% YoY",
    )

    kpi_card(
        cols[2],
        "K03",
        "Average order value",
        money(sales.get("k03_aov")),
        actual=sales.get("k03_aov"),
        target=TARGETS["K03"],
        unit="BRL",
        target_label="≥ R$ 165",
    )

    kpi_card(
        cols[3],
        "K04",
        "On-time delivery",
        percent(delivery.get("k04")),
        actual=delivery.get("k04"),
        target=TARGETS["K04"],
        unit="pp",
        target_label="≥ 95%",
    )

    on_time = delivery.get("k04")

    if valid(on_time):

        difference = float(on_time) - TARGETS["K04"]

        if difference >= 0:

            insight(
                "Delivery performance",
                f"On-time delivery is "
                f"<b>{on_time:.2f}%</b>, meeting the "
                f"team-proposed target of 95%.",
            )

        else:

            insight(
                "Delivery improvement opportunity",
                f"On-time delivery is "
                f"<b>{on_time:.2f}%</b>, which is "
                f"<b>{abs(difference):.2f} percentage "
                f"points</b> below the proposed target.",
            )

    monthly = df(
        f"""
        SELECT
            STRFTIME(f.purchase_ts, '%Y-%m') AS month,

            SUM(
                CASE
                    WHEN f.is_sales_eligible = 1
                    THEN f.items_value
                    ELSE 0
                END
            ) AS gmv,

            100.0 * SUM(
                CASE
                    WHEN f.is_delivery_kpi_eligible = 1
                    AND f.is_on_time = 1
                    THEN 1 ELSE 0
                END
            ) / NULLIF(
                SUM(
                    CASE
                        WHEN f.is_delivery_kpi_eligible = 1
                        THEN 1 ELSE 0
                    END
                ), 0
            ) AS on_time_pct

        FROM fact_order_fulfillment f
        {loc_join}
        {where}
        GROUP BY 1
        ORDER BY 1
        """,
        params,
    )

    status = df(
        f"""
        SELECT
            os.status_label,
            COUNT(*) AS orders

        FROM fact_order_fulfillment f

        LEFT JOIN dim_order_status os
            ON os.order_status_key = f.order_status_key

        {loc_join}
        {where}

        GROUP BY 1
        ORDER BY 2 DESC
        """,
        params,
    )

    left, right = st.columns([1.5, 1])

    with left:

        section(
            "Monthly sales trend",
            "Eligible item sales, excluding freight.",
        )

        if not monthly.empty:

            fig = go.Figure()

            fig.add_trace(
                go.Bar(
                    x=monthly["month"],
                    y=monthly["gmv"],
                    marker_color=BLUE,
                    name="GMV",
                    hovertemplate=(
                        "%{x}<br>"
                        "GMV: R$ %{y:,.2f}"
                        "<extra></extra>"
                    ),
                )
            )

            fig.update_layout(
                xaxis_title="Purchase month",
                yaxis_title="GMV (BRL)",
                showlegend=False,
            )

            fig.update_yaxes(
                tickprefix="R$ ",
                rangemode="tozero",
            )

            fig.update_xaxes(tickangle=-45)

            show_chart(fig, 340)

        else:
            st.info("No monthly sales data.")

    with right:

        section(
            "Order status mix",
            "All orders within the selected scope.",
        )

        if not status.empty:

            status["status_label"] = (
                status["status_label"].fillna("Unknown")
            )

            fig = px.bar(
                status.sort_values("orders"),
                x="orders",
                y="status_label",
                orientation="h",
                text="orders",
            )

            fig.update_traces(
                marker_color=BLUE,
                texttemplate="%{x:,}",
                textposition="outside",
                cliponaxis=False,
            )

            fig.update_layout(
                showlegend=False,
                xaxis_title="Orders",
                yaxis_title="",
            )

            fig.update_xaxes(
                range=[0, status["orders"].max() * 1.2]
            )

            show_chart(fig, 340)

        else:
            st.info("No order status data.")

    section(
        "Monthly delivery reliability",
        "On-time delivery compared with the "
        "team-proposed 95% target.",
    )

    if not monthly.empty:

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=monthly["month"],
                y=monthly["on_time_pct"],
                mode="lines+markers",
                line=dict(color=TEAL, width=3),
                marker=dict(
                    size=8,
                    color=performance_colors(
                        monthly["on_time_pct"],
                        TARGETS["K04"],
                    ),
                ),
                hovertemplate=(
                    "%{x}<br>"
                    "On-time delivery: %{y:.2f}%"
                    "<extra></extra>"
                ),
                name="On-time delivery",
            )
        )

        add_target_line(
            fig,
            TARGETS["K04"],
        )

        fig.update_layout(
            xaxis_title="Purchase month",
            yaxis_title="On-time delivery",
            showlegend=False,
        )

        fig.update_yaxes(
            range=[0, 105],
            ticksuffix="%",
        )

        show_chart(fig, 320)

        valid_months = monthly.dropna(
            subset=["on_time_pct"]
        )

        if not valid_months.empty:

            lowest = valid_months.loc[
                valid_months["on_time_pct"].idxmin()
            ]

            highest = valid_months.loc[
                valid_months["on_time_pct"].idxmax()
            ]

            insight(
                "Monthly performance variation",
                f"The lowest on-time delivery rate was "
                f"<b>{lowest['on_time_pct']:.2f}%</b> "
                f"in {lowest['month']}. "
                f"The highest was "
                f"<b>{highest['on_time_pct']:.2f}%</b> "
                f"in {highest['month']}. "
                f"Partial months may be affected by "
                f"the selected date range.",
            )

    # --------------------------------------------------------
    # Sales outcomes by delivery performance
    # Payments are aggregated to order level before analysis.
    # --------------------------------------------------------

    section(
        "Delivery performance and sales outcomes",
        "Compare payment-based order value "
        "between on-time and late orders.",
    )

    sales_by_delivery = df(
        f"""
        WITH payment_by_order AS (

            SELECT
                order_key,
                SUM(payment_value) AS order_value

            FROM fact_payment

            WHERE is_sales_eligible = 1

            GROUP BY order_key
        )

        SELECT

            CASE
                WHEN f.is_on_time = 1 THEN 'On time'
                WHEN f.is_late = 1 THEN 'Late'
            END AS delivery_outcome,

            COUNT(*) AS orders,

            AVG(p.order_value) AS avg_order_value,

            MEDIAN(p.order_value) AS median_order_value

        FROM fact_order_fulfillment f

        JOIN payment_by_order p
            ON p.order_key = f.order_key

        {loc_join}
        {where}

        AND f.is_delivery_kpi_eligible = 1
        AND f.is_sales_eligible = 1
        AND (
            f.is_on_time = 1
            OR f.is_late = 1
        )

        GROUP BY 1
        ORDER BY 1
        """,
        params,
    )

    if not sales_by_delivery.empty:

        left, right = st.columns(2)

        with left:

            fig = px.bar(
                sales_by_delivery,
                x="delivery_outcome",
                y="avg_order_value",
                color="delivery_outcome",
                color_discrete_map={
                    "On time": TEAL,
                    "Late": RED,
                },
                text="avg_order_value",
                category_orders={
                    "delivery_outcome": [
                        "On time",
                        "Late",
                    ]
                },
                hover_data={"orders": ":,"},
            )

            fig.update_traces(
                texttemplate="R$ %{y:,.2f}",
                textposition="outside",
                cliponaxis=False,
            )

            fig.update_layout(
                title="Average order value",
                xaxis_title="",
                yaxis_title="Payment value (BRL)",
                showlegend=False,
            )

            fig.update_yaxes(
                range=[
                    0,
                    max(
                        1,
                        sales_by_delivery[
                            "avg_order_value"
                        ].max() * 1.25,
                    ),
                ]
            )

            show_chart(fig, 300)

        with right:

            fig = px.bar(
                sales_by_delivery,
                x="delivery_outcome",
                y="median_order_value",
                color="delivery_outcome",
                color_discrete_map={
                    "On time": TEAL,
                    "Late": RED,
                },
                text="median_order_value",
                category_orders={
                    "delivery_outcome": [
                        "On time",
                        "Late",
                    ]
                },
                hover_data={"orders": ":,"},
            )

            fig.update_traces(
                texttemplate="R$ %{y:,.2f}",
                textposition="outside",
                cliponaxis=False,
            )

            fig.update_layout(
                title="Median order value",
                xaxis_title="",
                yaxis_title="Payment value (BRL)",
                showlegend=False,
            )

            fig.update_yaxes(
                range=[
                    0,
                    max(
                        1,
                        sales_by_delivery[
                            "median_order_value"
                        ].max() * 1.25,
                    ),
                ]
            )

            show_chart(fig, 300)

        comparison = sales_by_delivery.set_index(
            "delivery_outcome"
        )

        if {"On time", "Late"}.issubset(comparison.index):

            on_time_aov = comparison.loc[
                "On time", "avg_order_value"
            ]

            late_aov = comparison.loc[
                "Late", "avg_order_value"
            ]

            if valid(on_time_aov) and valid(late_aov):

                difference = late_aov - on_time_aov

                direction = (
                    "higher"
                    if difference >= 0
                    else "lower"
                )

                insight(
                    "Sales outcome comparison",
                    f"Late orders have an average payment "
                    f"value of <b>{money(late_aov)}</b>, "
                    f"which is {money(abs(difference))} "
                    f"{direction} than on-time orders. "
                    f"This is an observed association, "
                    f"not evidence of causation.",
                )

    else:
        st.info(
            "No eligible payment records are available "
            "for this delivery comparison."
        )

    with st.expander("KPI definitions and interpretation"):

        st.markdown(
            """
            - **K01:** Eligible item prices, excluding freight.
            - **K02:** Distinct sales-eligible orders.
            - **K03:** Eligible payment value divided by
              eligible order count.
            - **K04:** On-time delivery among delivery-eligible
              orders.

            GMV and payment-based order value measure
            different aspects of sales.

            The sales comparison includes delivery-eligible
            orders with eligible payment records.

            Growth targets for K01 and K02 require comparable
            year-over-year periods and are not evaluated
            against the full-period baseline.
            """
        )


# ============================================================
# 10. PAGE 2 — DELIVERY PERFORMANCE
# ============================================================

elif page == "Delivery performance":

    delivery = get_delivery_kpis()

    section(
        "Delivery performance",
        "Delivery reliability, fulfilment efficiency "
        "and operational improvement opportunities.",
    )

    cols = st.columns(5)

    kpi_card(
        cols[0],
        "K04",
        "On-time delivery",
        percent(delivery.get("k04")),
        actual=delivery.get("k04"),
        target=TARGETS["K04"],
        unit="pp",
        target_label="≥ 95%",
    )

    kpi_card(
        cols[1],
        "K05",
        "Average delivery time",
        with_unit(delivery.get("k05"), "days"),
        actual=delivery.get("k05"),
        target=TARGETS["K05"],
        direction="lower",
        unit="days",
        target_label="≤ 10 days",
    )

    kpi_card(
        cols[2],
        "K06",
        "Average delay of late orders",
        with_unit(delivery.get("k06"), "days"),
        actual=delivery.get("k06"),
        target=TARGETS["K06"],
        direction="lower",
        unit="days",
        target_label="≤ 7 days",
    )

    kpi_card(
        cols[3],
        "K07",
        "Seller dispatch compliance",
        percent(delivery.get("k07")),
        actual=delivery.get("k07"),
        target=TARGETS["K07"],
        unit="pp",
        target_label="≥ 95%",
    )

    kpi_card(
        cols[4],
        "K08",
        "Delivery estimate buffer",
        with_unit(delivery.get("k08"), "days"),
        actual=delivery.get("k08"),
        target=TARGETS["K08"],
        unit="days",
        target_label="5–8 days",
    )

    delivery_days = delivery.get("k05")
    late_days = delivery.get("k06")

    if valid(delivery_days):

        message = (
            f"Orders take an average of "
            f"<b>{delivery_days:.2f} days</b> "
            f"from purchase to delivery."
        )

        if valid(late_days):

            message += (
                f" Late orders arrive an average of "
                f"<b>{late_days:.2f} days</b> "
                f"after the estimated delivery date."
            )

        insight(
            "Fulfilment performance",
            message,
        )

    state = df(
        f"""
        SELECT

            loc.state_code,
            loc.state_name,

            COUNT(
                DISTINCT CASE
                    WHEN f.is_delivery_kpi_eligible = 1
                    THEN f.order_id
                END
            ) AS delivered_orders,

            100.0 * SUM(
                CASE
                    WHEN f.is_delivery_kpi_eligible = 1
                    AND f.is_on_time = 1
                    THEN 1 ELSE 0
                END
            ) / NULLIF(
                SUM(
                    CASE
                        WHEN f.is_delivery_kpi_eligible = 1
                        THEN 1 ELSE 0
                    END
                ), 0
            ) AS on_time_pct,

            AVG(
                CASE
                    WHEN f.is_delivery_kpi_eligible = 1
                    THEN f.delivery_days
                END
            ) AS avg_delivery_days

        FROM fact_order_fulfillment f
        {loc_join}
        {where}

        GROUP BY 1, 2

        HAVING delivered_orders > 0

        ORDER BY delivered_orders DESC
        """,
        params,
    )

    causes = df(
        f"""
        SELECT

            COALESCE(
                CAST(f.delay_cause AS VARCHAR),
                'Unknown'
            ) AS delay_cause,

            COUNT(*) AS late_orders,

            AVG(f.delay_days) AS avg_delay_days

        FROM fact_order_fulfillment f
        {loc_join}
        {where}

        AND f.is_delivery_kpi_eligible = 1
        AND f.is_late = 1

        GROUP BY 1
        ORDER BY 2 DESC
        """,
        params,
    )

    left, right = st.columns([1.4, 1])

    with left:

        section(
            "On-time delivery by customer state",
            "Compare delivery reliability "
            "against the 95% target.",
        )

        if not state.empty:

            minimum_orders = st.selectbox(
                "Minimum delivered orders per state",
                [1, 25, 50, 100, 500],
                index=0,
                key="state_min_orders",
            )

            state_view = state[
                state["delivered_orders"] >= minimum_orders
            ].copy()

            state_view["state_code"] = (
                state_view["state_code"].fillna("Unknown")
            )

            state_view = state_view.sort_values(
                "on_time_pct",
                ascending=False,
            )

            if not state_view.empty:

                fig = go.Figure()

                fig.add_trace(
                    go.Bar(
                        x=state_view["on_time_pct"],
                        y=state_view["state_code"],
                        orientation="h",
                        marker_color=performance_colors(
                            state_view["on_time_pct"],
                            TARGETS["K04"],
                        ),
                        customdata=state_view[
                            [
                                "state_name",
                                "delivered_orders",
                                "avg_delivery_days",
                            ]
                        ].to_numpy(),
                        hovertemplate=(
                            "%{customdata[0]}<br>"
                            "On time: %{x:.2f}%<br>"
                            "Delivered orders: "
                            "%{customdata[1]:,}<br>"
                            "Average delivery: "
                            "%{customdata[2]:.2f} days"
                            "<extra></extra>"
                        ),
                    )
                )

                add_target_line(
                    fig,
                    TARGETS["K04"],
                    axis="x",
                )

                fig.update_layout(
                    xaxis_title="On-time delivery",
                    yaxis_title="Customer state",
                    showlegend=False,
                )

                fig.update_xaxes(
                    range=[0, 105],
                    ticksuffix="%",
                )

                show_chart(
                    fig,
                    max(400, len(state_view) * 21 + 70),
                )

            else:

                st.info(
                    "No states meet the minimum "
                    "order threshold."
                )

        else:
            st.info("No eligible state delivery data.")

    with right:

        section(
            "Late-delivery attribution",
            "Recorded seller and carrier "
            "delay classifications.",
        )

        if not causes.empty:

            causes["cause_label"] = (
                causes["delay_cause"]
                .astype(str)
                .str.strip()
                .str.lower()
                .map(
                    {
                        "seller": "Seller",
                        "carrier": "Carrier",
                        "both": "Seller and carrier",
                        "unknown": "Unknown",
                    }
                )
                .fillna(causes["delay_cause"])
            )

            total_late = int(
                causes["late_orders"].sum()
            )

            
            cause_colors = {
                "Seller": BLUE,
                "Carrier": GOLD,
                "Seller and carrier": RED,
                "Unknown": MUTED,
            }

            fig = go.Figure(
                data=[
                    go.Pie(
                        labels=causes["cause_label"],
                        values=causes["late_orders"],
                        hole=0.65,
                        marker=dict(
                            colors=[
                                cause_colors.get(label, MUTED)
                                for label in causes["cause_label"]
                            ]
                        ),
                        customdata=causes[
                            ["avg_delay_days"]
                        ].to_numpy(),
                        hovertemplate=(
                            "%{label}<br>"
                            "Late orders: %{value:,}<br>"
                            "Share: %{percent}<br>"
                            "Average delay: "
                            "%{customdata[0]:.2f} days"
                            "<extra></extra>"
                        ),
                    )
                ]
            )


            fig.update_traces(
                textinfo="percent",
                textposition="inside",
                sort=False,
            )

            fig.add_annotation(
                text=(
                    f"<b>{total_late:,}</b>"
                    "<br>Late orders"
                ),
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(
                    size=16,
                    color=NAVY,
                ),
            )

            fig.update_layout(
                legend=dict(
                    orientation="h",
                    y=-0.12,
                    x=0,
                )
            )

            show_chart(fig, 350)

            largest = causes.loc[
                causes["late_orders"].idxmax()
            ]

            share = (
                largest["late_orders"] / total_late * 100
                if total_late
                else 0
            )

            insight(
                "Largest recorded delay category",
                f"<b>{largest['cause_label']}</b> "
                f"accounts for <b>{share:.1f}%</b> "
                f"of late orders in the selected scope.",
            )

        else:
            st.info("No late orders in the selected scope.")

    # --------------------------------------------------------
    # Seller dispatch performance
    # --------------------------------------------------------

    section(
        "Seller dispatch performance",
        "Top 15 sellers by eligible dispatch order volume.",
    )

    sellers = df(
        f"""
        SELECT

            s.seller_id,

            COUNT(
                DISTINCT CASE
                    WHEN si.is_dispatch_on_time IS NOT NULL
                    THEN si.order_id
                END
            ) AS eligible_dispatch_orders,

            100.0 * COUNT(
                DISTINCT CASE
                    WHEN si.is_dispatch_on_time = 1
                    THEN si.order_id
                END
            ) / NULLIF(
                COUNT(
                    DISTINCT CASE
                        WHEN si.is_dispatch_on_time IS NOT NULL
                        THEN si.order_id
                    END
                ), 0
            ) AS dispatch_compliance_pct

        FROM fact_sales_item si

        JOIN fact_order_fulfillment f
            ON f.order_key = si.order_key

        JOIN dim_seller s
            ON s.seller_key = si.seller_key

        {loc_join}
        {where}

        GROUP BY 1

        HAVING eligible_dispatch_orders > 0

        ORDER BY 2 DESC

        LIMIT 15
        """,
        params,
    )

    if not sellers.empty:

        sellers["seller_short"] = (
            sellers["seller_id"]
            .astype(str)
            .str.slice(0, 10)
            + "…"
        )

        seller_view = sellers.sort_values(
            "dispatch_compliance_pct",
            ascending=False,
        )

        fig = go.Figure()

        fig.add_trace(
            go.Bar(
                x=seller_view["dispatch_compliance_pct"],
                y=seller_view["seller_short"],
                orientation="h",
                marker_color=performance_colors(
                    seller_view["dispatch_compliance_pct"],
                    TARGETS["K07"],
                ),
                customdata=seller_view[
                    [
                        "seller_id",
                        "eligible_dispatch_orders",
                    ]
                ].to_numpy(),
                hovertemplate=(
                    "Seller: %{customdata[0]}<br>"
                    "Compliance: %{x:.2f}%<br>"
                    "Eligible orders: %{customdata[1]:,}"
                    "<extra></extra>"
                ),
            )
        )

        add_target_line(
            fig,
            TARGETS["K07"],
            axis="x",
        )

        fig.update_layout(
            xaxis_title="Dispatch compliance",
            yaxis_title="Seller ID",
            showlegend=False,
        )

        fig.update_xaxes(
            range=[0, 105],
            ticksuffix="%",
        )

        show_chart(fig, 450)

        below_target = int(
            (
                sellers["dispatch_compliance_pct"]
                < TARGETS["K07"]
            ).sum()
        )

        insight(
            "Seller improvement opportunity",
            f"<b>{below_target} of {len(sellers)}</b> "
            f"high-volume sellers are below the "
            f"proposed 95% dispatch compliance target.",
        )

        with st.expander("View detailed seller results"):

            st.dataframe(
                sellers[
                    [
                        "seller_id",
                        "eligible_dispatch_orders",
                        "dispatch_compliance_pct",
                    ]
                ].rename(
                    columns={
                        "seller_id": "Seller ID",
                        "eligible_dispatch_orders":
                            "Eligible dispatch orders",
                        "dispatch_compliance_pct":
                            "Dispatch compliance (%)",
                    }
                ).round(2),
                hide_index=True,
                use_container_width=True,
            )

    else:
        st.info("No eligible seller dispatch records.")

    # --------------------------------------------------------
    # Delivery time distribution
    # --------------------------------------------------------

    section(
        "Delivery time distribution",
        "Understand how delivery times vary across orders.",
    )

    delivery_distribution = df(
        f"""
        SELECT

            CASE
                WHEN f.delivery_days <= 7
                    THEN '0–7 days'
                WHEN f.delivery_days <= 14
                    THEN '8–14 days'
                WHEN f.delivery_days <= 21
                    THEN '15–21 days'
                WHEN f.delivery_days <= 30
                    THEN '22–30 days'
                ELSE '31+ days'
            END AS delivery_band,

            COUNT(*) AS orders

        FROM fact_order_fulfillment f
        {loc_join}
        {where}

        AND f.is_delivery_kpi_eligible = 1
        AND f.delivery_days IS NOT NULL
        AND f.delivery_days >= 0

        GROUP BY 1
        ORDER BY MIN(f.delivery_days)
        """,
        params,
    )

    if not delivery_distribution.empty:

        fig = px.bar(
            delivery_distribution,
            x="delivery_band",
            y="orders",
            text="orders",
            category_orders={
                "delivery_band": [
                    "0–7 days",
                    "8–14 days",
                    "15–21 days",
                    "22–30 days",
                    "31+ days",
                ]
            },
        )

        fig.update_traces(
            marker_color=BLUE,
            texttemplate="%{y:,}",
            textposition="outside",
            cliponaxis=False,
        )

        fig.update_layout(
            xaxis_title="Purchase-to-delivery time",
            yaxis_title="Delivered orders",
            showlegend=False,
        )

        fig.update_yaxes(
            range=[
                0,
                delivery_distribution["orders"].max() * 1.2,
            ]
        )

        show_chart(fig, 320)

    else:
        st.info("No valid delivery duration records.")

    with st.expander("KPI definitions and interpretation"):

        st.markdown(
            """
            - **K04:** On-time delivery rate.
            - **K05:** Average purchase-to-delivery time.
            - **K06:** Average delay among late orders.
            - **K07:** Order-level dispatch compliance.
            - **K08:** Average estimated delivery date
              minus actual delivery date.

            K07 uses the earliest shipping deadline per order.
            Q18 and Q19 timestamp anomalies are excluded from
            its denominator through the prepared Data Mart flags.

            Seller-level results use the sales-item dispatch
            flags and distinct orders per seller. They are
            not identical to the order-level K07 calculation.

            Delay classifications are operational proxies,
            not proof of responsibility or causation.

            State and seller comparisons should consider
            the number of eligible orders.
            """
        )


# ============================================================
# 11. PAGE 3 — CUSTOMER SATISFACTION
# ============================================================

elif page == "Customer satisfaction":

    reviews = get_review_kpis()
    repeat = get_repeat_customer_rate()

    section(
        "Customer satisfaction",
        "Customer experience, delivery outcomes "
        "and repeat purchasing behaviour.",
    )

    cols = st.columns(4)

    kpi_card(
        cols[0],
        "K09",
        "Average latest review",
        (
            f"{num(reviews.get('k09'))} / 5"
            if valid(reviews.get("k09"))
            else "—"
        ),
        actual=reviews.get("k09"),
        target=TARGETS["K09"],
        unit="stars",
        target_label="≥ 4.20 / 5",
    )

    kpi_card(
        cols[1],
        "K10",
        "Poor review rate",
        percent(reviews.get("k10")),
        actual=reviews.get("k10"),
        target=TARGETS["K10"],
        direction="lower",
        unit="pp",
        target_label="≤ 12%",
        baseline="14.63% · all valid reviews",
    )

    kpi_card(
        cols[2],
        "K11",
        "On-time vs late review gap",
        with_unit(reviews.get("k11"), "stars"),
        actual=reviews.get("k11"),
        target_label="Monitor",
    )

    kpi_card(
        cols[3],
        "K12",
        "Repeat customer rate",
        percent(repeat),
        actual=repeat,
        target=TARGETS["K12"],
        unit="pp",
        target_label="≥ 5%",
        baseline="3.04% · project-wide",
    )

    gap = reviews.get("k11")

    if valid(gap):

        direction = (
            "higher"
            if gap >= 0
            else "lower"
        )

        insight(
            "Delivery and customer experience",
            f"On-time orders receive an average review "
            f"score <b>{abs(gap):.2f} stars {direction}</b> "
            f"than late orders in the selected scope. "
            f"This measures an association between "
            f"delivery performance and satisfaction.",
        )

    distribution = df(
        f"""
        SELECT
            r.review_score,
            COUNT(*) AS review_count

        FROM fact_review r

        JOIN fact_order_fulfillment f
            ON f.order_key = r.order_key

        {loc_join}
        {where}

        AND r.is_latest_for_order = 1

        GROUP BY 1
        ORDER BY 1
        """,
        params,
    )

    by_delivery = df(
        f"""
        SELECT

            ds.status_label,
            ds.status_code,

            AVG(r.review_score) AS avg_review_score,

            100.0 * SUM(
                CASE
                    WHEN r.review_score <= 2
                    THEN 1 ELSE 0
                END
            ) / NULLIF(COUNT(*), 0) AS poor_review_pct,

            COUNT(*) AS latest_reviews

        FROM fact_review r

        JOIN fact_order_fulfillment f
            ON f.order_key = r.order_key

        JOIN dim_delivery_status ds
            ON ds.delivery_status_key = r.delivery_status_key

        {loc_join}
        {where}

        AND r.is_latest_for_order = 1

        GROUP BY 1, 2
        ORDER BY 3 DESC
        """,
        params,
    )

    left, right = st.columns([1, 1.2])

    with left:

        section(
            "Latest review score distribution",
            "One latest review per reviewed order.",
        )

        if not distribution.empty:

            distribution["score_label"] = (
                distribution["review_score"]
                .astype(int)
                .astype(str)
            )

            fig = px.bar(
                distribution,
                x="score_label",
                y="review_count",
                color="score_label",
                color_discrete_map=REVIEW_COLORS,
                text="review_count",
                category_orders={
                    "score_label": ["1", "2", "3", "4", "5"]
                },
            )

            fig.update_traces(
                texttemplate="%{y:,}",
                textposition="outside",
                cliponaxis=False,
                hovertemplate=(
                    "Review score: %{x}<br>"
                    "Latest reviews: %{y:,}"
                    "<extra></extra>"
                ),
            )

            fig.update_layout(
                xaxis_title="Review score (1–5)",
                yaxis_title="Latest reviews",
                showlegend=False,
            )

            fig.update_yaxes(
                range=[
                    0,
                    distribution["review_count"].max() * 1.2,
                ]
            )

            show_chart(fig, 350)

        else:
            st.info("No latest reviews available.")

    with right:

        section(
            "Review score by delivery outcome",
            "Average latest review score on a 1–5 scale.",
        )

        if not by_delivery.empty:

            by_delivery["outcome"] = (
                by_delivery["status_code"]
                .map(
                    {
                        "ON_TIME": "On time",
                        "LATE": "Late",
                        "NOT_DELIVERED": "Not delivered",
                        "INCONSISTENT": "Inconsistent",
                    }
                )
                .fillna(by_delivery["status_label"])
            )

            outcome_order = [
                "On time",
                "Late",
                "Not delivered",
                "Inconsistent",
            ]

            fig = px.bar(
                by_delivery,
                x="outcome",
                y="avg_review_score",
                color="status_code",
                color_discrete_map=DELIVERY_COLORS,
                text="avg_review_score",
                category_orders={
                    "outcome": outcome_order,
                },
                hover_data={
                    "latest_reviews": ":,",
                    "poor_review_pct": ":.2f",
                    "status_code": False,
                },
            )

            fig.update_traces(
                texttemplate="%{y:.2f}",
                textposition="outside",
                cliponaxis=False,
            )

            fig.add_hline(
                y=TARGETS["K09"],
                line_dash="dash",
                line_color=MUTED,
                annotation_text="Target 4.20",
            )

            fig.update_layout(
                xaxis_title="Delivery outcome",
                yaxis_title="Average review score",
                showlegend=False,
            )

            fig.update_yaxes(
                range=[0, 5.5],
                dtick=1,
            )

            show_chart(fig, 350)

        else:
            st.info("No review outcomes available.")

    # --------------------------------------------------------
    # Poor-review comparison
    # --------------------------------------------------------

    section(
        "Poor reviews by delivery outcome",
        "Share of latest reviews with a score of 1 or 2.",
    )

    if not by_delivery.empty:

        fig = px.bar(
            by_delivery,
            x="outcome",
            y="poor_review_pct",
            color="status_code",
            color_discrete_map=DELIVERY_COLORS,
            text="poor_review_pct",
            category_orders={
                "outcome": [
                    "On time",
                    "Late",
                    "Not delivered",
                    "Inconsistent",
                ]
            },
            hover_data={
                "latest_reviews": ":,",
                "status_code": False,
            },
        )

        fig.update_traces(
            texttemplate="%{y:.2f}%",
            textposition="outside",
            cliponaxis=False,
        )

        fig.update_layout(
            xaxis_title="Delivery outcome",
            yaxis_title="Poor latest reviews",
            showlegend=False,
        )

        fig.update_yaxes(
            range=[0, 110],
            ticksuffix="%",
        )

        show_chart(fig, 320)

        review_comparison = by_delivery.set_index(
            "status_code"
        )

        if {
            "ON_TIME",
            "LATE",
        }.issubset(review_comparison.index):

            on_time_poor = review_comparison.loc[
                "ON_TIME",
                "poor_review_pct",
            ]

            late_poor = review_comparison.loc[
                "LATE",
                "poor_review_pct",
            ]

            if valid(on_time_poor) and valid(late_poor):

                message = (
                    f"<b>{late_poor:.2f}%</b> of latest "
                    f"reviews for late orders are poor, "
                    f"compared with "
                    f"<b>{on_time_poor:.2f}%</b> "
                    f"for on-time orders."
                )

                if on_time_poor > 0:

                    ratio = late_poor / on_time_poor

                    message += (
                        f" The observed poor-review rate "
                        f"for late orders is "
                        f"<b>{ratio:.2f} times</b> "
                        f"the rate for on-time orders."
                    )

                insight(
                    "Poor-review risk comparison",
                    message,
                )

    else:
        st.info("No eligible review comparisons.")

    # --------------------------------------------------------
    # Review score by delivery duration
    # --------------------------------------------------------

    section(
        "Customer satisfaction by delivery duration",
        "Compare average latest review scores "
        "across delivery time groups.",
    )

    duration = df(
        f"""
        SELECT

            CASE
                WHEN f.delivery_days <= 7
                    THEN '0–7 days'
                WHEN f.delivery_days <= 14
                    THEN '8–14 days'
                WHEN f.delivery_days <= 21
                    THEN '15–21 days'
                ELSE '22+ days'
            END AS delivery_band,

            AVG(r.review_score) AS avg_review_score,

            COUNT(*) AS latest_reviews

        FROM fact_review r

        JOIN fact_order_fulfillment f
            ON f.order_key = r.order_key

        {loc_join}
        {where}

        AND r.is_latest_for_order = 1
        AND f.is_delivery_kpi_eligible = 1
        AND f.delivery_days IS NOT NULL
        AND f.delivery_days >= 0

        GROUP BY 1
        ORDER BY MIN(f.delivery_days)
        """,
        params,
    )

    if not duration.empty:

        fig = go.Figure()

        fig.add_trace(
            go.Bar(
                x=duration["delivery_band"],
                y=duration["avg_review_score"],
                marker_color=performance_colors(
                    duration["avg_review_score"],
                    TARGETS["K09"],
                ),
                text=duration["avg_review_score"],
                texttemplate="%{y:.2f}",
                textposition="outside",
                cliponaxis=False,
                customdata=duration[
                    ["latest_reviews"]
                ].to_numpy(),
                hovertemplate=(
                    "%{x}<br>"
                    "Average review: %{y:.2f}<br>"
                    "Latest reviews: %{customdata[0]:,}"
                    "<extra></extra>"
                ),
            )
        )

        fig.add_hline(
            y=TARGETS["K09"],
            line_dash="dash",
            line_color=MUTED,
            annotation_text="Target 4.20",
        )

        fig.update_layout(
            xaxis_title="Purchase-to-delivery time",
            yaxis_title="Average latest review score",
            showlegend=False,
        )

        fig.update_yaxes(
            range=[0, 5.5],
            dtick=1,
        )

        show_chart(fig, 330)

    else:
        st.info("No eligible delivery duration reviews.")

    with st.expander("KPI definitions and interpretation"):

        st.markdown(
            """
            - **K09:** Average latest review score per order.
            - **K10:** Share of all valid review records
              with a score of 1 or 2.
            - **K11:** Difference between average latest
              review scores for on-time and late orders.
            - **K12:** Repeat customers divided by customers
              with at least one eligible order.

            K09 and K11 use the latest review per order.
            K10 uses all valid review records.

            The poor-review comparison chart uses latest
            reviews only and therefore has a different
            denominator from K10.

            K12 is project-wide and does not change with
            the date or location filters.

            Inconsistent delivery records are displayed
            separately for transparency.

            Review comparisons describe associations and
            do not establish causal relationships.
            """
        )


# ============================================================
# 12. SHARED FOOTER
# ============================================================

st.divider()

note(
    "<b>Performance targets:</b> Targets are proposed "
    "by the project team for analytical benchmarking. "
    "They are not official Olist business targets. "
    "Project baselines represent the full analysis period "
    "and remain unchanged when filters are applied. "
    "pp = percentage points."
)

st.markdown(
    f"""
    <div class="footer">
        <b>GR05 · Olist Business Intelligence</b><br>
        BI & Big Data Analytics · HFU<br>
        Source: Olist Data Mart · Parquet · DuckDB<br>
        Project analysis period: Jan 2017 – Aug 2018<br>
        Dashboard version {VERSION} · Read-only analytics
    </div>
    """,
    unsafe_allow_html=True,
)
