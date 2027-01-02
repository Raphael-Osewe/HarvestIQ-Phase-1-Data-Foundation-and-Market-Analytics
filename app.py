
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st


# ==========================================================
# HARVESTIQ - REUSABLE CHART THEME
# ==========================================================

pio.templates["harvestiq"] = go.layout.Template(
    layout=dict(
        paper_bgcolor="#F7F5EF",
        plot_bgcolor="#F7F5EF",
        font=dict(family="Arial, sans-serif", color="#344B3E", size=12),
        title=dict(font=dict(color="#263C32", size=17)),
        xaxis=dict(showgrid=False, linecolor="#D8D2C5", zeroline=False),
        yaxis=dict(showgrid=True, gridcolor="#E4DFD4", linecolor="#D8D2C5", zeroline=False),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
        colorway=["#355E49", "#B58A50", "#718DA0", "#9B7653", "#83977C"]
    )
)


# ==========================================================
# HARVESTIQ - TURMERIC TRADING INTELLIGENCE
# Client: Bhavani Turmeric Traders, Erode
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent

st.set_page_config(
    page_title="HarvestIQ | Trading Analytics",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed"
)



# ==========================================================
# HARVESTIQ - PREMIUM TRADING DASHBOARD THEME
# ==========================================================

st.markdown(
    """
    <style>
    .stApp {
        background: #ECEFEA;
        color: #26352E;
    }
    .block-container {
        max-width: 1680px;
        padding: 1.7rem 2rem 3rem 2rem;
    }

    /* Sidebar: prevent the large blank white navigation panel */
    section[data-testid="stSidebar"] {
        background: #203A30;
        border-right: 1px solid #345044;
    }
    section[data-testid="stSidebar"] > div {
        background: #203A30;
    }
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
        color: #D5DED6 !important;
    }
    section[data-testid="stSidebar"] [data-testid="stRadio"],
    section[data-testid="stSidebar"] [data-testid="stRadio"] > div {
        background: transparent !important;
        border: 0 !important;
        box-shadow: none !important;
    }
    section[data-testid="stSidebar"] [data-testid="stRadio"] label {
        background: transparent !important;
        color: #F3F4EF !important;
        border-radius: 8px;
        padding: 7px 9px;
    }
    section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background: #345044 !important;
    }
    section[data-testid="stSidebar"] [data-testid="stRadio"] label p {
        color: #F3F4EF !important;
        font-size: 13px;
    }
    section[data-testid="stSidebar"] hr {
        border-color: #486052;
    }

    /* Page headings */
    h1 { color: #203A30 !important; font-weight: 750 !important; letter-spacing: -0.8px; }
    h2, h3 { color: #2F4B3D !important; font-weight: 650 !important; }
    [data-testid="stHeader"] { background: rgba(236,239,234,0.88); }

    /* KPI cards */
    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #DDE4DC;
        border-radius: 12px;
        padding: 17px 18px;
        box-shadow: 0 3px 12px rgba(29,53,41,0.055);
        min-height: 112px;
    }
    div[data-testid="stMetricLabel"] { color: #65746A; font-size: 13px; }
    div[data-testid="stMetricValue"] { color: #203A30; font-size: 26px; font-weight: 700; }
    div[data-testid="stMetricDelta"] { font-size: 12px; }

    /* Plot and data surfaces */
    div[data-testid="stPlotlyChart"],
    div[data-testid="stDataFrame"] {
        background: #FFFFFF;
        border: 1px solid #DDE4DC;
        border-radius: 12px;
        padding: 9px;
        box-shadow: 0 2px 8px rgba(29,53,41,0.035);
    }
    div[data-testid="stAlert"] { border-radius: 10px; }
    div[data-baseweb="select"] > div,
    div[data-testid="stDateInput"] input {
        background: #FFFFFF;
        border-radius: 7px;
        border-color: #D5DED5;
    }
    .stDownloadButton button {
        background: #2F5A43;
        color: #FFFFFF;
        border: 1px solid #2F5A43;
        border-radius: 7px;
        font-weight: 600;
    }
    .stDownloadButton button:hover {
        background: #B58A50;
        color: #FFFFFF;
        border-color: #B58A50;
    }
    hr { border-color: #D7DED6; margin: 1.25rem 0; }
    .stCaption { color: #6D796F; font-size: 12px; }

    .hq-eyebrow {
        color: #9A7544;
        font-size: 11px;
        font-weight: 750;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin-bottom: 5px;
    }
    .hq-subtitle { color: #718075; font-size: 14px; margin-top: -8px; }
    .hq-kpi {
        border-radius: 13px;
        padding: 18px 19px 16px 19px;
        min-height: 112px;
        color: white;
        box-shadow: 0 5px 15px rgba(28,45,36,0.10);
    }
    .hq-kpi-label { font-size: 13px; opacity: 0.91; margin-bottom: 10px; }
    .hq-kpi-value { font-size: 27px; line-height: 1.1; font-weight: 750; letter-spacing: -0.4px; }
    .hq-kpi-note { font-size: 11px; opacity: 0.85; margin-top: 8px; }
    .hq-section-note {
        color: #68766C;
        font-size: 12px;
        margin-top: -8px;
        margin-bottom: 8px;
    }
    div[data-testid="stRadio"] div[role="radiogroup"] {
        display:flex; flex-wrap:nowrap; gap:5px;
        background:#173D67; padding:8px 10px;
        border-radius:0 0 14px 14px; overflow-x:auto;
    }
    div[data-testid="stRadio"] div[role="radiogroup"] label {
        background:transparent; border-radius:8px;
        padding:7px 13px; white-space:nowrap;
    }
    div[data-testid="stRadio"] div[role="radiogroup"] label p {
        color:#FFFFFF !important; font-size:12px; font-weight:600;
    }
    div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) {
        background:#315F91;
    }
    @media (max-width: 640px) {
        .st-key-top_navigation div[data-testid="stRadio"] div[role="radiogroup"] {
            flex-wrap: wrap !important;
            justify-content: flex-start;
            overflow-x: visible !important;
            width: 100%;
            max-width: 100%;
            box-sizing: border-box;
        }
    }
    .hq-top-brand {display:flex;align-items:center;gap:13px;padding:8px 4px 12px;}
    .hq-brand-mark {
        width:42px;height:42px;border-radius:12px;background:#2D8A8B;color:#FFFFFF;
        display:flex;align-items:center;justify-content:center;font-size:23px;font-weight:800;
    }
    .hq-brand-name {font-size:23px;font-weight:800;color:#203A30;line-height:1.1;}
    .hq-brand-sub {font-size:10px;letter-spacing:1.5px;color:#77847A;font-weight:700;}

    </style>
    """,
    unsafe_allow_html=True
)

# ==========================================================
# DATA LOADER
# ==========================================================

@st.cache_data
def load_csv(relative_path):

    file_path = BASE_DIR / relative_path

    if not file_path.exists():
        return pd.DataFrame()

    try:
        return pd.read_csv(file_path)
    except Exception as error:
        st.error(f"Unable to load {relative_path}: {error}")
        return pd.DataFrame()


