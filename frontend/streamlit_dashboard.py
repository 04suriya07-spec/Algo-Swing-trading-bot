"""Institutional-style Streamlit dashboard for trading system monitoring."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st


st.set_page_config(page_title="NIFTY Trading Platform", layout="wide")
st.title("NIFTY Institutional Swing Trading Dashboard")


def load_csv(path: str) -> pd.DataFrame:
    """Load CSV if available, else return empty frame."""
    file = Path(path)
    if not file.exists():
        return pd.DataFrame()
    return pd.read_csv(file)


equity = load_csv("logs/equity_curve.csv")
trades = load_csv("logs/trade_journal.csv")
signals = load_csv("logs/latest_signals.csv")
positions = load_csv("logs/open_positions.csv")

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total Trades", int(len(trades)) if not trades.empty else 0)
with col2:
    st.metric("Open Positions", int(len(positions)) if not positions.empty else 0)
with col3:
    exposure = float(positions.get("exposure_pct", pd.Series([0.0])).sum()) if not positions.empty else 0.0
    st.metric("Portfolio Exposure", f"{exposure:.2%}")

left, right = st.columns(2)
with left:
    st.subheader("Equity Curve")
    if not equity.empty and "equity" in equity.columns:
        st.line_chart(equity["equity"])
    else:
        st.info("No equity curve data available.")

with right:
    st.subheader("Drawdown")
    if not equity.empty and "drawdown" in equity.columns:
        st.area_chart(equity["drawdown"])
    else:
        st.info("No drawdown data available.")

st.subheader("Latest Signals")
st.dataframe(signals if not signals.empty else pd.DataFrame(columns=["timestamp", "strategy", "signal"]))

st.subheader("Open Positions")
st.dataframe(positions if not positions.empty else pd.DataFrame(columns=["symbol", "qty", "entry_price", "mtm"]))

st.subheader("Trade History")
st.dataframe(trades.tail(200) if not trades.empty else pd.DataFrame())
