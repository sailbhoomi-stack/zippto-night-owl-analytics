
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(
    page_title="Zippto | Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

DATA_DIR = Path(__file__).resolve().parent / "dashboard_data"

# Dashboard styling

st.markdown("""
<style>
.stApp {
    background-color: #0E1424;
    color: #F1F5F9;
}

[data-testid="stSidebar"] {
    background-color: #161F32;
}

[data-testid="stMetric"] {
    background-color: #1C263B;
    border: 1px solid #334155;
    padding: 20px;
    border-radius: 12px;
}

[data-testid="stMetricValue"] {
    color: #A78BFA;
}

[data-testid="stMetricLabel"] {
    color: #CBD5E1;
}

h1, h2, h3 {
    color: #F1F5F9;
}

.stCaption {
    color: #94A3B8;
}
</style>
""", unsafe_allow_html=True)

# Load datasets

@st.cache_data
def load_data(file_version):
    return pd.read_csv(
        DATA_DIR / "orders.csv",
        parse_dates=["date"]
    )

df = load_data((DATA_DIR / "orders.csv").stat().st_mtime_ns)

# Sidebar filters

st.sidebar.title("🌙 Night Owl")

st.sidebar.caption("Business Intelligence Dashboard")

st.sidebar.header("Dashboard Filters")

selected_cities = st.sidebar.multiselect(
    "Select Cities",
    sorted(df["city"].unique()),
    default=sorted(df["city"].unique())
)

selected_period = st.sidebar.selectbox(
    "Delivery Period",
    ["All", "Day", "Night"]
)

selected_dates = st.sidebar.date_input(
    "Date Range",
    value=(df["date"].min().date(),
           df["date"].max().date()),
    min_value=df["date"].min().date(),
    max_value=df["date"].max().date()
)

filtered = df[
    df["city"].isin(selected_cities)
].copy()

if selected_period != "All":
    filtered = filtered[
        filtered["period"] == selected_period
    ]

if len(selected_dates) == 2:
    start, end = selected_dates

    filtered = filtered[
        (filtered["date"] >= pd.Timestamp(start)) &
        (filtered["date"] <= pd.Timestamp(end))
    ]


selected_groups = st.sidebar.multiselect(
    "Experiment Group",
    ["control", "free_delivery"],
    default=["control", "free_delivery"],
    format_func=lambda x: x.replace("_", " ").title()
)

selected_weeks = st.sidebar.multiselect(
    "Week Since Launch",
    list(range(1, 9)),
    default=list(range(1, 9))
)

hour_bands = [
    "00:00-04:00",
    "04:00-06:00",
    "06:00-12:00",
    "12:00-18:00",
    "18:00-22:00",
    "22:00-00:00"
]

selected_bands = st.sidebar.multiselect(
    "Hour Band (IST)",
    hour_bands,
    default=hour_bands
)

filtered = filtered[
    filtered["experiment_group"].isin(selected_groups) &
    filtered["week"].isin(selected_weeks) &
    filtered["hour_band"].isin(selected_bands)
]


st.sidebar.divider()

st.sidebar.info(
    "Night delivery: 12 AM to 4 AM IST"
)

# Dashboard header

st.title("🌙 Zippto | Night Owl Analytics")

st.subheader("Executive Intelligence Dashboard")

st.caption(
    "Financial Performance • Customer Behaviour • "
    "Operational Efficiency • Experiment Analysis"
)

st.divider()

if filtered.empty:
    st.warning("No orders match the selected filters.")
    st.stop()

# KPI calculations

total_orders = len(filtered)

net_gmv = filtered["net_gmv"].sum()

total_margin = filtered["contribution_margin"].sum()

margin_per_order = total_margin / total_orders

aov = filtered["gmv"].mean()

on_time_rate = filtered["on_time"].mean() * 100

refund_rate_pct = (
    filtered["refund_amount"].sum() /
    filtered["gmv"].sum()
) * 100

night_share = (
    filtered["period"] == "Night"
).mean() * 100

# Executive KPI cards

st.header("Executive Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Delivered Orders",
    f"{total_orders:,}"
)

c2.metric(
    "Net GMV",
    f"₹{net_gmv / 10000000:.2f} Cr"
)

c3.metric(
    "Contribution Margin",
    f"₹{total_margin / 100000:.2f} L"
)

c4.metric(
    "Margin per Order",
    f"₹{margin_per_order:.2f}"
)

c5, c6, c7, c8 = st.columns(4)

c5.metric(
    "Average Order Value",
    f"₹{aov:.2f}"
)

c6.metric(
    "On-Time Delivery",
    f"{on_time_rate:.2f}%"
)

c7.metric(
    "Refund Rate",
    f"{refund_rate_pct:.2f}%"
)

c8.metric(
    "Night Order Share",
    f"{night_share:.2f}%"
)

st.divider()

st.caption(
    "Zippto Night Owl | Data Analytics Project | 2026"
)


customer_counts = filtered.groupby(
    "customer_id"
).size()

filtered_repeat_rate = (
    (customer_counts >= 2).mean() * 100
)

k1, k2, k3 = st.columns(3)

k1.metric(
    "Unique Customers",
    f"{len(customer_counts):,}"
)

k2.metric(
    "Customer Repeat Rate",
    f"{filtered_repeat_rate:.2f}%"
)

k3.metric(
    "Gross GMV",
    f"₹{filtered['gmv'].sum()/10000000:.2f} Cr"
)

st.caption(
    "Repeat rate: percentage of purchasing customers "
    "with at least two delivered orders within the "
    "selected filters. Store costs retain their "
    "original allocation across all orders."
)


# Financial performance analysis

st.header("Financial Performance")

st.caption(
    "Analyse revenue, profitability and delivery performance "
    "using the selected dashboard filters."
)

period_summary = filtered.groupby("period").agg(
    orders=("order_id", "count"),
    net_gmv=("net_gmv", "sum"),
    contribution=("contribution_margin", "sum")
).reset_index()

period_summary["margin_per_order"] = (
    period_summary["contribution"] /
    period_summary["orders"]
)

city_summary = filtered.groupby("city").agg(
    orders=("order_id", "count"),
    net_gmv=("net_gmv", "sum"),
    contribution=("contribution_margin", "sum")
).reset_index()

city_summary["margin_per_order"] = (
    city_summary["contribution"] /
    city_summary["orders"]
)

city_summary["gmv_lakh"] = (
    city_summary["net_gmv"] / 100000
)

# Common chart styling

def style_chart(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#1C263B",
        plot_bgcolor="#1C263B",
        font=dict(color="#F1F5F9"),
        margin=dict(l=25, r=25, t=65, b=30),
        height=400
    )
    return fig

left, right = st.columns(2)

# Chart 1: Contribution margin per order

with left:
    fig1 = px.bar(
        period_summary,
        x="period",
        y="margin_per_order",
        color="period",
        color_discrete_map={
            "Day": "#34D399",
            "Night": "#A78BFA"
        },
        title="Contribution Margin per Order",
        labels={
            "period": "Delivery Period",
            "margin_per_order": "Margin (INR)"
        },
        text_auto=".2f"
    )

    fig1.update_layout(showlegend=False)
    fig1.add_hline(y=0, line_color="#94A3B8")

    st.plotly_chart(
        style_chart(fig1),
        use_container_width=True
    )

# Chart 2: Net GMV by city

with right:
    fig2 = px.bar(
        city_summary.sort_values("gmv_lakh"),
        x="gmv_lakh",
        y="city",
        orientation="h",
        title="Net GMV by City",
        color_discrete_sequence=["#A78BFA"],
        text_auto=".2f",
        labels={
            "gmv_lakh": "Net GMV (INR Lakh)",
            "city": "City"
        }
    )

    st.plotly_chart(
        style_chart(fig2),
        use_container_width=True
    )

left, right = st.columns(2)

# Chart 3: Order distribution

with left:
    fig3 = px.pie(
        period_summary,
        names="period",
        values="orders",
        hole=0.65,
        title="Day vs Night Order Distribution",
        color="period",
        color_discrete_map={
            "Day": "#34D399",
            "Night": "#A78BFA"
        }
    )

    fig3.update_traces(
        textposition="inside",
        textinfo="percent"
    )

    st.plotly_chart(
        style_chart(fig3),
        use_container_width=True
    )

# Chart 4: Daily net GMV trend

with right:
    daily_summary = filtered.groupby(
        "date"
    )["net_gmv"].sum().reset_index()

    fig4 = px.line(
        daily_summary,
        x="date",
        y="net_gmv",
        title="Daily Net GMV Trend",
        color_discrete_sequence=["#A78BFA"],
        labels={
            "date": "Date",
            "net_gmv": "Net GMV (INR)"
        }
    )

    fig4.update_traces(
        fill="tozeroy",
        line=dict(width=2.5)
    )

    st.plotly_chart(
        style_chart(fig4),
        use_container_width=True
    )

st.divider()

# Operational performance

st.header("Operational Performance")

st.caption(
    "Evaluate delivery efficiency, hourly demand "
    "and city-level profitability."
)

operational_summary = filtered.groupby("period").agg(
    aov=("gmv", "mean"),
    on_time_rate=("on_time", "mean"),
    gross_gmv=("gmv", "sum"),
    refunds=("refund_amount", "sum")
).reset_index()

operational_summary["on_time_rate"] *= 100

operational_summary["refund_rate"] = (
    operational_summary["refunds"] /
    operational_summary["gross_gmv"]
) * 100

left, right = st.columns(2)

# Chart 5: Hourly demand

with left:
    hourly_summary = filtered.groupby(
        "hour"
    ).size().reset_index(name="orders")

    hourly_summary["period"] = hourly_summary["hour"].apply(
        lambda h: "Night" if h < 4 else "Day"
    )

    fig5 = px.bar(
        hourly_summary,
        x="hour",
        y="orders",
        color="period",
        color_discrete_map={
            "Day": "#34D399",
            "Night": "#A78BFA"
        },
        title="Hourly Order Demand (IST)",
        labels={
            "hour": "Hour of Day",
            "orders": "Delivered Orders"
        }
    )

    fig5.update_xaxes(dtick=2)

    st.plotly_chart(
        style_chart(fig5),
        use_container_width=True
    )

# Chart 6: On-time delivery

with right:
    fig6 = px.bar(
        operational_summary,
        x="period",
        y="on_time_rate",
        color="period",
        color_discrete_map={
            "Day": "#34D399",
            "Night": "#A78BFA"
        },
        title="On-Time Delivery Rate",
        text_auto=".2f",
        labels={
            "period": "Delivery Period",
            "on_time_rate": "On-Time Delivery (%)"
        }
    )

    fig6.update_layout(showlegend=False)
    fig6.update_yaxes(range=[0, 100])

    st.plotly_chart(
        style_chart(fig6),
        use_container_width=True
    )

left, right = st.columns(2)

# Chart 7: Refund rate

with left:
    fig7 = px.bar(
        operational_summary,
        x="period",
        y="refund_rate",
        color="period",
        color_discrete_map={
            "Day": "#34D399",
            "Night": "#A78BFA"
        },
        title="Refund Rate by GMV",
        text_auto=".2f",
        labels={
            "period": "Delivery Period",
            "refund_rate": "Refund Rate (%)"
        }
    )

    fig7.update_layout(showlegend=False)

    st.plotly_chart(
        style_chart(fig7),
        use_container_width=True
    )

# Chart 8: Night profitability by city

with right:
    night_city = filtered[
        filtered["period"] == "Night"
    ].groupby("city").agg(
        orders=("order_id", "count"),
        contribution=("contribution_margin", "sum")
    ).reset_index()

    if not night_city.empty:

        night_city["margin_per_order"] = (
            night_city["contribution"] /
            night_city["orders"]
        )

        night_city["performance"] = night_city[
            "margin_per_order"
        ].apply(
            lambda x: "Profitable" if x >= 0 else "Loss-making"
        )

        fig8 = px.bar(
            night_city.sort_values("margin_per_order"),
            x="city",
            y="margin_per_order",
            color="performance",
            color_discrete_map={
                "Profitable": "#34D399",
                "Loss-making": "#FB7185"
            },
            title="Night Profitability by City",
            text_auto=".2f",
            labels={
                "city": "City",
                "margin_per_order": "Margin per Order (INR)"
            }
        )

        fig8.add_hline(y=0, line_color="#94A3B8")

        st.plotly_chart(
            style_chart(fig8),
            use_container_width=True
        )

    else:
        st.info("Select All or Night to view night profitability.")

st.divider()

# Cost and profitability drivers

st.header("Unit Economics & Cost Drivers")

st.caption(
    "Understand how revenue and operating expenses "
    "affect contribution margin per order."
)

cost_summary = filtered.groupby("period").agg(
    net_revenue=("net_revenue", "mean"),
    rider_cost=("rider_cost_per_order", "mean"),
    packaging_cost=("packaging_cost", "mean"),
    store_cost=("night_store_cost", "mean"),
    contribution=("contribution_margin", "mean")
).reset_index()

cost_summary["total_cost"] = (
    cost_summary["rider_cost"]
    + cost_summary["packaging_cost"]
    + cost_summary["store_cost"]
)

left, right = st.columns(2)

# Chart 9: Revenue versus operating cost

with left:
    fig9 = go.Figure()

    fig9.add_trace(go.Bar(
        name="Net Revenue",
        x=cost_summary["period"],
        y=cost_summary["net_revenue"],
        marker_color="#34D399",
        text=cost_summary["net_revenue"].round(2),
        textposition="auto"
    ))

    fig9.add_trace(go.Bar(
        name="Operating Cost",
        x=cost_summary["period"],
        y=cost_summary["total_cost"],
        marker_color="#FB7185",
        text=cost_summary["total_cost"].round(2),
        textposition="auto"
    ))

    fig9.update_layout(
        title="Revenue vs Cost per Order",
        barmode="group",
        yaxis_title="Amount (INR)"
    )

    st.plotly_chart(
        style_chart(fig9),
        use_container_width=True
    )

# Chart 10: Operating cost composition

with right:
    fig10 = go.Figure()

    cost_items = [
        ("rider_cost", "Rider Cost", "#A78BFA"),
        ("packaging_cost", "Packaging Cost", "#38BDF8"),
        ("store_cost", "Store Operating Cost", "#F59E0B")
    ]

    for column, label, color in cost_items:

        fig10.add_trace(go.Bar(
            name=label,
            x=cost_summary["period"],
            y=cost_summary[column],
            marker_color=color,
            text=cost_summary[column].round(2),
            textposition="auto"
        ))

    fig10.update_layout(
        title="Operating Cost Breakdown per Order",
        barmode="stack",
        yaxis_title="Cost (INR)"
    )

    st.plotly_chart(
        style_chart(fig10),
        use_container_width=True
    )

# Night delivery financial waterfall

night_data = filtered[
    filtered["period"] == "Night"
]

if not night_data.empty:

    revenue = night_data["net_revenue"].mean()
    rider = night_data["rider_cost_per_order"].mean()
    packaging = night_data["packaging_cost"].mean()
    store = night_data["night_store_cost"].mean()

    fig11 = go.Figure(go.Waterfall(
        orientation="v",
        measure=[
            "absolute",
            "relative",
            "relative",
            "relative",
            "total"
        ],
        x=[
            "Net Revenue",
            "Rider Cost",
            "Packaging",
            "Store Cost",
            "Contribution"
        ],
        y=[
            revenue,
            -rider,
            -packaging,
            -store,
            0
        ],
        text=[
            f"₹{revenue:.2f}",
            f"-₹{rider:.2f}",
            f"-₹{packaging:.2f}",
            f"-₹{store:.2f}",
            f"₹{revenue-rider-packaging-store:.2f}"
        ],
        textposition="outside",
        increasing={
            "marker": {"color": "#34D399"}
        },
        decreasing={
            "marker": {"color": "#FB7185"}
        },
        totals={
            "marker": {"color": "#A78BFA"}
        }
    ))

    fig11.update_layout(
        title="Night Delivery: Profitability Waterfall",
        yaxis_title="Amount per Order (INR)",
        showlegend=False
    )

    fig11 = style_chart(fig11)
    fig11.update_layout(height=450)

    st.plotly_chart(
        fig11,
        use_container_width=True
    )

    night_margin = night_data[
        "contribution_margin"
    ].mean()

    if night_margin < 0:
        st.warning(
            f"Night delivery loses ₹{abs(night_margin):.2f} "
            "per order under the selected filters."
        )
    else:
        st.success(
            f"Night delivery earns ₹{night_margin:.2f} "
            "per order under the selected filters."
        )

st.divider()


st.divider()

st.header("Interactive Performance Drill-Down")

st.caption(
    "Explore city, week, hour band and experiment "
    "performance using the selected sidebar filters."
)

drill_dimension = st.selectbox(
    "Primary Breakdown",
    ["city", "week", "hour_band", "experiment_group"]
)

drill_options = sorted(
    filtered[drill_dimension].unique().tolist()
)

drill_value = st.selectbox(
    "Select Segment",
    drill_options
)

drill_data = filtered[
    filtered[drill_dimension] == drill_value
]

secondary_dimension = st.selectbox(
    "Detailed Breakdown",
    [
        x for x in
        ["city", "week", "hour_band",
         "experiment_group", "period"]
        if x != drill_dimension
    ]
)

drill_summary = drill_data.groupby(
    secondary_dimension
).agg(
    orders=("order_id", "count"),
    gross_gmv=("gmv", "sum"),
    net_gmv=("net_gmv", "sum"),
    aov=("gmv", "mean"),
    margin_per_order=("contribution_margin", "mean"),
    on_time_pct=("on_time", "mean")
).reset_index()

drill_summary["on_time_pct"] *= 100

repeat_by_segment = (
    drill_data.groupby(
        [secondary_dimension, "customer_id"]
    ).size()
    .groupby(level=0)
    .apply(lambda x: (x >= 2).mean() * 100)
)

drill_summary["repeat_rate_pct"] = (
    drill_summary[secondary_dimension]
    .map(repeat_by_segment)
)

drill_metric = st.selectbox(
    "Select Metric",
    [
        "orders", "gross_gmv", "net_gmv", "aov",
        "margin_per_order", "on_time_pct",
        "repeat_rate_pct"
    ]
)

drill_fig = px.bar(
    drill_summary,
    x=secondary_dimension,
    y=drill_metric,
    color=secondary_dimension.astype(str)
    if hasattr(secondary_dimension, "astype")
    else secondary_dimension,
    text_auto=".2f",
    title="Detailed Segment Performance"
)

st.plotly_chart(
    style_chart(drill_fig),
    use_container_width=True
)

st.dataframe(
    drill_summary.round(2),
    hide_index=True,
    use_container_width=True
)

st.download_button(
    "Download Segment Analysis",
    drill_summary.to_csv(index=False),
    "segment_analysis.csv",
    "text/csv"
)


# Experiment and customer behaviour

st.header("A/B Experiment & Customer Behaviour")

st.caption(
    "Full eight-week experiment results across all assigned "
    "customers. This section is independent of sidebar filters."
)

exp_results = pd.read_csv(
    DATA_DIR / "experiment_results.csv"
)

exp_behaviour = pd.read_csv(
    DATA_DIR / "experiment_behaviour.csv"
)

exp_data = exp_results.merge(
    exp_behaviour,
    on="experiment_group",
    suffixes=("", "_behaviour")
)

exp_data["group"] = exp_data["experiment_group"].map({
    "control": "Control",
    "free_delivery": "Free Delivery"
})

control_rate = exp_data.loc[
    exp_data["experiment_group"] == "control",
    "night_orders_per_user"
].iloc[0]

treatment_rate = exp_data.loc[
    exp_data["experiment_group"] == "free_delivery",
    "night_orders_per_user"
].iloc[0]

experiment_lift = (
    (treatment_rate - control_rate) /
    control_rate
) * 100

repeat_rate = (
    exp_data["repeat_customers"].sum() /
    exp_data["night_customers"].sum()
) * 100

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Experiment Participants",
    f"{exp_data['assigned_users'].sum():,}"
)