# ==========================================================
# LOAD PROJECT DATA
# ==========================================================

r12 = load_csv("reports/week3/R12_purchase_price.csv")
r13 = load_csv("reports/week3/R13_buyer_sale_price.csv")
r14 = load_csv("reports/week3/R14_payment_delays.csv")
r16 = load_csv("reports/week3/R16_month_end_stock.csv")
r18 = load_csv("reports/week3/R18_old_crop_stock.csv")

erode = load_csv("data/analytics/market/erode_weekly.csv")
nizamabad = load_csv("data/analytics/market/nizamabad_weekly.csv")

annual = load_csv("reports/annual_summary.csv")
curcumin_quality = load_csv(
    "reports/quality/curcumin_quality_report.csv"
)

# ==========================================================
# COMMON HELPER FUNCTIONS
# ==========================================================

def safe_sum(data, column):

    if data.empty or column not in data.columns:
        return 0

    return pd.to_numeric(
        data[column],
        errors="coerce"
    ).sum()


def safe_mean(data, column):

    if data.empty or column not in data.columns:
        return None

    values = pd.to_numeric(
        data[column],
        errors="coerce"
    ).dropna()

    if values.empty:
        return None

    return values.mean()



def weighted_average(data, value_column, weight_column):
    """Return a quantity-weighted average, ignoring invalid/zero weights."""
    if data.empty or value_column not in data.columns or weight_column not in data.columns:
        return None

    values = pd.to_numeric(data[value_column], errors="coerce")
    weights = pd.to_numeric(data[weight_column], errors="coerce")
    valid = values.notna() & weights.notna() & (weights > 0)

    if not valid.any():
        return None

    return (values[valid] * weights[valid]).sum() / weights[valid].sum()


def add_explanation(message):
    """Consistent plain-language explanation beneath analytical sections."""
    st.info(message)


def currency(value):

    if value is None or pd.isna(value):
        return "N/A"

    return f"₹{value:,.2f}"


def number(value):

    if value is None or pd.isna(value):
        return "0"

    return f"{value:,.2f}"


