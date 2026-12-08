# Credit Risk Modelling

An end-to-end credit risk modelling project built on synthetic Kenyan lending data, covering data preparation, predictive modelling, credit decisioning, deployment, and model lifecycle management.

The project applies a structured workflow from data preparation and risk analysis to model development, production deployment, and ongoing model management.

## Objectives

- Estimate probability of default (PD) and develop an interpretable credit scorecard.
- Predict appropriate loan limits using borrower, repayment, and credit risk information.
- Evaluate model performance and translate predictions into lending decisions.
- Analyse portfolio risk, credit performance, and lending outcomes.
- Expose model predictions through an API and application interface.
- Apply MLOps practices for experiment tracking, reproducibility, deployment, security, and monitoring.

## Modelling Approach

The modelling workflow follows point-in-time principles and separates the objectives of the two models.

A shared, cleaned base dataset provides consistent borrower and lending information. Model-specific feature engineering operates independently:

- **Credit Scorecard:** Estimates probability of default and produces a corresponding risk score.
- **Loan Limit Model:** Predicts an appropriate lending limit using borrower features and the scorecard's risk output.

The scorecard serves as an upstream risk component of the loan limit model. Features use information available at the relevant prediction date to minimise target leakage.

## Architecture

```text
Synthetic CSV Datasets
        |
Python Ingestion
        |
PostgreSQL: credit_risk_raw
        |
dbt: Structural Preparation & Data Testing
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
        Reusable Python Workflows
                   |
          MLflow Tracking
                   |
        Model Registry & Versioning
                   |
          Model Deployment
                   |
                FastAPI
                   |
                Gradio
                   |
       Security & Model Monitoring
                   |
        Model Review & Retraining
```

## Data Preparation

The project uses six linked synthetic datasets representing customers, loan applications, previous loans, repayment activity, credit bureau records, and mobile money summaries.

Data preparation is organised by responsibility:

| Layer | Responsibility |
|---|---|
| Python ingestion | Loads source CSV files into PostgreSQL |
| PostgreSQL raw schema | Preserves ingested source data |
| dbt | Handles structural preparation, source definitions, data testing, and documentation |
| Notebooks | Support data understanding, statistical cleaning, EDA, preprocessing, feature engineering, and modelling |
| Python scripts and modules | Provide reusable, tested workflows for repeatable execution and production use |

dbt handles foundational SQL preparation. Statistical analysis, model-specific preprocessing, feature selection, and modelling remain in the Python workflow.

## From Exploration to Production

Notebooks provide the environment for data understanding, exploratory analysis, feature development, and model experimentation.

Validated workflows are refactored into reusable Python scripts and modules. This separates exploratory analysis from production execution and supports:

- Repeatable data preparation and feature generation.
- Consistent preprocessing across training and inference.
- Reproducible model training and evaluation.
- Model prediction and API integration.
- Automated testing and maintainable execution.

Production workflows rely on reusable Python code rather than exploratory notebook execution.

## MLOps and Model Lifecycle

The project incorporates MLOps practices across experimentation, model management, deployment, and ongoing operation.

Key components include:

- **Experiment tracking:** MLflow records parameters, metrics, artifacts, and model runs.
- **Model versioning:** Model versions retain their associated artifacts and evaluation results.
- **Model registry:** Manages model versions and the promotion of validated models.
- **Reproducibility:** Version-controlled code, configurations, and repeatable training workflows support consistent results.
- **Deployment:** Docker packages approved models for serving through FastAPI, with Gradio providing the application interface.
- **Model security:** Protects model artifacts and API endpoints through secure credential management, input validation, and appropriate access controls.
- **Monitoring:** Tracks service health, input data quality, prediction behaviour, and model performance as actual outcomes become available.
- **Model maintenance:** Supports model review, retraining, validation, and controlled release of updated models.

Monitoring and retraining rely on measurable signals and available outcome data. Offline evaluation remains distinct from production performance.

### CI/CD

GitHub Actions supports automated software testing and delivery:

- **Continuous Integration:** Runs automated tests and code checks on pushes and pull requests.
- **Continuous Deployment:** Automates application build and deployment following successful validation and approval.

Model validation and approval remain separate from routine application deployment. Only approved model versions enter the serving environment.

## Technology Stack

| Area | Technologies |
|---|---|
| Database | PostgreSQL, Aiven |
| Database inspection | DBeaver |
| Data preparation | Python, SQL, dbt |
| Data analysis | Pandas, NumPy |
| Statistical analysis | Statsmodels |
| Machine learning | Scikit-learn |
| Experiment tracking and model management | MLflow |
| Model serving | FastAPI, Pydantic |
| Application interface | Gradio |
| Packaging and deployment | Docker |
| Version control and CI/CD | Git, GitHub Actions |

Additional tools support specific project requirements without introducing unnecessary infrastructure.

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
├── notebooks/                   # Data understanding and experiments
├── src/                         # Reusable Python modules and ML workflows
├── api/                         # Model API
├── app/                         # Gradio application
├── tests/                       # Python tests
├── docs/                        # Technical documentation
├── requirements.txt
├── .env.example
└── README.md
```

The repository structure reflects the project's modular design. Generated files, credentials, virtual environments, and local configuration remain outside version control.

## Project Status

| Component | Status |
|---|---|
| Synthetic dataset generation | Complete |
| Python ingestion script | Complete |
| Raw data loaded into PostgreSQL | Complete |
| dbt environment and source configuration | Complete |
| dbt staging models and tests | In progress |
| Data profiling and understanding | Pending |
| Shared point-in-time-safe base dataset | Pending |
| Credit scorecard | Pending |
| Loan limit model | Pending |
| Model evaluation and decisioning | Pending |
| Notebook-to-script refactoring | Planned |
| MLflow experiment tracking and model registry | Planned |
| Model API and application integration | Planned |
| Deployment and model security | Planned |
| Model and service monitoring | Planned |
| CI/CD automation with GitHub Actions | Planned |

## Documentation

Detailed setup instructions, execution commands, implementation decisions, and technical notes are maintained separately.

- [Data Ingestion & dbt Setup](docs/data_ingestion_and_dbt_setup.md)

## Engineering Principles

- Preserve point-in-time integrity throughout the modelling workflow.
- Separate shared data preparation from model-specific feature engineering.
- Keep the scorecard interpretable and lending decisions explainable.
- Validate data quality and model performance before deployment.
- Maintain consistency between training and inference workflows.
- Build modular, tested, reproducible, and maintainable code.
- Integrate deployment, security, monitoring, and model maintenance into the model lifecycle.
- Automate repeatable checks and delivery processes without unnecessary complexity.
- Document important technical decisions.

## Data Disclaimer

This project uses synthetic data for demonstration and portfolio purposes. It does not represent actual customer records or an operational lending system.