c2.metric(
    "Free Delivery Lift",
    f"+{experiment_lift:.2f}%"
)

c3.metric(
    "Night Repeat Rate",
    f"{repeat_rate:.2f}%"
)

c4.metric(
    "Statistical Significance",
    "p < 0.001"
)

left, right = st.columns(2)

# Chart 12: Experiment lift

with left:

    fig12 = px.bar(
        exp_data,
        x="group",
        y="night_orders_per_user",
        color="group",
        color_discrete_map={
            "Control": "#64748B",
            "Free Delivery": "#A78BFA"
        },
        title="Night Orders per Assigned User",
        text_auto=".4f",
        labels={
            "group": "Experiment Group",
            "night_orders_per_user": "Orders per User"
        }
    )

    fig12.update_layout(showlegend=False)

    st.plotly_chart(
        style_chart(fig12),
        use_container_width=True
    )

# Chart 13: Repeat customer behaviour

with right:

    fig13 = px.bar(
        exp_data,
        x="group",
        y="repeat_rate_pct",
        color="group",
        color_discrete_map={
            "Control": "#64748B",
            "Free Delivery": "#A78BFA"
        },
        title="Night Customer Repeat Rate",
        text_auto=".2f",
        labels={
            "group": "Experiment Group",
            "repeat_rate_pct": "Repeat Rate (%)"
        }
    )

    fig13.update_layout(showlegend=False)
    fig13.update_yaxes(range=[0, 100])

    st.plotly_chart(
        style_chart(fig13),
        use_container_width=True
    )