def kpi_card(label, value, note, background):
    """Render a compact, coloured executive KPI card."""
    st.markdown(
        f"""
        <div class="hq-kpi" style="background:{background};">
            <div class="hq-kpi-label">{label}</div>
            <div class="hq-kpi-value">{value}</div>
            <div class="hq-kpi-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def style_figure(fig, height=340, legend=True):
    """Apply consistent HarvestIQ chart layout."""
    fig.update_layout(
        template="harvestiq",
        height=height,
        margin=dict(l=18, r=18, t=34, b=18),
        hovermode="x unified",
        showlegend=legend,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(color="#344B3E", size=11),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0)
    )
    return fig





# ==========================================================
# HARVESTIQ - TOP HEADER AND HORIZONTAL NAVIGATION
# ==========================================================

st.markdown(
    """
    <div class="hq-top-brand">
        <div class="hq-brand-mark">H</div>
        <div>
            <div class="hq-brand-name">HarvestIQ Analytics</div>
            <div class="hq-brand-sub">TURMERIC TRADING INTELLIGENCE · BHAVANI TURMERIC TRADERS</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

page = st.radio(
    "Dashboard navigation",
    ["Home", "R12 Purchase", "R13 Buyer Sales", "R14 Payments",
     "R15 Market", "R16 Stock", "R17 Holding Gain", "R18 Old Crop", "Data Quality"],
    horizontal=True,
    label_visibility="collapsed",
    key="top_navigation"
)

page_aliases = {
    "R12 Purchase": "R12 - Purchase Price",
    "R13 Buyer Sales": "R13 - Buyer Sale Price",
    "R14 Payments": "R14 - Payment Delays",
    "R15 Market": "R15 - Market Trends",
    "R16 Stock": "R16 - Month-End Stock",
    "R17 Holding Gain": "R17 - Holding Gain",
    "R18 Old Crop": "R18 - Old-Crop Stock",
    "Data Quality": "Data Quality & Run Logs"
}
page = page_aliases.get(page, page)

st.markdown('<div style="height:1px;background:#D7DED6;margin:8px 0 22px 0;"></div>', unsafe_allow_html=True)


# ==========================================================
# HOME - EXECUTIVE MARKET OVERVIEW
# ==========================================================

if page == "Home":

    total_source = safe_sum(annual, "rows")
    total_loaded = safe_sum(annual, "loaded")
    total_set_aside = safe_sum(annual, "set_aside")
    total_review = safe_sum(annual, "review_required")
    load_rate = (total_loaded / total_source * 100) if total_source else 0
    erode_total = safe_sum(erode, "weekly_arrivals_mt")
    nizamabad_total = safe_sum(nizamabad, "weekly_arrivals_mt")

    st.markdown('<div class="hq-eyebrow">OVERVIEW / MARKET AND OPERATIONS</div>', unsafe_allow_html=True)
    st.title("Turmeric Trading Dashboard")
    st.markdown(
        '<div class="hq-subtitle">A consolidated view of transaction processing, market arrivals, prices and inventory indicators.</div>',
        unsafe_allow_html=True
    )

    main_col, filter_col = st.columns([4.8, 1.15], gap="large")
    with filter_col:
        st.markdown("### Dashboard filters")
        st.caption("Focus the overview charts.")
        market_filter = st.selectbox("Market focus", ["Both markets", "Erode", "Nizamabad"], key="home_market")
        show_quality = st.checkbox("Show data-quality note", value=True, key="home_quality")
        st.divider()
        st.markdown("**Reporting period**")
        st.caption("Transactions: Dec 2025 – Nov 2026")
        st.caption("Erode market: Mar–Nov 2026")
        st.caption("Nizamabad: Dec 2025 – Nov 2026")
        st.divider()
        st.caption("Erode's available history does not cover the full 12-month period.")

    with main_col:
        cards = st.columns(5, gap="small")
        specs = [
            ("SOURCE ROWS", f"{total_source:,.0f}", "12 monthly files", "linear-gradient(135deg,#5A36B8,#6559D8)"),
            ("LOADED", f"{total_loaded:,.0f}", f"{load_rate:.1f}% of source", "linear-gradient(135deg,#17549B,#087EC1)"),
            ("REVIEW REQUIRED", f"{total_review:,.0f}", "Needs review", "linear-gradient(135deg,#087DA8,#11A7C0)"),
            ("ERODE ARRIVALS", f"{erode_total:,.0f} MT", "Available observations", "linear-gradient(135deg,#0A9E91,#18C58A)"),
            ("NIZAMABAD ARRIVALS", f"{nizamabad_total:,.0f} MT", "Available observations", "linear-gradient(135deg,#C64C91,#E45D70)")
        ]
        for col, spec in zip(cards, specs):
            with col:
                kpi_card(*spec)

        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3, gap="small")

        with c1:
            st.subheader("Weekly market arrivals")
            parts=[]
            if market_filter in ["Both markets","Erode"] and not erode.empty:
                x=erode.groupby("Week Start",as_index=False)["weekly_arrivals_mt"].sum()
                x["Market"]="Erode"; parts.append(x)
            if market_filter in ["Both markets","Nizamabad"] and not nizamabad.empty:
                x=nizamabad.groupby("Week Start",as_index=False)["weekly_arrivals_mt"].sum()
                x["Market"]="Nizamabad"; parts.append(x)
            if parts:
                arr=pd.concat(parts,ignore_index=True)
                arr["Week Start"]=pd.to_datetime(arr["Week Start"],errors="coerce")
                arr=arr.dropna(subset=["Week Start"])
                fig=px.line(arr,x="Week Start",y="weekly_arrivals_mt",color="Market",markers=True,
                    labels={"Week Start":"Week","weekly_arrivals_mt":"Arrivals (MT)"},
                    color_discrete_map={"Erode":"#176D50","Nizamabad":"#287BC1"})
                style_figure(fig,300); st.plotly_chart(fig,width="stretch")
            else: st.info("No arrival data for this selection.")

        with c2:
            st.subheader("Weekly modal prices")
            parts=[]
            if market_filter in ["Both markets","Erode"] and not erode.empty:
                x=erode.groupby("Week Start",as_index=False)["avg_daily_modal_price"].mean()
                x["Market"]="Erode"; parts.append(x)
            if market_filter in ["Both markets","Nizamabad"] and not nizamabad.empty:
                x=nizamabad.groupby("Week Start",as_index=False)["avg_daily_modal_price"].mean()
                x["Market"]="Nizamabad"; parts.append(x)
            if parts:
                prices=pd.concat(parts,ignore_index=True)
                prices["Week Start"]=pd.to_datetime(prices["Week Start"],errors="coerce")
                prices=prices.dropna(subset=["Week Start","avg_daily_modal_price"])
                fig=px.line(prices,x="Week Start",y="avg_daily_modal_price",color="Market",markers=True,
                    labels={"Week Start":"Week","avg_daily_modal_price":"Modal price (₹/Qtl)"},
                    color_discrete_map={"Erode":"#176D50","Nizamabad":"#B58A50"})
                style_figure(fig,300); st.plotly_chart(fig,width="stretch")
            else: st.info("No price data for this selection.")

        with c3:
            st.subheader("Monthly transaction rows")
            if not annual.empty and "file" in annual.columns:
                monthly=annual[["file","loaded","set_aside","review_required"]].copy()
                monthly["Month"]=monthly["file"].astype(str).str.replace("BTT_book_","",regex=False).str.replace(".csv","",regex=False)
                monthly=monthly.sort_values("Month")
                fig=px.bar(monthly,x="Month",y=["loaded","review_required","set_aside"],barmode="stack",
                    labels={"value":"Rows","variable":"Outcome","Month":"Month"},
                    color_discrete_map={"loaded":"#2F7657","review_required":"#D49A45","set_aside":"#9AA69F"})
                style_figure(fig,300); fig.update_layout(xaxis_tickangle=-55,legend=dict(orientation="h",y=1.12))
                st.plotly_chart(fig,width="stretch")
            else: st.info("Monthly processing summary unavailable.")

        st.markdown("<div style='height:4px'></div>",unsafe_allow_html=True)
        c4,c5=st.columns([1.55,1],gap="small")
        with c4:
            st.subheader("Total arrivals by market")
            totals=pd.DataFrame({"Market":["Erode","Nizamabad"],"Arrivals (MT)":[erode_total,nizamabad_total]})
            if market_filter!="Both markets": totals=totals[totals["Market"]==market_filter]
            fig=px.bar(totals,x="Market",y="Arrivals (MT)",text="Arrivals (MT)",color="Market",
                color_discrete_map={"Erode":"#176D50","Nizamabad":"#287BC1"})
            fig.update_traces(texttemplate="%{text:,.0f} MT",textposition="outside")
            style_figure(fig,290,False); fig.update_layout(xaxis_title="")
            st.plotly_chart(fig,width="stretch")

        with c5:
            st.subheader("Transaction processing mix")
            if total_source:
                mix=pd.DataFrame({"Outcome":["Loaded","Review required","Set aside"],
                    "Rows":[total_loaded,total_review,total_set_aside]})
                fig=px.pie(mix,names="Outcome",values="Rows",hole=.60,color="Outcome",
                    color_discrete_map={"Loaded":"#2F7657","Review required":"#D49A45","Set aside":"#9AA69F"})
                fig.update_traces(textinfo="percent+label",textposition="outside")
                style_figure(fig,290,False); st.plotly_chart(fig,width="stretch")

        if show_quality:
            st.warning(
                "909 transaction rows require review. Monthly pipeline logs currently report "
                "CURCUMIN validation issues. Erode market history is partial; R17 remains blocked "
                "pending historical benchmark prices and FIFO matching."
            )

    st.divider()
    st.caption(
        "Source: HarvestIQ transaction pipeline and Agmarknet market files. Weekly price points "
        "are averages of observed daily modal prices, not exact daily arrival-weighted prices."
    )


# ==========================================================
# R12 - PURCHASE PRICE ANALYSIS
# ==========================================================

