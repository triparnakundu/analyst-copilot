"""
Download Maven Analytics CRM Sales Opportunities dataset and convert to app schema.
Source: https://maven-datasets.s3.amazonaws.com/CRM+Sales+Opportunities/CRM+Sales+Opportunities.zip
"""
import zipfile
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

MAVEN_ZIP_URL = "https://maven-datasets.s3.amazonaws.com/CRM+Sales+Opportunities/CRM+Sales+Opportunities.zip"
DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "crm"

STAGE_MAP = {
    "Prospecting": "Qualification",
    "Engaging": "Negotiation",
    "Won": "Closed Won",
    "Lost": "Closed Lost",
}


def download_and_unzip() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    with urlopen(MAVEN_ZIP_URL) as resp:
        buf = BytesIO(resp.read())
    with zipfile.ZipFile(buf) as z:
        accounts = pd.read_csv(z.open("accounts.csv"))
        pipeline = pd.read_csv(z.open("sales_pipeline.csv"))
        teams = pd.read_csv(z.open("sales_teams.csv"))
    return accounts, pipeline, teams


def convert_accounts(accounts: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({
        "account_id": accounts["account"],
        "account_name": accounts["account"],
        "region": accounts["office_location"].fillna("Unknown"),
        "industry": accounts["sector"].fillna("Unknown"),
        "arr": accounts["revenue"].fillna(0).astype(float).round(2),
    }).drop_duplicates(subset=["account_id"])


SEGMENT_BY_MANAGER = {
    "Dustin Brinkmann": "Mid-Market",
    "Melvin Marxen": "Enterprise",
    "Cara Losch": "Commercial",
    "Rocco Neubert": "Strategic",
    "Celia Rouche": "SMB",
    "Summer Sewald": "Channel",
}


def convert_opportunities(
    pipeline: pd.DataFrame, accounts: pd.DataFrame, teams: pd.DataFrame
) -> pd.DataFrame:
    region_by_account = accounts.set_index("account")["office_location"].to_dict()
    team_info = teams.set_index("sales_agent").to_dict()
    pipeline = pipeline.copy()
    pipeline["stage"] = pipeline["deal_stage"].map(STAGE_MAP).fillna(pipeline["deal_stage"])
    pipeline["region"] = pipeline["account"].map(region_by_account).fillna("Unknown")
    # Maven open deals have close_value=0; backfill with median won value per product for realistic pipeline
    won_median_by_product = pipeline[pipeline["deal_stage"] == "Won"].groupby("product")["close_value"].median()
    global_median = pipeline[pipeline["deal_stage"] == "Won"]["close_value"].median()
    open_mask = pipeline["deal_stage"].isin(["Prospecting", "Engaging"])
    pipeline.loc[open_mask, "close_value"] = pipeline.loc[open_mask, "product"].map(
        lambda p: won_median_by_product.get(p, global_median)
    )
    pipeline["owner_manager"] = pipeline["sales_agent"].map(
        lambda agent: (team_info.get("manager", {}).get(agent))
    )
    pipeline["owner_office"] = pipeline["sales_agent"].map(
        lambda agent: (team_info.get("regional_office", {}).get(agent))
    )
    pipeline["owner_segment"] = pipeline["owner_manager"].map(
        lambda manager: SEGMENT_BY_MANAGER.get(manager, "General")
    )

    return pd.DataFrame({
        "opportunity_id": pipeline["opportunity_id"],
        "account_id": pipeline["account"].fillna("Unknown"),
        "name": pipeline["product"],
        "stage": pipeline["stage"],
        "amount": pipeline["close_value"].fillna(0).astype(float),
        "region": pipeline["region"],
        "close_date": pipeline["close_date"],
        "owner": pipeline["sales_agent"],
        "owner_manager": pipeline["owner_manager"].fillna("Unknown"),
        "owner_office": pipeline["owner_office"].fillna("Unknown"),
        "owner_segment": pipeline["owner_segment"].fillna("General"),
    })


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    print("Downloading Maven CRM dataset...")
    accounts, pipeline, teams = download_and_unzip()
    print(f"  accounts: {len(accounts)}, pipeline: {len(pipeline)}, teams: {len(teams)}")
    accounts_out = convert_accounts(accounts)
    opportunities_out = convert_opportunities(pipeline, accounts, teams)
    accounts_out.to_csv(DATA_DIR / "accounts.csv", index=False)
    opportunities_out.to_csv(DATA_DIR / "opportunities.csv", index=False)
    print(f"Wrote {DATA_DIR / 'accounts.csv'} ({len(accounts_out)} rows)")
    print(f"Wrote {DATA_DIR / 'opportunities.csv'} ({len(opportunities_out)} rows)")


if __name__ == "__main__":
    main()
