"""
CRM data loading and query helpers.
Uses CSV data only; no external DB or API.
"""
from pathlib import Path
import pandas as pd

OPEN_STAGES = {"Qualification", "Discovery", "Proposal", "Negotiation"}


def _data_path() -> Path:
    return Path(__file__).resolve().parent.parent / "data" / "crm"


def load_accounts() -> pd.DataFrame:
    p = _data_path() / "accounts.csv"
    if not p.exists():
        return pd.DataFrame()
    return pd.read_csv(p)


def load_opportunities() -> pd.DataFrame:
    p = _data_path() / "opportunities.csv"
    if not p.exists():
        return pd.DataFrame()
    return pd.read_csv(p)


def load_activities() -> pd.DataFrame:
    p = _data_path() / "activities.csv"
    if not p.exists():
        return pd.DataFrame()
    return pd.read_csv(p)


def get_pipeline_by_stage() -> pd.DataFrame:
    opps = load_opportunities()
    if opps.empty:
        return pd.DataFrame()
    return opps.groupby("stage", as_index=False).agg(
        count=("opportunity_id", "count"),
        total_amount=("amount", "sum"),
    ).sort_values("total_amount", ascending=False)


def get_pipeline_by_region() -> pd.DataFrame:
    opps = load_opportunities()
    if opps.empty:
        return pd.DataFrame()
    return opps.groupby("region", as_index=False).agg(
        count=("opportunity_id", "count"),
        total_amount=("amount", "sum"),
    ).sort_values("total_amount", ascending=False)


def get_top_opportunities(n: int = 5, region: str | None = None) -> pd.DataFrame:
    opps = load_opportunities()
    if opps.empty:
        return pd.DataFrame()
    # Exclude closed
    opps = opps[opps["stage"].isin(OPEN_STAGES)]
    if region:
        opps = opps[opps["region"] == region]
    return opps.nlargest(n, "amount")[
        ["name", "account_id", "stage", "amount", "region", "owner"]
    ]


def get_top_accounts(n: int = 5) -> pd.DataFrame:
    accounts = load_accounts()
    if accounts.empty or "arr" not in accounts.columns:
        return pd.DataFrame()
    return accounts.nlargest(n, "arr")[["account_id", "account_name", "region", "industry", "arr"]]


def get_pipeline_by_manager() -> pd.DataFrame:
    opps = load_opportunities()
    if opps.empty or "owner_manager" not in opps.columns:
        return pd.DataFrame()
    opps = opps[opps["stage"].isin(OPEN_STAGES)]
    return opps.groupby("owner_manager", as_index=False).agg(
        count=("opportunity_id", "count"),
        total_amount=("amount", "sum"),
    ).sort_values("total_amount", ascending=False)


def get_pipeline_by_segment() -> pd.DataFrame:
    opps = load_opportunities()
    if opps.empty or "owner_segment" not in opps.columns:
        return pd.DataFrame()
    opps = opps[opps["stage"].isin(OPEN_STAGES)]
    return opps.groupby("owner_segment", as_index=False).agg(
        count=("opportunity_id", "count"),
        total_amount=("amount", "sum"),
    ).sort_values("total_amount", ascending=False)


def get_pipeline_by_owner(top_n: int = 15) -> pd.DataFrame:
    opps = load_opportunities()
    if opps.empty:
        return pd.DataFrame()
    opps = opps[opps["stage"].isin(OPEN_STAGES)]
    df = opps.groupby("owner", as_index=False).agg(
        count=("opportunity_id", "count"),
        total_amount=("amount", "sum"),
    ).sort_values("total_amount", ascending=False)
    return df.head(top_n)


def get_crm_summary() -> dict:
    accounts = load_accounts()
    opps = load_opportunities()
    open_opps = opps[opps["stage"].isin(OPEN_STAGES)]
    pipeline_sum = open_opps["amount"].sum()
    return {
        "total_accounts": int(len(accounts)),
        "total_open_pipeline": int(pipeline_sum) if hasattr(pipeline_sum, "__int__") else pipeline_sum,
        "open_opportunities": int(len(open_opps)),
        "regions": list(accounts["region"].unique()) if not accounts.empty else [],
    }
