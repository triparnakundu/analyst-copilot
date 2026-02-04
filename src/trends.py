"""
Trend detection helpers: compute simple MoM pipeline deltas and generate summaries.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px

from .agent import complete
from .crm import load_opportunities


def _prepare_opportunities() -> pd.DataFrame:
    opps = load_opportunities()
    if opps.empty or "close_date" not in opps.columns:
        return pd.DataFrame()
    df = opps.copy()
    df["close_date"] = pd.to_datetime(df["close_date"], errors="coerce")
    df = df.dropna(subset=["close_date"])
    df["close_month"] = df["close_date"].dt.to_period("M").astype(str)
    return df


def compute_trend_metrics() -> dict:
    df = _prepare_opportunities()
    if df.empty:
        return {}
    monthly = (
        df.groupby("close_month", as_index=False)["amount"]
        .sum()
        .sort_values("close_month")
    )
    by_region = (
        df.groupby(["close_month", "region"], as_index=False)["amount"]
        .sum()
        .sort_values("close_month")
    )
    last_two = monthly.tail(2)
    delta = None
    if len(last_two) == 2:
        delta = last_two["amount"].iloc[1] - last_two["amount"].iloc[0]
    top_regions = (
        by_region.groupby("region")["amount"].sum().sort_values(ascending=False).head(3)
    )
    return {
        "monthly": monthly,
        "by_region": by_region,
        "delta": delta,
        "top_regions": top_regions,
    }


def trend_summary(question: str = "Summarize recent pipeline trends.") -> str:
    metrics = compute_trend_metrics()
    if not metrics:
        return "Trend data unavailable."
    monthly_table = metrics["monthly"].tail(6).to_markdown(index=False)
    system = (
        "You are an analytics assistant. Use the monthly pipeline totals to summarize trends, "
        "call out acceleration/slowdowns, and suggest one follow-up analysis."
    )
    prompt = f"{question}\n\nRecent monthly totals:\n{monthly_table}"
    return complete(prompt, system=system)


def monthly_trend_chart():
    metrics = compute_trend_metrics()
    if not metrics:
        return None
    df = metrics["monthly"]
    fig = px.line(df, x="close_month", y="amount", markers=True, title="Pipeline by close month")
    fig.update_layout(margin=dict(t=40))
    return fig