# Chart 14: Conversion comparison

fig14 = px.bar(
    exp_data,
    x="group",
    y="conversion_rate_pct",
    color="group",
    color_discrete_map={
        "Control": "#64748B",
        "Free Delivery": "#A78BFA"
    },
    title="Night Customer Conversion Rate",
    text_auto=".2f",
    labels={
        "group": "Experiment Group",
        "conversion_rate_pct": "Conversion Rate (%)"
    }
)

fig14.update_layout(showlegend=False)

st.plotly_chart(
    style_chart(fig14),
    use_container_width=True
)

st.success(
    "Free delivery increased night orders per assigned user "
    f"by {experiment_lift:.2f}%. The difference is statistically "
    "significant under Welch's t-test."
)

st.info(
    "Experiment limitation: Increased ordering during free "
    "delivery does not establish whether customers will "
    "continue ordering after the incentive is removed."
)

st.divider()


st.divider()

st.header("Advanced Experiment Insights")

st.caption(
    "Full eight-week experiment analysis, "
    "independent of sidebar filters."
)

weekly_exp = pd.read_csv(
    DATA_DIR / "weekly_experiment.csv"
)

fig_novelty = px.line(
    weekly_exp,
    x="week",
    y="Lift (%)",
    markers=True,
    title="Weekly Free Delivery Lift - Novelty Effect",
    color_discrete_sequence=["#A78BFA"]
)

