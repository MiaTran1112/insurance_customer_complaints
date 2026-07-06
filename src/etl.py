"""
ETL for X-Insurance Complaints Intelligence project.

Loads all 12 sheets from data/raw/insurance_complain.xlsx, builds the star-schema
join, computes derived fields (ProcessingTime, is_open flag), and writes two
analysis-ready datasets to data/processed/:

    1. complaints_fact_wide.parquet  -- one row per complaint, fully denormalized
    2. status_history_long.parquet   -- one row per status-transition event,
                                         with duration_days to the next status

Run from the project root:
    python src/etl.py
"""

import pandas as pd
from pathlib import Path

RAW_PATH = Path("data/raw/insurance_complain.xlsx")
OUT_DIR = Path("data/processed")


def load_raw_tables(path: Path = RAW_PATH) -> dict[str, pd.DataFrame]:
    """Load every sheet into a dict keyed by sheet name."""
    xls = pd.ExcelFile(path)
    return {name: pd.read_excel(xls, sheet_name=name) for name in xls.sheet_names}


def _rename_dim(df: pd.DataFrame, id_col: str, desc_col: str, prefix: str) -> pd.DataFrame:
    """Rename a simple ID/Description dimension table so joined columns don't collide."""
    return df.rename(columns={id_col: id_col, desc_col: f"{prefix}Description"})


