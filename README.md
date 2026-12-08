# Credit Risk Modelling

An end-to-end credit risk modelling project using synthetic Kenyan lending data to develop, evaluate, and serve credit decisioning models.

The project covers the analytical workflow from data preparation and risk analysis to model development, evaluation, and deployment.

## Objectives

- Estimate probability of default (PD) and develop an interpretable credit scorecard.
- Predict appropriate loan limits using borrower, repayment, and credit risk information.
- Evaluate model performance and translate predictions into lending decisions.
- Analyse portfolio risk, credit performance, and lending outcomes.
- Serve model predictions through an API and a simple application interface.

## Modelling Approach

The modelling workflow is designed around point-in-time data and distinct model objectives.

A shared, cleaned base dataset provides consistent borrower and lending information. Model-specific feature engineering is then performed separately:

- **Credit scorecard:** estimates default risk and produces a risk score or PD.
- **Loan limit model:** predicts an appropriate lending limit using borrower features and the scorecard’s risk output.

The scorecard therefore acts as an upstream risk component of the loan limit model. Features are constructed using information available at the relevant prediction date to reduce target leakage.

## Architecture

```text
Synthetic CSV Datasets
        |
Python Ingestion
        |
PostgreSQL: credit_risk_raw
        |
dbt: Structural Preparation, Tests & Documentation
        |
PostgreSQL: credit_risk_prepared
        |
Data Understanding & EDA
        |
Shared Point-in-Time-Safe Base Data
        |
        +--------------------------+
        |                          |
Credit Scorecard             Loan Limit Model
        |                          ^
        |                          |
        +---- Risk Score / PD -----+
                   |
          Model Evaluation
                   |
          Credit Decisioning
                   |
             FastAPI
                   |
              Gradio
```

## Data Preparation

The project uses six linked synthetic datasets representing customers, loan applications, previous loans, repayment activity, credit bureau records, and mobile money summaries.

Data preparation is divided by responsibility:

| Layer | Responsibility |
|---|---|
| Python ingestion | Load source CSV files into PostgreSQL |
| PostgreSQL raw schema | Preserve ingested source data |
| dbt | Structural preparation, source definitions, data tests, and documentation |
| Notebooks | Data understanding, statistical cleaning, EDA, feature engineering, and modelling |

dbt is intentionally limited to foundational SQL preparation. Statistical analysis, model-specific preprocessing, feature selection, and modelling remain in the Python workflow.

## Technology Stack

- **Database:** PostgreSQL, Aiven
- **Database inspection:** DBeaver
- **Data transformation:** SQL, dbt
- **Analysis and modelling:** Python, Pandas, NumPy, Scikit-learn
- **Statistical analysis:** Statsmodels
- **Model tracking:** MLflow
- **Model serving:** FastAPI, Pydantic
- **Application interface:** Gradio
- **Deployment and development:** Docker, Git, GitHub Actions

Additional tools will be introduced where they support a clear project requirement.

## Repository Structure

```text
credit-risk-modelling/
├── data/                       # Source CSV datasets
├── scripts/
│   └── load_raw_data.py         # PostgreSQL ingestion
├── dbt_project/
│   ├── models/
│   │   └── staging/             # Structural staging models
│   ├── tests/                   # dbt data tests
│   ├── macros/
│   ├── dbt_project.yml
│   └── README.md
├── notebooks/                   # Data understanding and modelling
├── src/                         # Reusable Python modules
├── api/                         # Model API
├── app/                         # Gradio application
├── tests/                       # Python tests
├── docs/                        # Technical documentation
├── requirements.txt
├── .env.example
└── README.md
```

The repository structure will expand as the project progresses. Generated files, credentials, virtual environments, and local configuration are excluded from version control.

## Project Status

| Component | Status |
|---|---|
| Synthetic dataset generation | Complete |
| Python ingestion script | Complete |
| Raw data loaded into PostgreSQL | Complete |
| dbt environment and source configuration | Complete |
| dbt staging models and tests | In progress |
| Data profiling and understanding | Pending |
| Shared base dataset | Pending |
| Credit scorecard | Pending |
| Loan limit model | Pending |
| Model evaluation and decisioning | Pending |
| API and application integration | Pending |

## Documentation

Detailed setup, commands, implementation decisions, and technical notes are maintained separately from this overview.

- [Data Ingestion & dbt Setup](docs/data_ingestion_and_dbt_setup.md)

## Development Principles

- Preserve point-in-time integrity throughout the modelling workflow.
- Separate shared data preparation from model-specific feature engineering.
- Keep the scorecard interpretable and the lending logic explainable.
- Validate data quality and model performance before deployment.
- Keep code modular, tested, reproducible, and maintainable.
- Avoid unnecessary complexity and document important design decisions.

## Data Disclaimer

This project uses synthetic data for demonstration and portfolio purposes. It does not represent actual customer records or an operational lending system.