elif page == "R12 - Purchase Price":

    st.title("Purchase Price Analysis")

    st.caption(
        "R12 | Monthly turmeric purchase price intelligence"
    )

    if r12.empty:

        st.error("Purchase price data unavailable.")

    else:

        st.subheader("Purchase Filters")

        col1, col2 = st.columns(2)

        with col1:

            selected_variety = st.selectbox(
                "Variety",
                ["All"] + sorted(
                    r12["VARIETY_RAW"].dropna().unique().tolist()
                ),
                key="r12_variety"
            )

        with col2:

            selected_grade = st.selectbox(
                "Grade",
                ["All"] + sorted(
                    r12["GRADE_RAW"].dropna().unique().tolist()
                ),
                key="r12_grade"
            )

        filtered = r12.copy()

        if selected_variety != "All":

            filtered = filtered[
                filtered["VARIETY_RAW"] == selected_variety
            ]

        if selected_grade != "All":

            filtered = filtered[
                filtered["GRADE_RAW"] == selected_grade
            ]

        st.divider()

        st.subheader("Purchase Summary")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Transactions",
            f"{safe_sum(filtered, 'transaction_count'):,.0f}"
        )

        c2.metric(
            "Purchase Quantity",
            f"{safe_sum(filtered, 'total_quantity_qtl'):,.2f} Qtl"
        )

        c3.metric(
            "Average Group Rate",
            currency(
                safe_mean(
                    filtered,
                    "weighted_purchase_rate_qtl"
                )
            )
        )

        st.divider()

        st.subheader("Monthly Purchase Price Trend")

        if not filtered.empty:

            chart_data = (
                filtered.groupby("MONTH")
                .apply(
                    lambda group: weighted_average(
                        group,
                        "weighted_purchase_rate_qtl",
                        "total_quantity_qtl"
                    )
                )
                .reset_index(name="quantity_weighted_purchase_rate")
            )

            fig = px.line(
                chart_data,
                x="MONTH",
                y="quantity_weighted_purchase_rate",
                markers=True,
                labels={
                    "MONTH": "Month",
                    "quantity_weighted_purchase_rate": "Purchase Rate (₹/Qtl)"
                },
                color_discrete_sequence=["#285C45"]
            )

            fig.update_layout(
                template="harvestiq",
                height=380
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

            st.subheader("Purchase Quantity by Variety")
            variety_mix = (
                filtered.groupby("VARIETY_RAW", dropna=False)["total_quantity_qtl"]
                .sum().reset_index()
                .sort_values("total_quantity_qtl", ascending=False)
            )
            mix_fig = px.bar(
                variety_mix,
                x="VARIETY_RAW",
                y="total_quantity_qtl",
                labels={"VARIETY_RAW": "Recorded Variety", "total_quantity_qtl": "Quantity (Qtl)"},
                color="total_quantity_qtl",
                color_continuous_scale=["#D8C6A5", "#355E49"]
            )
            mix_fig.update_layout(template="harvestiq", height=320, coloraxis_showscale=False)
            st.plotly_chart(mix_fig, width="stretch")

            add_explanation(
                "How to read this: the line shows the monthly purchase rate weighted by "
                "the quantity in each recorded variety-grade group. The bar chart shows "
                "which raw variety labels account for the largest recorded purchase quantity. "
                "Labels are kept as recorded; they have not been merged into assumed categories."
            )

        else:

            st.info("No matching purchase records.")

        st.divider()

        st.subheader("Purchase Price Records")

        st.dataframe(
            filtered,
            width="stretch",
            hide_index=True
        )

        st.caption(
            "Purchase rates are in ₹ per quintal. The monthly "
            "trend is weighted by the quantity represented in "
            "each variety-grade group. Erode benchmark comparison "
            "is pending."
        )


# ==========================================================
# R13 - BUYER SALE PRICE ANALYSIS
# ==========================================================

elif page == "R13 - Buyer Sale Price":

    st.title("Buyer Sale Price Analysis")

    st.caption(
        "R13 | Buyer-wise turmeric selling price intelligence"
    )

    if r13.empty:

        st.error("Buyer sale price data unavailable.")

    else:

        st.subheader("Sale Filters")

        col1, col2, col3 = st.columns(3)

        with col1:

            selected_buyer = st.selectbox(
                "Buyer Code",
                ["All"] + sorted(
                    r13["PARTY_CODE"]
                    .dropna()
                    .astype(str)
                    .unique()
                    .tolist()
                ),
                key="r13_buyer"
            )

        with col2:

            selected_variety = st.selectbox(
                "Variety",
                ["All"] + sorted(
                    r13["VARIETY_RAW"].dropna().unique().tolist()
                ),
                key="r13_variety"
            )

        with col3:

            selected_grade = st.selectbox(
                "Grade",
                ["All"] + sorted(
                    r13["GRADE_RAW"].dropna().unique().tolist()
                ),
                key="r13_grade"
            )

        filtered = r13.copy()

        if selected_buyer != "All":

            filtered = filtered[
                filtered["PARTY_CODE"].astype(str) == selected_buyer
            ]

        if selected_variety != "All":

            filtered = filtered[
                filtered["VARIETY_RAW"] == selected_variety
            ]

        if selected_grade != "All":

            filtered = filtered[
                filtered["GRADE_RAW"] == selected_grade
            ]

        st.divider()

        st.subheader("Sale Summary")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Sale Transactions",
            f"{safe_sum(filtered, 'transaction_count'):,.0f}"
        )

        c2.metric(
            "Quantity Sold",
            f"{safe_sum(filtered, 'total_quantity_qtl'):,.2f} Qtl"
        )

        c3.metric(
            "Average Group Sale Rate",
            currency(
                safe_mean(
                    filtered,
                    "weighted_sale_rate_qtl"
                )
            )
        )

        st.divider()

        st.subheader("Buyer-wise Sale Price Comparison")

        if not filtered.empty:

            buyer_chart = (
                filtered.groupby("PARTY_CODE")
                .apply(
                    lambda group: weighted_average(
                        group,
                        "weighted_sale_rate_qtl",
                        "total_quantity_qtl"
                    )
                )
                .reset_index(name="quantity_weighted_sale_rate")
            )

            fig = px.bar(
                buyer_chart,
                x="PARTY_CODE",
                y="quantity_weighted_sale_rate",
                labels={
                    "PARTY_CODE": "Buyer Code",
                    "quantity_weighted_sale_rate": "Sale Rate (₹/Qtl)"
                },
                color_discrete_sequence=["#285C45"]
            )

            fig.update_layout(
                template="harvestiq",
                height=400
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

            st.subheader("Buyer Quantity vs Sale Rate")
            buyer_scatter = filtered.copy()
            buyer_scatter["PARTY_CODE"] = buyer_scatter["PARTY_CODE"].astype(str)
            scatter_fig = px.scatter(
                buyer_scatter,
                x="total_quantity_qtl",
                y="weighted_sale_rate_qtl",
                size="transaction_count",
                hover_name="PARTY_CODE",
                hover_data=["VARIETY_RAW", "GRADE_RAW"],
                labels={
                    "total_quantity_qtl": "Quantity Sold (Qtl)",
                    "weighted_sale_rate_qtl": "Sale Rate (₹/Qtl)",
                    "transaction_count": "Transactions"
                },
                color_discrete_sequence=["#B58A50"]
            )
            scatter_fig.update_layout(template="harvestiq", height=360)
            st.plotly_chart(scatter_fig, width="stretch")

            add_explanation(
                "How to read this: each point represents a buyer-code, variety and grade group. "
                "Points farther right represent larger quantities; points higher up represent "
                "higher recorded sale rates. Bubble size represents transaction count. "
                "Buyer names and contact details are intentionally not displayed."
            )

        else:

            st.info("No matching sale records.")

        st.divider()

        st.subheader("Buyer Sale Price Records")

        st.dataframe(
            filtered,
            width="stretch",
            hide_index=True
        )

        st.caption(
            "Buyer identities are displayed using party codes only. "
            "No personal contact information is exposed."
        )


# ==========================================================
# R14 - PAYMENT DELAY ANALYSIS
# ==========================================================

elif page == "R14 - Payment Delays":

    st.title("Payment Delay Analysis")

    st.caption(
        "R14 | Buyer-wise payment collection performance"
    )

    if r14.empty:

        st.error("Payment delay data unavailable.")

    else:

        st.subheader("Payment Collection Summary")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Buyer Groups",
            f"{r14['PARTY_CODE'].nunique():,}"
        )

        c2.metric(
            "Average Payment Delay",
            f"{r14['average_payment_days'].mean():.2f} days"
        )

        c3.metric(
            "Maximum Payment Delay",
            f"{r14['maximum_payment_days'].max():.0f} days"
        )

        st.divider()

        st.subheader("Buyer Analysis")

        selected_buyer = st.selectbox(
            "Select Buyer",
            ["All"] + sorted(
                r14["PARTY_CODE"].dropna().astype(str).unique().tolist()
            ),
            key="r14_buyer"
        )

        filtered = r14.copy()

        if selected_buyer != "All":

            filtered = filtered[
                filtered["PARTY_CODE"].astype(str) == selected_buyer
            ]

        st.subheader("Average Payment Delay by Buyer")

        if not filtered.empty:

            fig = px.bar(
                filtered,
                x="PARTY_CODE",
                y="average_payment_days",
                labels={
                    "PARTY_CODE": "Buyer Code",
                    "average_payment_days": "Average Delay (Days)"
                },
                color_discrete_sequence=["#285C45"]
            )

            fig.update_layout(
                template="harvestiq",
                height=380
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

        st.subheader("Payment Delay Distribution")
        delay_data = filtered.copy()
        delay_data["average_payment_days"] = pd.to_numeric(
            delay_data["average_payment_days"], errors="coerce"
        )
        delay_data["Delay Category"] = pd.cut(
            delay_data["average_payment_days"],
            bins=[-float("inf"), 7, 30, 60, float("inf")],
            labels=["0–7 days", "8–30 days", "31–60 days", "Over 60 days"]
        )
        delay_counts = (
            delay_data["Delay Category"].value_counts(sort=False)
            .rename_axis("Delay Category").reset_index(name="Buyer Groups")
        )
        delay_fig = px.bar(
            delay_counts,
            x="Delay Category",
            y="Buyer Groups",
            text="Buyer Groups",
            color="Delay Category",
            color_discrete_sequence=["#83977C", "#B58A50", "#9B7653", "#A85D50"]
        )
        delay_fig.update_layout(template="harvestiq", height=330, showlegend=False)
        st.plotly_chart(delay_fig, width="stretch")
        add_explanation(
            "How to read this: buyer groups are placed into delay bands using their "
            "average payment delay. A group in a higher band has a longer average wait. "
            "This is a summary of buyer groups, not a count of individual invoices."
        )

        st.divider()

        st.subheader("Payment Delay Records")

        st.dataframe(
            filtered,
            width="stretch",
            hide_index=True
        )

        st.caption(
            "Payment delays are measured in days between sale "
            "transaction date and payment date. Results include "
            "eligible paid sales with valid dates."
        )


# ==========================================================
# R15 - MARKET INTELLIGENCE
# ==========================================================

elif page == "R15 - Market Trends":

    st.title("Turmeric Market Intelligence")

    st.caption(
        "Weekly arrivals, modal prices and market movement | "
        "Erode & Nizamabad"
    )

    st.divider()

    st.info(
        "Coverage: Erode observations are available from "
        "25 March 2026 to 30 November 2026. Nizamabad observations "
        "cover 1 December 2025 to 30 November 2026."
    )

    market_choice = st.radio(
        "Market Dataset",
        ["Erode", "Nizamabad"],
        horizontal=True
    )

    market_data = (
        erode.copy()
        if market_choice == "Erode"
        else nizamabad.copy()
    )

    if market_data.empty:

        st.error("Selected market dataset unavailable.")

    else:

        market_data["Week Start"] = pd.to_datetime(
            market_data["Week Start"],
            errors="coerce"
        )

        for column in [
            "weekly_arrivals_mt",
            "avg_daily_modal_price",
            "reported_days"
        ]:

            market_data[column] = pd.to_numeric(
                market_data[column],
                errors="coerce"
            )

        market_data = market_data.dropna(
            subset=[
                "Week Start",
                "weekly_arrivals_mt",
                "avg_daily_modal_price"
            ]
        )

        st.subheader("Market Filters")

        f1, f2, f3 = st.columns(3)

        with f1:

            selected_market = st.selectbox(
                "Market",
                ["All"] + sorted(
                    market_data["Market"].dropna().unique().tolist()
                ),
                key="r15_market"
            )

        with f2:

            if "Variety" in market_data.columns:

                selected_variety = st.selectbox(
                    "Variety",
                    ["All"] + sorted(
                        market_data["Variety"].dropna().unique().tolist()
                    ),
                    key="r15_variety"
                )

            else:

                selected_variety = "All"

                st.selectbox(
                    "Variety",
                    ["Not separately classified"],
                    disabled=True,
                    key="r15_erode_variety"
                )

        with f3:

            minimum_week = market_data["Week Start"].min().date()
            maximum_week = market_data["Week Start"].max().date()

            selected_dates = st.date_input(
                "Reporting Period",
                value=(minimum_week, maximum_week),
                min_value=minimum_week,
                max_value=maximum_week,
                key=f"r15_dates_{market_choice.lower()}"
            )
            if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
                caption_start = pd.Timestamp(selected_dates[0])
                caption_end = pd.Timestamp(selected_dates[1])
                st.caption(
                    f"Showing reporting period {caption_start:%d %b %Y} – "
                    f"{caption_end:%d %b %Y}."
                )

        filtered = market_data.copy()

        if selected_market != "All":

            filtered = filtered[
                filtered["Market"] == selected_market
            ]

        if (
            "Variety" in filtered.columns
            and selected_variety != "All"
        ):

            filtered = filtered[
                filtered["Variety"] == selected_variety
            ]

        if isinstance(selected_dates, (tuple, list)):

            if len(selected_dates) == 2:

                start_date = pd.Timestamp(selected_dates[0])
                end_date = pd.Timestamp(selected_dates[1])

                filtered = filtered[
                    (filtered["Week Start"] >= start_date)
                    & (filtered["Week Start"] <= end_date)
                ]

        st.divider()

        if filtered.empty:

            st.warning(
                "No market records available for the selected filters."
            )

        else:

            # ----------------------------------------------
            # WEEKLY AGGREGATION
            # ----------------------------------------------

            filtered["price_weight"] = (
                filtered["weekly_arrivals_mt"]
                * filtered["avg_daily_modal_price"]
            )

            weekly = (
                filtered.groupby("Week Start")
                .agg(
                    weekly_arrivals_mt=(
                        "weekly_arrivals_mt",
                        "sum"
                    ),
                    total_price_weight=(
                        "price_weight",
                        "sum"
                    ),
                    reported_days=(
                        "reported_days",
                        "sum"
                    )
                )
                .reset_index()
            )

            weekly["arrival_weighted_modal_price"] = (
                weekly["total_price_weight"]
                / weekly["weekly_arrivals_mt"].replace(
                    0,
                    float("nan")
                )
            )

            weekly = weekly.sort_values("Week Start")

            # ----------------------------------------------
            # MARKET KPIs
            # ----------------------------------------------

            st.subheader("Market Performance Summary")

            total_arrivals = weekly["weekly_arrivals_mt"].sum()

            average_price = weekly[
                "arrival_weighted_modal_price"
            ].mean()

            highest_arrival = weekly.loc[
                weekly["weekly_arrivals_mt"].idxmax()
            ]

            highest_price = weekly.loc[
                weekly["arrival_weighted_modal_price"].idxmax()
            ]

            k1, k2, k3, k4 = st.columns(4)

            k1.metric(
                "Total Arrivals",
                f"{total_arrivals:,.2f} MT"
            )

            k2.metric(
                "Average Weekly Price",
                currency(average_price)
            )

            k3.metric(
                "Highest Arrival Week",
                f"{highest_arrival['weekly_arrivals_mt']:,.2f} MT"
            )

            k4.metric(
                "Highest Price",
                currency(
                    highest_price["arrival_weighted_modal_price"]
                )
            )

            st.divider()

            # ----------------------------------------------
            # ARRIVAL TREND
            # ----------------------------------------------

            st.subheader("Weekly Turmeric Arrival Trend")

            fig = px.bar(
                weekly,
                x="Week Start",
                y="weekly_arrivals_mt",
                labels={
                    "Week Start": "Reporting Week",
                    "weekly_arrivals_mt": "Arrivals (MT)"
                },
                color_discrete_sequence=["#285C45"]
            )

            fig.update_layout(
                template="harvestiq",
                height=400,
                showlegend=False,
                hovermode="x unified"
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

            # ----------------------------------------------
            # PRICE TREND
            # ----------------------------------------------

            st.subheader("Weekly Modal Price Movement")

            fig = px.line(
                weekly,
                x="Week Start",
                y="arrival_weighted_modal_price",
                markers=True,
                labels={
                    "Week Start": "Reporting Week",
                    "arrival_weighted_modal_price": "Price (₹/Qtl)"
                },
                color_discrete_sequence=["#547A9B"]
            )

            fig.update_layout(
                template="harvestiq",
                height=400,
                hovermode="x unified"
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

            # ----------------------------------------------
            # ARRIVAL AND PRICE RELATIONSHIP
            # ----------------------------------------------

            st.subheader("Arrival vs Modal Price Relationship")

            fig = px.scatter(
                weekly,
                x="weekly_arrivals_mt",
                y="arrival_weighted_modal_price",
                hover_data=["Week Start"],
                labels={
                    "weekly_arrivals_mt": "Weekly Arrivals (MT)",
                    "arrival_weighted_modal_price": "Price (₹/Qtl)"
                },
                color_discrete_sequence=["#285C45"]
            )

            fig.update_layout(
                template="harvestiq",
                height=380
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

            # ----------------------------------------------
            # TOP ARRIVAL WEEKS
            # ----------------------------------------------

            st.divider()

            st.subheader("Weeks with Highest Arrivals")

            top_weeks = (
                weekly.nlargest(
                    5,
                    "weekly_arrivals_mt"
                )
                .sort_values(
                    "weekly_arrivals_mt",
                    ascending=False
                )
            )

            st.dataframe(
                top_weeks[
                    [
                        "Week Start",
                        "weekly_arrivals_mt",
                        "arrival_weighted_modal_price",
                        "reported_days"
                    ]
                ],
                width="stretch",
                hide_index=True
            )

            # ----------------------------------------------
            # FULL DATA TABLE
            # ----------------------------------------------

            st.divider()

            st.subheader("Weekly Market Records")

            display_data = weekly[
                [
                    "Week Start",
                    "weekly_arrivals_mt",
                    "arrival_weighted_modal_price",
                    "reported_days"
                ]
            ].copy()

            display_data.columns = [
                "Week Start",
                "Weekly Arrivals (MT)",
                "Arrival-weighted Modal Price (₹/Qtl)",
                "Reported Days"
            ]

            st.dataframe(
                display_data,
                width="stretch",
                hide_index=True
            )

            csv_data = display_data.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                "Download Market Analysis CSV",
                data=csv_data,
                file_name=(
                    f"{market_choice.lower()}_market_analysis.csv"
                ),
                mime="text/csv"
            )

            st.caption(
                "The weekly price estimate weights group-level "
                "average modal prices by weekly arrivals. This is "
                "an approximation, not an exact daily weighted price. "
                "Reported days are summed across groups and may count "
                "the same calendar date more than once."
            )


# ==========================================================
# R16 - MONTH-END STOCK ANALYSIS
# ==========================================================

elif page == "R16 - Month-End Stock":

    st.title("Month-End Stock Analysis")

    st.caption(
        "R16 | Monthly turmeric inventory position"
    )

    if r16.empty:

        st.error("Month-end stock data unavailable.")

    else:

        st.subheader("Stock Filters")

        col1, col2 = st.columns(2)

        with col1:

            selected_variety = st.selectbox(
                "Variety",
                ["All"] + sorted(
                    r16["VARIETY_RAW"].dropna().unique().tolist()
                ),
                key="r16_variety"
            )

        with col2:

            selected_grade = st.selectbox(
                "Grade",
                ["All"] + sorted(
                    r16["GRADE_RAW"].dropna().unique().tolist()
                ),
                key="r16_grade"
            )

        filtered = r16.copy()

        if selected_variety != "All":

            filtered = filtered[
                filtered["VARIETY_RAW"] == selected_variety
            ]

        if selected_grade != "All":

            filtered = filtered[
                filtered["GRADE_RAW"] == selected_grade
            ]

        st.divider()

        st.subheader("Inventory Summary")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Stock Records",
            f"{len(filtered):,}"
        )

        total_closing_stock = safe_sum(filtered, "CLOSING_STOCK_QTL")

        c2.metric(
            "Total Closing Stock",
            f"{total_closing_stock:,.2f} Qtl"
        )

        c3.metric(
            "Average Closing Stock",
            f"{safe_mean(filtered, 'CLOSING_STOCK_QTL'):,.2f} Qtl"
            if not filtered.empty else "N/A"
        )

        negative_stock_records = (
            pd.to_numeric(
                filtered["CLOSING_STOCK_QTL"], errors="coerce"
            ) < 0
        ).sum()
        if negative_stock_records:
            st.warning(
                f"{negative_stock_records:,} filtered stock records have negative "
                "closing stock and require reconciliation. The model assumes zero "
                "opening stock, so these figures are not a verified physical stock "
                "count. Values are retained without adjustment."
            )

        st.divider()

        st.subheader("Monthly Closing Stock Trend")

        if not filtered.empty:

            stock_chart = (
                filtered.groupby("MONTH")[
                    "CLOSING_STOCK_QTL"
                ].sum().reset_index()
            )

            fig = px.line(
                stock_chart,
                x="MONTH",
                y="CLOSING_STOCK_QTL",
                markers=True,
                labels={
                    "MONTH": "Month",
                    "CLOSING_STOCK_QTL": "Closing Stock (Qtl)"
                },
                color_discrete_sequence=["#285C45"]
            )

            fig.update_layout(
                template="harvestiq",
                height=380
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

        else:

            st.info("No matching stock records.")

        st.subheader("Closing Stock by Recorded Variety")
        stock_mix = (
            filtered.groupby("VARIETY_RAW", dropna=False)["CLOSING_STOCK_QTL"]
            .sum().reset_index()
            .sort_values("CLOSING_STOCK_QTL", ascending=False)
        )
        stock_fig = px.bar(
            stock_mix,
            x="VARIETY_RAW",
            y="CLOSING_STOCK_QTL",
            labels={"VARIETY_RAW": "Recorded Variety", "CLOSING_STOCK_QTL": "Closing Stock (Qtl)"},
            color_discrete_sequence=["#718DA0"]
        )
        stock_fig.update_layout(template="harvestiq", height=330)
        st.plotly_chart(stock_fig, width="stretch")
        add_explanation(
            "How to read this: the line chart above shows the total closing stock by month; "
            "this bar chart compares the stock total across the original variety labels. "
            "The calculation assumes zero opening stock in the supplied reporting period, "
            "so treat the figures as the current model output rather than a verified physical count."
        )

        st.divider()

        st.subheader("Month-End Stock Records")

        st.dataframe(
            filtered,
            width="stretch",
            hide_index=True
        )

        st.caption(
            "Closing stock is shown in quintals. Raw variety "
            "and grade categories are retained."
        )


# ==========================================================
# R17 - HOLDING GAIN STATUS
# ==========================================================

elif page == "R17 - Holding Gain":

    st.title("Holding Gain Analysis")

    st.caption(
        "R17 | Gain from holding turmeric after costs"
    )

    st.warning(
        "Holding gain calculation is currently blocked because "
        "historical Erode benchmark prices are unavailable."
    )

    st.subheader("Business Rules")

    col1, col2 = st.columns(2)

    col1.metric(
        "Monthly Holding Cost",
        "₹90 / Qtl"
    )

    col2.metric(
        "One-time Polishing Cost",
        "₹150 / Qtl"
    )

    st.divider()

    st.subheader("Calculation Requirements")

    st.markdown(
        """
        1. Original purchase transaction and purchase month.
        2. Historical Erode modal price for the purchase month.
        3. Actual sale value.
        4. Holding duration.
        5. Holding cost of ₹90 per Qtl per month.
        6. Polishing cost of ₹150 per Qtl, when applicable.
        7. FIFO-based stock matching.
        """
    )

    st.divider()

    st.subheader("Calculation Status")

    st.info(
        "R17 will be calculated after historical Erode "
        "benchmark prices and FIFO matching are available."
    )

    st.caption(
        "No estimated or fabricated holding-gain values are displayed."
    )


# ==========================================================
# R18 - OLD-CROP STOCK ANALYSIS
# ==========================================================

elif page == "R18 - Old-Crop Stock":

    st.title("Old-Crop Stock Analysis")

    st.caption(
        "R18 | Monthly inventory from explicitly labelled old crop"
    )

    if r18.empty:

        st.error("Old-crop stock data unavailable.")

    else:

        st.subheader("Old-Crop Stock Filters")

        col1, col2 = st.columns(2)

        with col1:

            selected_variety = st.selectbox(
                "Variety",
                ["All"] + sorted(
                    r18["VARIETY_RAW"].dropna().unique().tolist()
                ),
                key="r18_variety"
            )

        with col2:

            selected_grade = st.selectbox(
                "Grade",
                ["All"] + sorted(
                    r18["GRADE_RAW"].dropna().unique().tolist()
                ),
                key="r18_grade"
            )

        filtered = r18.copy()

        if selected_variety != "All":

            filtered = filtered[
                filtered["VARIETY_RAW"] == selected_variety
            ]

        if selected_grade != "All":

            filtered = filtered[
                filtered["GRADE_RAW"] == selected_grade
            ]

        st.divider()

        st.subheader("Old-Crop Inventory Summary")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Stock Records",
            f"{len(filtered):,}"
        )

        c2.metric(
            "Old-Crop Closing Stock",
            f"{safe_sum(filtered, 'OLD_CROP_CLOSING_STOCK_QTL'):,.2f} Qtl"
        )

        c3.metric(
            "Average Closing Stock",
            f"{safe_mean(filtered, 'OLD_CROP_CLOSING_STOCK_QTL'):,.2f} Qtl"
            if not filtered.empty else "N/A"
        )

        negative_rows = (
            pd.to_numeric(
                filtered["OLD_CROP_CLOSING_STOCK_QTL"], errors="coerce"
            ) < 0
        ).sum()

        if negative_rows:
            st.warning(
                f"{negative_rows} filtered old-crop stock records have negative closing stock. "
                "These values are retained for investigation, not silently changed to zero."
            )

        st.divider()

        st.subheader("Monthly Old-Crop Stock Trend")

        if not filtered.empty:

            old_crop_chart = (
                filtered.groupby("MONTH")[
                    "OLD_CROP_CLOSING_STOCK_QTL"
                ].sum().reset_index()
            )

            fig = px.line(
                old_crop_chart,
                x="MONTH",
                y="OLD_CROP_CLOSING_STOCK_QTL",
                markers=True,
                labels={
                    "MONTH": "Month",
                    "OLD_CROP_CLOSING_STOCK_QTL": "Old-Crop Stock (Qtl)"
                },
                color_discrete_sequence=["#547A9B"]
            )

            fig.update_layout(
                template="harvestiq",
                height=380
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

        else:

            st.info("No matching old-crop records.")

        st.divider()

        st.subheader("Old-Crop Stock Records")

        st.dataframe(
            filtered,
            width="stretch",
            hide_index=True
        )

        st.caption(
            "Only explicitly labelled Old crop records are included. "
            "Negative closing-stock values are retained and should "
            "be investigated."
        )


# ==========================================================
# DATA QUALITY AND MONTHLY RUN LOGS
# ==========================================================

elif page == "Data Quality & Run Logs":

    st.title("Data Quality & Run Logs")

    st.caption(
        "Monthly pipeline execution and validation monitoring"
    )
        # ======================================================
    # CURCUMIN DATA QUALITY ANALYSIS
    # ======================================================

    st.divider()
    st.subheader("CURCUMIN Data Quality Analysis")

    st.caption(
        "Monthly analysis of numeric measurements, "
        "recoverable remarks and unresolved CURCUMIN values."
    )

    if not curcumin_quality.empty:

        quality_monthly = curcumin_quality[
            curcumin_quality["MONTH"] != "TOTAL"
        ].copy()

        quality_total = curcumin_quality[
            curcumin_quality["MONTH"] == "TOTAL"
        ]

        if not quality_total.empty:

            totals = quality_total.iloc[0]

            c1, c2, c3, c4 = st.columns(4)

            c1.metric(
                "Numeric Measurements",
                f"{int(totals['NUMERIC_CURCUMIN']):,}"
            )

            c2.metric(
                "Recoverable from Remarks",
                f"{int(totals['RECOVERABLE_FROM_REMARKS']):,}"
            )

            c3.metric(
                "Missing Measurements",
                f"{int(totals['MISSING_WITHOUT_MEASUREMENT']):,}"
            )

            c4.metric(
                "Qualitative High",
                f"{int(totals['QUALITATIVE_HIGH']):,}"
            )

        st.markdown("#### Monthly CURCUMIN Quality")

        fig = px.bar(
            quality_monthly,
            x="MONTH",
            y=[
                "NUMERIC_CURCUMIN",
                "RECOVERABLE_FROM_REMARKS",
                "MISSING_WITHOUT_MEASUREMENT",
                "QUALITATIVE_HIGH",
            ],
            barmode="stack",
            labels={
                "MONTH": "Reporting Month",
                "value": "Number of Records",
                "variable": "Quality Category",
            },
            color_discrete_map={
                "NUMERIC_CURCUMIN": "#285C45",
                "RECOVERABLE_FROM_REMARKS": "#5C9B78",
                "MISSING_WITHOUT_MEASUREMENT": "#C58B3A",
                "QUALITATIVE_HIGH": "#B85C50",
            },
        )

        fig.update_layout(
            template="harvestiq",
            height=430,
            xaxis_tickangle=-45,
            legend_title_text="CURCUMIN Category",
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

        st.markdown("#### Monthly Quality Report")

        st.dataframe(
            quality_monthly.drop(
                columns=["SOURCE_FILE"],
                errors="ignore",
            ),
            width="stretch",
            hide_index=True,
        )

        st.info(
            "Qualitative and missing values are retained as "
            "data-quality issues. No measurements have been invented."
        )

    else:

        st.warning(
            "CURCUMIN quality report not found. "
            "Run generate_curcumin_quality_report.py first."
        )

    st.divider()

    log_dir = BASE_DIR / "reports" / "run_logs"

    log_files = (
        sorted(log_dir.glob("*.log"))
        if log_dir.exists()
        else []
    )

    st.subheader("Annual Processing Summary")

    if not annual.empty:

        total_source = safe_sum(annual, "rows")
        total_loaded = safe_sum(annual, "loaded")
        total_set_aside = safe_sum(annual, "set_aside")
        total_review = safe_sum(annual, "review_required")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Source Rows",
            f"{total_source:,.0f}"
        )

        c2.metric(
            "Loaded Rows",
            f"{total_loaded:,.0f}"
        )

        c3.metric(
            "Set Aside",
            f"{total_set_aside:,.0f}"
        )

        c4.metric(
            "Review Required",
            f"{total_review:,.0f}"
        )

        st.divider()

        st.subheader("Monthly Validation Results")
        st.caption(
            "A concise view of monthly validation and processing outcomes. "
            "Open the detailed audit below to inspect every pipeline field."
        )

        # Keep the main table readable by showing only decision-useful columns.
        validation_display_columns = [
            "file",
            "rows",
            "passed_columns",
            "failed_columns",
            "failed_rows",
            "loaded",
            "set_aside",
            "review_required",
            "status",
        ]
        validation_display_columns = [
            column
            for column in validation_display_columns
            if column in annual.columns
        ]

        validation_display = annual[validation_display_columns].copy()

        # Shorten source filenames for a cleaner table.
        if "file" in validation_display.columns:
            validation_display["file"] = (
                validation_display["file"]
                .astype(str)
                .str.replace("BTT_book_", "", regex=False)
                .str.replace(".csv", "", regex=False)
            )

        st.dataframe(
            validation_display,
            width="stretch",
            hide_index=True,
            column_config={
                "file": st.column_config.TextColumn("Month", width="medium"),
                "rows": st.column_config.NumberColumn("Source rows", format="%d"),
                "passed_columns": st.column_config.NumberColumn("Passed columns", format="%d"),
                "failed_columns": st.column_config.NumberColumn("Failed columns", format="%d"),
                "failed_rows": st.column_config.NumberColumn("Failed checks", format="%d"),
                "loaded": st.column_config.NumberColumn("Loaded", format="%d"),
                "set_aside": st.column_config.NumberColumn("Set aside", format="%d"),
                "review_required": st.column_config.NumberColumn("Review required", format="%d"),
                "status": st.column_config.TextColumn("Pipeline status", width="medium"),
            },
        )

        with st.expander("View complete monthly validation audit"):
            st.caption(
                "Full pipeline output, including unique failed rows, duplicate "
                "counts, test candidates and CURCUMIN review counts."
            )
            st.dataframe(
                annual,
                width="stretch",
                hide_index=True,
            )

        st.divider()

        st.subheader("Monthly Row Processing")

        monthly_chart = annual[
            [
                "file",
                "loaded",
                "set_aside",
                "review_required"
            ]
        ].copy()

        fig = px.bar(
            monthly_chart,
            x="file",
            y=[
                "loaded",
                "set_aside",
                "review_required"
            ],
            barmode="group",
            labels={
                "file": "Monthly Source File",
                "value": "Row Count",
                "variable": "Processing Category"
            },
            color_discrete_map={
                "loaded": "#285C45",
                "set_aside": "#9AA6A0",
                "review_required": "#C58B3A"
            }
        )

        fig.update_layout(
            template="harvestiq",
            height=400,
            xaxis_tickangle=-45
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

        st.divider()

        st.subheader("Validation Status")

        if "status" in annual.columns:

            failed_months = int(
                (annual["status"].astype(str).str.upper() != "PASS").sum()
            )

            if failed_months == 0:

                st.success(
                    "All monthly files report PASS."
                )

            else:

                st.warning(
                    f"{failed_months} monthly files have "
                    "validation issues requiring review."
                )

        else:

            st.warning(
                "Monthly validation status column unavailable."
            )

    else:

        st.error("Annual summary file unavailable.")

    st.divider()

    # ------------------------------------------------------
    # INDIVIDUAL LOGS
    # ------------------------------------------------------

    st.subheader("Individual Monthly Execution Logs")

    st.write(
        f"Available monthly logs: {len(log_files)}"
    )

    if not log_files:

        st.warning("No monthly execution logs were found.")

    else:

        selected_log = st.selectbox(
            "Select Monthly Log",
            log_files,
            format_func=lambda path: path.name
        )

        log_content = selected_log.read_text(
            encoding="utf-8"
        )

        st.code(
            log_content,
            language="text"
        )

        st.download_button(
            label="Download Selected Log",
            data=log_content,
            file_name=selected_log.name,
            mime="text/plain"
        )

    st.caption(
        "Validation errors are shown transparently. The current "
        "pipeline reports CURCUMIN validation issues. These require "
        "review before the data can be treated as fully validated."
    )


# ==========================================================
# HARVESTIQ FOOTER
# ==========================================================

st.divider()
st.caption(
    "HARVESTIQ | Turmeric Trading Intelligence | "
    "Bhavani Turmeric Traders, Erode | "
    "Figures reflect available source records and documented validation limitations."
)