fig_novelty.add_hline(
    y=0, line_dash="dash"
)

fig_novelty.update_xaxes(dtick=1)

st.plotly_chart(
    style_chart(fig_novelty),
    use_container_width=True
)

a, b, c = st.columns(3)

a.metric("Week 1 Lift", "36.57%")
b.metric("Week 8 Lift", "-0.03%")
c.metric("Additional Loss per User", "₹19.17")

st.warning(
    "The initial free-delivery demand lift almost "
    "disappeared by Week 8, suggesting a novelty effect."
)

st.subheader("Statistical Significance")

stats = pd.read_csv(
    DATA_DIR / "statistical_results.csv",
    index_col=0
)

stats["P-value"] = stats["P-value"].map(
    lambda p: f"{p:.3e}"
)

st.dataframe(
    stats.round(4),
    use_container_width=True
)

st.subheader("Experiment Unit Economics")

economics = pd.read_csv(
    DATA_DIR / "experiment_economics.csv"
)

st.dataframe(
    economics.round(2),
    hide_index=True,
    use_container_width=True
)

st.subheader("95% Confidence Intervals")

ratio_ci = pd.read_csv(
    DATA_DIR / "ratio_confidence_intervals.csv"
)

st.dataframe(
    ratio_ci.round(2),
    hide_index=True,
    use_container_width=True
)

