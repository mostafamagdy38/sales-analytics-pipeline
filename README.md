\# Sales Analytics Pipeline



An end-to-end data engineering project: synthetic sales data is generated with Python, transformed and loaded into a \*\*PostgreSQL star-schema data warehouse\*\* running in Docker, and visualized in an \*\*Apache Superset\*\* dashboard.



!\[Sales Analytics Dashboard](images/dashboard.png)



\## Overview



This project demonstrates the core building blocks of a modern analytics pipeline:



\- \*\*Data generation:\*\* 500 customers, 100 products and 20,000 orders created with `Faker` (reproducible with a fixed seed).

\- \*\*ETL:\*\* a Python script (pandas + SQLAlchemy) that extracts the raw CSVs, builds dimension tables (including a date dimension), resolves surrogate keys and loads the fact table.

\- \*\*Data warehouse:\*\* a PostgreSQL star schema with one fact table and three dimensions, plus a reporting view.

\- \*\*BI layer:\*\* an Apache Superset dashboard with KPIs, trends, rankings and interactive filters.



\## Architecture

![Architecture](images/architecture.png)

```

┌──────────────┐     ┌──────────────┐     ┌─────────────────────┐     ┌──────────────┐

│ generate\_    │     │ load\_        │     │ PostgreSQL          │     │ Apache       │

│ data.py      │ ──► │ warehouse.py │ ──► │ Star Schema         │ ──► │ Superset     │

│ (Faker CSVs) │     │ (ETL)        │     │ (Docker container)  │     │ Dashboard    │

└──────────────┘     └──────────────┘     └─────────────────────┘     └──────────────┘

```



\## Tech Stack



| Layer            | Technology                          |

|------------------|-------------------------------------|

| Data generation  | Python, Faker                       |

| ETL              | pandas, SQLAlchemy, psycopg2        |

| Warehouse        | PostgreSQL 16                       |

| Containerization | Docker, Docker Compose              |

| Visualization    | Apache Superset                     |



\## Data Model (Star Schema)



```

&#x20;                ┌───────────────┐

&#x20;                │ dim\_customer  │

&#x20;                └───────┬───────┘

&#x20;                        │

┌───────────────┐   ┌────┴──────────┐   ┌───────────────┐

│ dim\_product   ├───┤  fact\_orders  ├───┤   dim\_date    │

└───────────────┘   └───────────────┘   └───────────────┘

```



\- \*\*`fact\_orders`\*\*: one row per order with `quantity`, `unit\_price`, `total\_amount` and `status`.

\- \*\*`dim\_customer`\*\*: customer name, email, city and country.

\- \*\*`dim\_product`\*\*: product name, category and price.

\- \*\*`dim\_date`\*\*: year, quarter, month, day and their names.

\- \*\*`vw\_sales`\*\*: a view that joins the fact table with all dimensions. It is the single dataset the Superset dashboard is built on, so dashboard filters work across every chart.



Surrogate keys (`customer\_key`, `product\_key`) are used instead of source IDs, following standard data warehousing practice.



\## Project Structure



```

sales-analytics-pipeline/

├── docker-compose.yml        # PostgreSQL warehouse container

├── sql/

│   ├── 01\_schema.sql         # Star schema DDL (runs on first start)

│   └── 02\_views.sql          # vw\_sales reporting view

├── etl/

│   ├── requirements.txt

│   ├── generate\_data.py      # Generates customers, products, orders CSVs

│   └── load\_warehouse.py     # ETL: CSV -> star schema

├── images/

│   └── dashboard.png

└── README.md

```



\## Getting Started



\### Prerequisites



\- \[Docker Desktop](https://www.docker.com/products/docker-desktop/)

\- Python 3.12 or newer

\- Git



\### 1. Clone the repository



```bash

git clone https://github.com/<your-username>/sales-analytics-pipeline.git

cd sales-analytics-pipeline

```



\### 2. Start the warehouse



```bash

docker compose up -d

```



On the first start, PostgreSQL automatically runs the scripts in `sql/` and creates the tables and the `vw\_sales` view. The warehouse is exposed on port `5433`.



\### 3. Set up the Python environment



```bash

python -m venv .venv

```



Activate it:



```bash

\# Windows (PowerShell)

.\\.venv\\Scripts\\Activate.ps1



\# macOS / Linux

source .venv/bin/activate

```



Install the dependencies:



```bash

python -m pip install -r etl/requirements.txt

```



\### 4. Generate the data and load the warehouse



```bash

python etl/generate\_data.py

python etl/load\_warehouse.py

```



Expected output:



```

Done: 500 customers, 100 products, 20000 orders

Loaded 20000 orders

```



Verify the load:



```bash

docker exec -it dw\_postgres psql -U dw\_user -d warehouse -c "SELECT COUNT(\*) FROM vw\_sales;"

```



The ETL script truncates the tables before loading, so it can be re-run safely.



\### 5. Run Apache Superset and connect it to the warehouse



Start Superset using the official Docker Compose quickstart:



```bash

git clone https://github.com/apache/superset

cd superset

git checkout tags/5.0.0

docker compose -f docker-compose-image-tag.yml up

```



Then open `http://localhost:8088` (default login: `admin` / `admin`) and add a database connection under \*\*Settings → Database Connections → + Database → PostgreSQL\*\*:



| Field         | Value                  |

|---------------|------------------------|

| Host          | `host.docker.internal` |

| Port          | `5433`                 |

| Database name | `warehouse`            |

| Username      | `dw\_user`              |

| Password      | `dw\_pass`              |



> Superset runs inside its own containers, so `localhost` would point to the Superset container itself. `host.docker.internal` lets it reach the warehouse published on your machine.



Finally, create a dataset from the `public.vw\_sales` view and build the charts.



\## Dashboard



The dashboard is built on the `vw\_sales` dataset and includes:



| Chart               | Type         | Definition                               |

|---------------------|--------------|------------------------------------------|

| Total Revenue       | Big Number   | `SUM(total\_amount)`                      |

| Revenue by Month    | Line chart   | `SUM(total\_amount)` by `full\_date` (month) |

| Revenue by Category | Bar chart    | `SUM(total\_amount)` by `category`        |

| Top 10 Products     | Bar chart    | `SUM(total\_amount)` by `product\_name`, top 10 |

| Orders by Status    | Pie chart    | `COUNT(\*)` by `status`                   |



Native filters on \*\*country\*\*, \*\*year\*\* and \*\*category\*\* apply to every chart.



\## Key Learnings



\- Designing a \*\*star schema\*\* with surrogate keys and a date dimension.

\- Building an \*\*idempotent ETL\*\* that can be re-run without duplicating data.

\- Containerizing a warehouse with \*\*Docker Compose\*\* and initializing it from SQL scripts.

\- Serving a single reporting \*\*view\*\* to the BI tool so dashboard filters work consistently across charts.

\- Connecting containers to services running on the host machine.



\## Future Improvements



\- Schedule the ETL with \*\*Apache Airflow\*\*.

\- Move transformations into \*\*dbt\*\*.

\- Replace batch loading with \*\*CDC\*\* (Kafka + Debezium) from a transactional database.

\- Add data quality checks and unit tests for the ETL.



\## Author



\*\*Mostafa Magdy Abdullah\*\*

Computer and Embedded Systems student, focused on Data Engineering.



\- GitHub: \[@mostafamagdy38](https://github.com/mostafamagdy38)

\- LinkedIn: \[Mostafa Magdy](https://www.linkedin.com/in/mostafa-magdy-abdullah/)
