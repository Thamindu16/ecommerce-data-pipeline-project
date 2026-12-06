# Olist E-Commerce Data Pipeline & Analytics

An end-to-end data project on the Olist Brazilian E-Commerce dataset: clean the raw CSV files with Python, load them into PostgreSQL, run the pipeline with an Apache Airflow DAG in Docker, analyse the data with SQL, and present the results in a Tableau dashboard.

---

## Project Overview

The pipeline cleans 9 related Olist tables, loads them into PostgreSQL in foreign-key order, and checks that every table has the same number of rows as its source file. The data is then analysed with SQL (CTEs and window functions) and visualised in Tableau.

### Business questions answered
* How do revenue and order volume change month by month?
* Which product categories bring in the most revenue?
* Which payment methods do customers use most?

---

## Dataset

* **Source:** [Olist Brazilian E-Commerce Dataset on Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
* **Tables:** 9 related tables (orders, order items, payments, reviews, customers, sellers, products, geolocation, category translation)
* The raw CSV files are not included in this repository. Download them from Kaggle and place them in `data/raw/`.

---

## Tech Stack

* **Data cleaning and loading:** Python, Pandas, SQLAlchemy
* **Database:** PostgreSQL 16 (with pgAdmin) 
* **Orchestration and containers:** Apache Airflow 2.10, Docker Compose
* **SQL analysis:** 6 queries using CTEs and window functions
* **Visualisation:** Tableau Public

---

## Pipeline

The Airflow DAG `olist_etl_pipeline` runs four tasks in order:

1. **clean_data:** removes duplicate rows, converts timestamp columns, fills missing product values, and averages the geolocation data per zip code prefix.
2. **truncate_tables:** empties the tables first, so running the DAG again does not create duplicate rows.
3. **load_data:** loads the cleaned CSV files into PostgreSQL.
4. **validate_row_counts:** compares the row count of every table with its cleaned CSV file and fails the run if they differ.

The DAG is triggered manually from the Airflow web page.

---

## Key Findings

* **Top categories by revenue:** health & beauty, watches & gifts, and bed bath table.
* **Payments:** credit card was the most used payment method.
* **Monthly trend:** the drop in the most recent month comes from incomplete data in the dataset, not from a real fall in sales.

---

## Interactive Tableau Dashboard

* **Live dashboard:** [View on Tableau Public](https://public.tableau.com/views/OlistE-CommercePerformanceDashboard_17924261483450/E-CommercePerformanceDashboard?:language=en-GB&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link)
* Shows top product categories, monthly sales trends and payment method breakdowns, with cross-filtering between charts.

![Olist E-Commerce Dashboard Preview](dashboard_preview.png)

---

## Project Structure

```text
├── dags/                  # Airflow DAG (olist_etl_dag.py)
├── data/                  # raw/ and processed/ CSV files (not committed)
├── notebooks/             # Data profiling notebook
├── sql/                   # Table schema and analysis queries
├── src/                   # clean_data.py and load_data.py
├── docker-compose.yml     # PostgreSQL, pgAdmin and Airflow services
├── requirements.txt
├── dashboard_preview.png  # Dashboard screenshot
└── README.md
```

---

## How to Run

1. Download the dataset from Kaggle and put the CSV files in `data/raw/`.
2. Clone this repository.
3. Create a `.env` file in the project folder with these values (use your own):
   ```text
   POSTGRES_USER=...
   POSTGRES_PASSWORD=...
   POSTGRES_DB=...
   POSTGRES_PORT=5432
   PGADMIN_DEFAULT_EMAIL=...
   PGADMIN_DEFAULT_PASSWORD=...
   PGADMIN_PORT=5050
   ```
4. Start the services (the schema in `sql/create_tables.sql` is created automatically on the first start):
   ```bash
   docker compose up -d
   ```
5. Get the Airflow admin password (the username is `admin`):
   ```bash
   docker compose exec airflow cat /opt/airflow/standalone_admin_password.txt
   ```
6. Open `http://localhost:8080`, log in, and trigger the `olist_etl_pipeline` DAG. When all four tasks are green, the data is in PostgreSQL.
7. Explore the data with pgAdmin (`http://localhost:5050`) or the queries in `sql/`.

To run the steps without Airflow, install `requirements.txt` and run `python src/clean_data.py` and then `python src/load_data.py`.

---

## Limitations

* Airflow runs as a single local container with a manual trigger. This is a learning setup, not a production deployment.
* Some revenue queries join order items with payments. Orders paid in several instalments can be counted more than once, so check totals before relying on them.
* Product category names are in Portuguese. Use the translation table for English names.
* There are no automated data-quality checks besides the row-count validation.

---

## Author

- **Name:** H.M. Thamindu Kavinda Dinujaya
- **Role:** Data Science Undergraduate, Sri Lanka Technology Campus
- **Profiles:** [LinkedIn](https://www.linkedin.com/in/thamindu-kavinda) | [Portfolio](https://thamindu16.github.io/My-Portfolio/)