st.info(
    "Free delivery significantly increased ordering "
    "frequency, but did not significantly improve "
    "conversion or average order value. Allocated "
    "contribution margin declined significantly."
)



st.divider()

st.header("Bonus 1 | Daytime Shopping Behaviour")

st.caption(
    "Full-period customer analysis, independent of sidebar filters."
)

day_behaviour = pd.read_csv(
    DATA_DIR / "daytime_behaviour.csv"
)

day_comparison = pd.read_csv(
    DATA_DIR / "daytime_comparison.csv"
)

a, b, c = st.columns(3)

a.metric("Night Customers", "8,968")
b.metric("Daytime Ordering Lift", "0.05%")
c.metric("P-value", "0.9602")

fig_day = px.bar(
    day_behaviour,
    x="customer_type",
    y="avg_day_orders",
    color="customer_type",
    text_auto=".4f",
    title="Average Daytime Orders by Customer Type"
)

st.plotly_chart(
    style_chart(fig_day),
    use_container_width=True
)

fig_pre_post = px.bar(
    day_comparison,
    x="customer_type",
    y=["pre_launch_avg", "post_launch_avg"],
    barmode="group",
    title="Daytime Behaviour Before and After Launch"
)

st.plotly_chart(
    style_chart(fig_pre_post),
    use_container_width=True
)