def build_fact_wide(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Join Complains Data (fact) to every dimension table -> one wide analysis table."""

    fact = tables["Complains Data"].copy()
    n0 = len(fact)

    # --- simple ID/Description dimensions ---
    simple_dims = {
        "ComplainPriorityID": ("Priorities", "Priority"),
        "ComplainTypeID": ("Types", "Type"),
        "ComplainSourceID": ("Sources", "Source"),
        "ComplainCategoryID": ("Categories", "Category"),
        "ComplainStatusID": ("Statuses", "Status"),
    }
    for fk_col, (sheet, prefix) in simple_dims.items():
        dim = tables[sheet][["ID", "Description"]].rename(
            columns={"ID": fk_col, "Description": f"{prefix}Description"}
        )
        dim[f"{prefix}Description"] = dim[f"{prefix}Description"].str.strip()
        fact = fact.merge(dim, on=fk_col, how="left")
        assert len(fact) == n0, f"Row count changed after joining {sheet}"

    # --- Brokers ---
    brokers = tables["Brokers"][
        ["BrokerID", "BrokerCode", "BrokerFullName", "DistributionNetwork", "DistributionChannel", "CommissionScheme"]
    ]
    fact = fact.merge(brokers, on="BrokerID", how="left")
    assert len(fact) == n0, "Row count changed after joining Brokers"

    # --- Products ---
    products = tables["Products"][["ProductID", "ProductCategory", "ProductSubCategory", "Product"]]
    fact = fact.merge(products, on="ProductID", how="left")
    assert len(fact) == n0, "Row count changed after joining Products"

    # --- Customers -> Regions -> State Regions (two-hop chain) ---
    customers = tables["Customers"].copy()
    customers["Age"] = (
        (pd.Timestamp.today() - pd.to_datetime(customers["BirthDate"])).dt.days // 365
    )
    fact = fact.merge(
        customers[["CustomerID", "Gender", "ParticipantType", "MaritalStatus", "RegionID", "Age"]],
        on="CustomerID",
        how="left",
    )
    assert len(fact) == n0, "Row count changed after joining Customers"

    regions = tables["Regions"][
        ["id", "name", "county", "state_code", "state", "population", "median_income", "latitude", "longitude"]
    ].rename(columns={"id": "RegionID", "name": "RegionName"})
    fact = fact.merge(regions, on="RegionID", how="left")
    assert len(fact) == n0, "Row count changed after joining Regions"

    state_regions = tables["State Regions"].rename(
        columns={"State Code": "state_code", "State": "StateFullName", "Region": "BroadRegion"}
    )
    fact = fact.merge(state_regions[["state_code", "BroadRegion"]], on="state_code", how="left")
    assert len(fact) == n0, "Row count changed after joining State Regions"

    # --- Derived fields ---
    fact["ComplainDate"] = pd.to_datetime(fact["ComplainDate"])
    fact["CompletionDate"] = pd.to_datetime(fact["CompletionDate"])
    fact["is_open"] = fact["CompletionDate"].isna()
    fact["ProcessingTimeDays"] = (fact["CompletionDate"] - fact["ComplainDate"]).dt.days

    # ClientSatisfaction: make the "not yet rated" state explicit rather than NaN
    fact["ClientSatisfaction"] = fact["ClientSatisfaction"].fillna("N/A")

    return fact


def build_status_history_long(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Reshape Status History Data into an event-duration table:
    one row per (complaint, status), with days spent in that status
    before moving to the next one.

    For the LAST recorded status of a complaint:
      - if the complaint is still open (no CompletionDate) -> duration counts
        up to today (this is the live backlog signal for Q4).
      - if the complaint is closed -> duration counts up to its CompletionDate,
        not today, so long-closed complaints don't show fake multi-year bottlenecks.

    NOTE: only ~31% of complaints have any Status History rows at all
    (9,495 of 13,846 have none). Q4/Q8 results based on this table describe
    that subset, not the full complaint population -- call this out in the report.
    """
    hist = tables["Status History Data"].copy()
    hist["StatusDate"] = pd.to_datetime(hist["StatusDate"])

    statuses = tables["Statuses"].rename(columns={"ID": "ComplaintStatusID", "Description": "StatusDescription"})
    hist = hist.merge(statuses, on="ComplaintStatusID", how="left")

    # bring in each complaint's open/closed state and completion date
    fact_dates = tables["Complains Data"][["ID", "CompletionDate"]].rename(columns={"ID": "ComplaintID"})
    fact_dates["CompletionDate"] = pd.to_datetime(fact_dates["CompletionDate"])
    hist = hist.merge(fact_dates, on="ComplaintID", how="left")

    hist = hist.sort_values(["ComplaintID", "StatusDate"]).reset_index(drop=True)

    # next status date within the same complaint -> duration in the current status
    hist["NextStatusDate"] = hist.groupby("ComplaintID")["StatusDate"].shift(-1)
    is_last_event = hist["NextStatusDate"].isna()
    hist["is_current_status"] = is_last_event

    is_open = hist["CompletionDate"].isna()
    # last status of an OPEN complaint -> duration runs to today
    fill_today = is_last_event & is_open
    hist.loc[fill_today, "NextStatusDate"] = pd.Timestamp.today().normalize()
    # last status of a CLOSED complaint -> duration runs to its completion date
    fill_completion = is_last_event & ~is_open
    hist.loc[fill_completion, "NextStatusDate"] = hist.loc[fill_completion, "CompletionDate"]

    hist["DurationDays"] = (hist["NextStatusDate"] - hist["StatusDate"]).dt.days
    hist = hist.drop(columns=["CompletionDate"])

    # Data quality note: ~473 rows have CompletionDate earlier than the last logged
    # status change date (source system inconsistency between the two fact tables).
    # Flag rather than silently drop, and clip to 0 for aggregation purposes.
    hist["duration_anomaly"] = hist["DurationDays"] < 0
    hist["DurationDays"] = hist["DurationDays"].clip(lower=0)

    return hist


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tables = load_raw_tables()

    fact_wide = build_fact_wide(tables)
    status_long = build_status_history_long(tables)

    fact_wide.to_parquet(OUT_DIR / "complaints_fact_wide.parquet", index=False)
    fact_wide.to_csv(OUT_DIR / "complaints_fact_wide.csv", index=False)

    status_long.to_parquet(OUT_DIR / "status_history_long.parquet", index=False)
    status_long.to_csv(OUT_DIR / "status_history_long.csv", index=False)

    print(f"complaints_fact_wide: {fact_wide.shape}")
    print(f"status_history_long:  {status_long.shape}")
    print(f"Open complaints (CompletionDate is null): {fact_wide['is_open'].sum()}")
    print(f"ClientSatisfaction breakdown:\n{fact_wide['ClientSatisfaction'].value_counts()}")


if __name__ == "__main__":
    main()