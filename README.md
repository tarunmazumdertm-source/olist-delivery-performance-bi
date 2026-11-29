# GR05 — From Order to Review

**HFU AIM | Business Intelligence & Big Data | WiSe 2026/27**

## 1. Project Overview

This project analyses how delivery performance affects customer satisfaction and sales using the Brazilian Olist e-commerce dataset.

### Main Research Question

**How does delivery performance affect customer satisfaction and sales?**

The project combines data engineering, business intelligence, exploratory data analysis and predictive analytics to understand the relationship between delivery performance, customer reviews and business results.

## 2. Live Dashboard

**Explore the deployed dashboard here:**

[**Olist — Delivery Performance & Customer Satisfaction Dashboard**](https://olist-delivery-performance.streamlit.app/)

The dashboard is built with Python, Streamlit, DuckDB and Plotly. It allows users to explore the project's key business findings through interactive charts, KPIs and filters.

### What Can You See in the Dashboard?

The dashboard contains three main sections:

**1. Executive Overview**
- Key business KPIs, including GMV, eligible orders and average order value.
- Delivery performance and customer satisfaction indicators.
- Monthly business and delivery trends.
- An overview of the main project findings.

**2. Delivery Performance**
- On-time and late delivery performance.
- Delivery time and delay analysis.
- Seller dispatch performance.
- Delivery trends and comparisons across regions and states.

**3. Customer Satisfaction**
- Average review score and poor review rate.
- Review score distribution.
- Comparison of customer reviews for on-time and late orders.
- Analysis of the relationship between delivery outcomes and customer satisfaction.

### Interactive Features

Users can explore the data using:
- Date range filters.
- Customer region filters.
- State filters.
- Interactive charts and visual comparisons.

The dashboard is designed to help users understand where delivery delays occur and how delivery outcomes relate to customer satisfaction.

## 3. Dataset

**Source:** [Brazilian E-Commerce Public Dataset by Olist — Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

The dataset contains nine related CSV files covering customers, orders, order items, payments, reviews, products, sellers, geolocation and product category translations.

**Project analysis period:** 1 January 2017 – 31 August 2018.

| Population | Records |
|---|---:|
| Original source dataset | Approximately 1.55 million rows |
| Orders in project scope | 99,092 |
| Eligible orders | 97,910 |
| Valid delivered orders | 96,203 |
| Valid in-scope review rows | 98,879 |

Raw source files are not stored in this GitHub repository.

## 4. Key Business Findings

The following are the validated project KPI baselines.

| KPI | Result |
|---|---:|
| GMV | R$13,449,529.68 |
| Average Order Value | R$160.22 |
| On-time Delivery Rate | 93.21% |
| Average Delivery Time | 12.54 days |
| Average Late Delay | 10.62 days |
| Seller Dispatch Compliance | 91.06% |
| Delivery Estimate Buffer | 11.81 days |
| Average Latest Review Score | 4.09 / 5 |
| Poor Review Rate | 14.63% |
| On-time vs Late Review Score Gap | 2.02 stars |
| Repeat Customer Rate | 3.04% |

Late orders have an average latest review score of 2.27, compared with 4.29 for on-time orders.

These findings show an association, not proof of causation.

## 5. Data Architecture

The project uses a layered MySQL data architecture for data preparation and analytical modelling. The dashboard uses exported Parquet files queried through DuckDB for cloud deployment.

```text
Olist CSV Source Files
        |
        v
PSA — Persistent Staging Area
9 raw source tables
        |
        v
DWH — Data Warehouse
10 cleansed tables in 3NF
        |
        v
Data Mart
10 dimensions
4 analytical fact tables
1 model score table
3 analytical views
        |
        v
Parquet Data Export
        |
        v
DuckDB Analytics Layer
        |
        v
Streamlit BI Dashboard
Python + Plotly
```

### Dashboard Technology

| Component | Technology |
|---|---|
| Dashboard framework | Streamlit |
| Data query engine | DuckDB |
| Data storage for dashboard | Parquet |
| Data analysis | Python and Pandas |
| Visualisations | Plotly |
| Cloud deployment | Streamlit Community Cloud |
| Source code | GitHub |

## 6. Repository Structure

The repository contains the project code, SQL scripts, data exports and final dashboard deliverables.

```text
Olist_Project/
│
├── 01_data_understanding/
├── 02_data_preparation/
├── 03_data_warehouse/
├── 04_data_mart/
├── 05_data_warehouse/
├── 06_final_deliverables/
│   └── dashboard/
│       ├── app.py
│       └── requirements.txt
│
├── data/
│   └── Parquet exports
│
└── README.md
```

## 7. Project Links

- **Live Dashboard:** https://olist-delivery-performance.streamlit.app/
- **GitHub Repository:** https://github.com/tarunmazumdertm-source/olist-delivery-performance-bi
- **Original Dataset:** https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

## 8. Project Objective

The final objective is to turn raw e-commerce data into useful business insights.

The project helps explore how delivery performance relates to customer satisfaction and sales, and how businesses can use data to identify delivery issues and improve the customer experience.

**Project:** GR05 — From Order to Review  
**Programme:** HFU AIM  
**Course:** Business Intelligence & Big Data  
**Semester:** Winter Semester 2026/27