st.subheader("Randomised Daytime Spillover Test")

spillover = pd.read_csv(
    DATA_DIR / "daytime_spillover.csv",
    index_col=0
)

st.dataframe(
    spillover.round(4),
    use_container_width=True
)

st.info(
    "No statistically significant increase in daytime "
    "ordering was detected. The observational comparison "
    "does not establish causation."
)



st.divider()

st.header("Bonus 2 | Four-Week Night Demand Forecast")

st.caption(
    "Full historical demand forecast, independent of sidebar filters."
)

forecast_data = pd.read_csv(
    DATA_DIR / "night_demand_forecast.csv",
    parse_dates=["date"]
)

forecast_scores = pd.read_csv(
    DATA_DIR / "forecast_validation.csv"
)

weekly_predictions = pd.read_csv(
    DATA_DIR / "weekly_forecast.csv"
)

historical_demand = df[
    df["period"] == "Night"
].groupby("date").size().reset_index(name="orders")

a, b, c = st.columns(3)

a.metric(
    "Predicted 28-Day Demand",
    f"{forecast_data['predicted_orders'].sum():,}"
)

b.metric("Weekly Demand", "3,668")
c.metric("Model MAE", "23.40 orders")

fig_forecast = go.Figure()

fig_forecast.add_trace(go.Scatter(
    x=historical_demand["date"],
    y=historical_demand["orders"],
    name="Historical Demand",
    line=dict(color="#A78BFA")
))

fig_forecast.add_trace(go.Scatter(
    x=forecast_data["date"],
    y=forecast_data["upper_estimate"],
    line=dict(width=0),
    showlegend=False
))

fig_forecast.add_trace(go.Scatter(
    x=forecast_data["date"],
    y=forecast_data["lower_estimate"],
    fill="tonexty",
    fillcolor="rgba(52,211,153,0.18)",
    line=dict(width=0),
    name="Estimated Uncertainty Range"
))

fig_forecast.add_trace(go.Scatter(
    x=forecast_data["date"],
    y=forecast_data["predicted_orders"],
    name="Forecast Demand",
    line=dict(color="#34D399", dash="dash")
))

fig_forecast.update_layout(
    title="Historical and Forecast Night Demand",
    xaxis_title="Date",
    yaxis_title="Night Orders"
)

st.plotly_chart(
    style_chart(fig_forecast),
    use_container_width=True
)

left, right = st.columns(2)

with left:
    st.subheader("Model Validation")
    st.dataframe(
        forecast_scores.round(2),
        hide_index=True,
        use_container_width=True
    )

with right:
    st.subheader("Weekly Forecast")
    st.dataframe(
        weekly_predictions,
        hide_index=True,
        use_container_width=True
    )

