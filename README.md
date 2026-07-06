# Insurance Claims & Complaints Intelligence

An end-to-end data analytics project that transforms raw insurance complaint data into actionable operational insights. This project builds a reusable ETL pipeline, constructs an analytical star schema, and investigates complaint processing efficiency, operational bottlenecks, and customer satisfaction drivers to help improve complaint resolution and customer loyalty.

> **Business Objective:** Help X-Insurance identify process bottlenecks, reduce complaint resolution time, and improve customer satisfaction through data-driven decision making.

---

## Project Overview

Insurance companies handle thousands of customer complaints across multiple products, channels, brokers, and regions. While operational data is often available, identifying why complaints remain unresolved, which issues generate the most dissatisfied customers, and where operational inefficiencies occur is significantly more challenging.

This project simulates the role of an **Operations Data Analyst** at a fictional insurance company, **X-Insurance**. Starting from a normalized operational database stored in Excel, I designed an end-to-end analytics workflow that:

- Validates and cleans raw operational data
- Builds an analysis-ready star schema through a reusable ETL pipeline
- Engineers business-focused metrics such as processing time and complaint status duration
- Analyzes complaint operations through executive business questions
- Produces insights and recommendations to improve operational performance and customer satisfaction

---

## Business Objectives

The project aims to answer questions such as:

- How long does it take to resolve customer complaints?
- Which complaint categories generate the highest customer dissatisfaction?
- Which brokers and distribution channels resolve complaints most effectively?
- Where do complaints spend the most time during the resolution process?
- Which customer segments are more likely to submit urgent complaints?
- Which products generate the highest complaint volume?

These analyses support operational improvement initiatives focused on reducing processing time and increasing customer satisfaction.

---

## Dataset

The raw dataset consists of **12 normalized tables** representing operational insurance complaint data.

### Fact Tables

- Complains Data
- Status History Data

### Dimension Tables

- Customers
- Brokers
- Products
- Categories
- Priorities
- Statuses
- Sources
- Types
- Regions
- State Regions

The ETL process joins these tables into an analytical model optimized for reporting and analysis.

---

## Project Architecture

```
insurance_customer_complaints/
│
├── data/
│   ├── raw/
│   │   └── insurance_complain.xlsx
│   │
│   └── processed/
│       ├── complaints_fact_wide.parquet
│       ├── complaints_fact_wide.csv
│       ├── status_history_long.parquet
│       └── status_history_long.csv
│
├── notebook/
│   ├── data_cleaning.ipynb
│   └── golden_questions.ipynb
│
├── src/
│   └── etl.py
│
├── README.md
├── requirements.txt
└── LICENSE
```

---

## ETL Pipeline

The reusable ETL pipeline (`src/etl.py`) performs the following transformations:

- Loads all source tables from the Excel workbook
- Validates primary key uniqueness
- Checks referential integrity across dimensions
- Standardizes category descriptions
- Builds a denormalized complaint fact table
- Creates complaint status history for process analysis
- Engineers business metrics including:
  - ProcessingTimeDays
  - Complaint duration by status
  - Customer age
  - Open complaint indicator
  - Duration anomaly flag

The pipeline exports analysis-ready datasets in both **CSV** and **Parquet** formats.

---

## Data Quality & Cleaning

Rather than treating all missing values equally, the ETL preserves business meaning throughout the transformation process.

Key cleaning decisions include:

- Keeping missing `CompletionDate` values to represent open complaints
- Creating an explicit `is_open` flag instead of imputing dates
- Treating missing `ClientSatisfaction` as **Not Yet Rated (N/A)**
- Standardizing category descriptions by removing whitespace inconsistencies
- Validating primary keys before joins
- Preventing row duplication through join assertions
- Flagging inconsistent status history dates instead of silently removing records

---

## Business Analysis

The analysis investigates operational performance through ten business questions covering:

- Complaint processing efficiency
- Customer dissatisfaction drivers
- Broker performance
- Complaint backlog
- Geographic complaint distribution
- Reimbursement analysis
- Complaint source efficiency
- Complaint journey bottlenecks
- Product complaint hotspots
- Customer segmentation

Each analysis combines statistical summaries, visualizations, and business interpretation to produce actionable recommendations.

---

## Preliminary Findings

Current analyses indicate several operational patterns:

- Complaint processing times are highly right-skewed, with a small number of long-running cases driving average resolution time upward.
- Certain complaint types consistently require substantially longer processing times than others.
- Urgent complaints are not consistently resolved faster, suggesting possible routing or workflow issues.
- Dismissal-related complaint categories exhibit significantly higher customer dissatisfaction rates than the overall baseline.
- High-volume complaint categories contribute disproportionately to total dissatisfied customers despite having lower dissatisfaction rates.

---

## Technologies

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Jupyter Notebook

---

## Future Improvements

- Build an executive Power BI dashboard
- Develop an operational drill-down dashboard
- Perform predictive modeling for complaint resolution time
- Forecast complaint volumes
- Detect complaint risk using machine learning