st.info(
    "The weekday-average model performed better on the "
    "14-day holdout. Forecasts assume similar operating "
    "conditions. Uncertainty ranges are approximate, "
    "based on historical forecast errors."
)

st.download_button(
    "Download Demand Forecast",
    forecast_data.to_csv(index=False),
    "night_demand_forecast.csv",
    "text/csv"
)



st.divider()

st.header("Bonus 3 | Ask the Data")

st.caption(
    "Interactive data assistant using verified calculations. "
    "Supports common business questions and sidebar filters."
)

with st.expander("Example questions", expanded=True):
    st.markdown("""
    - How many orders were delivered?
    - What is the total GMV?
    - What is the average order value?
    - Is night delivery profitable?
    - Which city has the worst night profitability?
    - What is the customer repeat rate?
    - What is the on-time delivery rate?
    - Did free delivery work?
    - What is the demand forecast?
    - Do night customers order more during the day?
    """)

def answer_question(question, data):

    q = question.lower().strip()

    if "forecast" in q or "predict" in q:
        return (
            "The four-week forecast predicts 14,672 night "
            "orders, or 3,668 per week. "
            "This is based on the full historical dataset."
        )

    if "daytime" in q or "during the day" in q:
        return (
            "Night customers placed only 0.05% more daytime "
            "orders than non-night customers. "
            "The difference is not statistically significant "
            "(p = 0.9602). Full-period analysis."
        )

    if "free delivery" in q or "experiment" in q:
        return (
            "Free delivery increased night orders per assigned "
            "user by 14.85%, but reduced allocated contribution "
            "by ₹19.17 per assigned user. "
            "The lift fell to almost zero by Week 8. "
            "Full-period experiment analysis."
        )

    if "worst" in q or "best" in q:

        night = data[data["period"] == "Night"]

        if night.empty:
            return "No night orders match the selected filters."

        city_margin = night.groupby(
            "city"
        )["contribution_margin"].mean()

        city = (
            city_margin.idxmin()
            if "worst" in q
            else city_margin.idxmax()
        )

        return (
            f"{city} has a night contribution margin of "
            f"₹{city_margin[city]:.2f} per order "
            "under the selected filters."
        )

    if "repeat" in q or "retention" in q:

        counts = data.groupby("customer_id").size()
        rate = (counts >= 2).mean() * 100

        return (
            f"The repeat customer rate is {rate:.2f}% "
            "within the selected filters. This measures "
            "customers with at least two delivered orders."
        )

    if "on-time" in q or "on time" in q:
        return (
            f"The on-time delivery rate is "
            f"{data['on_time'].mean()*100:.2f}%."
        )

    if "refund" in q:
        rate = (
            data["refund_amount"].sum() /
            data["gmv"].sum()
        ) * 100

        return f"Refunded GMV is {rate:.2f}%."

    if "aov" in q or "average order value" in q:
        return (
            f"The average order value is "
            f"₹{data['gmv'].mean():,.2f}."
        )

    if "profit" in q or "margin" in q or "loss" in q:

        subset = data

        if "night" in q:
            subset = data[data["period"] == "Night"]

        if subset.empty:
            return "No matching orders are available."

        total = subset["contribution_margin"].sum()
        average = subset["contribution_margin"].mean()

        return (
            f"Total contribution: ₹{total:,.2f}. "
            f"Contribution per order: ₹{average:,.2f}. "
            "Store costs use their original allocation."
        )

    if "gmv" in q or "sales" in q:

        column = "net_gmv" if "net" in q else "gmv"
        label = "Net GMV" if column == "net_gmv" else "Gross GMV"

        return (
            f"{label} is ₹{data[column].sum():,.2f} "
            "under the selected filters."
        )

    if "orders" in q or "order count" in q:

        subset = data

        if "night" in q:
            subset = data[data["period"] == "Night"]

        elif "day" in q:
            subset = data[data["period"] == "Day"]

        return f"There are {len(subset):,} delivered orders."

    return (
        "I cannot reliably answer that question. "
        "Please try one of the supported example questions "
        "and use the sidebar to select a city, week, "
        "hour band or experiment group."
    )

st.info(
    "This is a rule-based conversational analytics assistant, "
    "not a generative AI model. Unsupported questions are "
    "rejected rather than answered with invented figures."
)


chat_scope = st.radio(
    "Choose data scope",
    ["Complete Dataset", "Selected Dashboard Filters"],
    horizontal=True
)

chat_data = (
    df if chat_scope == "Complete Dataset"
    else filtered
)

st.caption(
    f"Current data scope: {chat_scope} | "
    f"{len(chat_data):,} delivered orders"
)

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if st.button("Clear Chat"):
    st.session_state.chat_history = []

for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.write(message["content"])

question = st.chat_input(
    "Ask another business question..."
)

if question:

    response = answer_question(question, chat_data)

    response += f" (Data scope: {chat_scope})"

    st.session_state.chat_history.append({
        "role": "user",
        "content": question
    })

    st.session_state.chat_history.append({
        "role": "assistant",
        "content": response
    })

    st.rerun()


# Executive business recommendations

st.header("Strategic Insights & Recommendations")

st.caption(
    "Executive recommendations based on the complete "
    "eight-week post-launch analysis."
)

st.warning(
    "Recommended Decision: Continue Night Owl as a "
    "controlled pilot, but do not expand it immediately."
)

c1, c2, c3 = st.columns(3)

c1.metric(
    "Night Contribution Loss",
    "₹6.32 L"
)

c2.metric(
    "Loss per Night Order",
    "₹21.52"
)

c3.metric(
    "Free Delivery Demand Lift",
    "+14.85%"
)

st.subheader("Key Business Findings")

with st.expander("1. Financial Sustainability", expanded=True):

    st.markdown("""
    - Day deliveries earn ₹97.17 per order.
    - Night deliveries lose ₹21.52 per order.
    - Night store operating costs average ₹70.23 per order.
    - Night delivery requires cost optimization before expansion.
    """)

with st.expander("2. Customer Demand and Retention"):

    st.markdown("""
    - Night deliveries account for 16.89% of post-launch orders.
    - 85.72% of night customers placed at least two night orders.
    - Free delivery increased night orders per assigned user
      by 14.85%.
    - Long-term retention after removing incentives remains
      unverified.
    """)

with st.expander("3. Operational Performance"):

    st.markdown("""
    - Night on-time delivery is 80.31%, compared with
      66.58% during the day.
    - Night refund rate is 2.72%, compared with 1.81%
      during the day.
    - Hyderabad has the weakest night contribution margin,
      losing ₹52.14 per order.
    """)

st.subheader("Recommended Action Plan")

action_plan = pd.DataFrame({
    "Priority": [
        "High", "High", "High", "Medium", "Medium"
    ],
    "Recommended Action": [
        "Optimize night store operating costs",
        "Review Hyderabad night operations",
        "Test targeted delivery incentives",
        "Investigate higher night refund rates",
        "Measure retention after incentives end"
    ],
    "Success Metric": [
        "Contribution margin per order",
        "City-level night profitability",
        "Incremental contribution per assigned user",
        "Refunded GMV percentage",
        "Post-incentive repeat rate"
    ]
})

st.dataframe(
    action_plan,
    hide_index=True,
    use_container_width=True
)

st.subheader("Final Management Recommendation")

st.markdown("""
Night Owl demonstrates meaningful customer demand and strong
repeat ordering. However, its current unit economics are
negative.

Management should prioritize operational cost reduction,
city-specific optimization and targeted incentives before
considering large-scale expansion.

The next experiment should evaluate both customer retention
and incremental profitability rather than order volume alone.
""")

st.divider()

# Business questions and answers

st.header("Business Questions & Answers")

st.caption(
    "Validated answers to all 12 business questions, "
    "with supporting Python queries for reproducibility. "
    "Results represent the complete analysis period "
    "specified for each question."
)

answers = pd.read_csv(
    DATA_DIR / "business_answers.csv"
)

c1, c2, c3 = st.columns(3)

c1.metric("Questions Answered", len(answers))

c2.metric("Duplicate Rows Removed", "3,702")

c3.metric("UTC Timestamps Identified", "102,224")

st.dataframe(
    answers,
    hide_index=True,
    use_container_width=True,
    height=460
)

st.subheader("Explore Individual Answers")

selected_question = st.selectbox(
    "Select a Business Question",
    answers["Business Question"].tolist()
)

selected_answer = answers[
    answers["Business Question"] == selected_question
].iloc[0]

st.markdown("**Answer**")

st.write(selected_answer["Answer"])

st.markdown("**Supporting Python Query**")

st.code(
    selected_answer["Query"],
    language="python"
)

st.download_button(
    label="Download All Business Answers (CSV)",
    data=answers.to_csv(index=False).encode("utf-8"),
    file_name="Zippto_Business_Answers.csv",
    mime="text/csv"
)

st.divider()

st.header("About This Project")

st.markdown("""
**Project:** Zippto Night Owl Analytics

**Developed by:** Bhoomi Sail

**Tools:** Python, Pandas, NumPy, SciPy, Matplotlib,
Plotly, Streamlit and Jupyter Notebook.

**Objective:** Evaluate the financial sustainability,
operational performance and customer behaviour of
the Night Owl delivery initiative.

**Methodology:** Data cleaning, exploratory data analysis,
unit economics, randomized experiment evaluation
and interactive business intelligence.
""")

st.caption(
    "India AI Open | Data Analyst Challenge | 2026"
)
