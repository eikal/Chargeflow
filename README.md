# E-commerce Financial Data Processing Pipeline

Python-based data processing pipeline for e-commerce financial data

## Quick Start

### Setup
```powershell
cd d:\vscode\chargeflow\mvp
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Run Pipeline
```powershell
$env:PYTHONPATH = "."
python -m src.chargeflow.pipeline
```

### Run Tests
```powershell
$env:PYTHONPATH = "."
pytest tests/ -v
```

## Requirements Coverage

### Data Processing Pipeline
- Processes three sources: `transactions.json`, `chargebacks.csv`, `orders.json`
- Validates with Pydantic models
- Transforms and enriches data
- Analyzes business metrics
- Prepares outputs for financial reporting
- Includes data quality checks and error handling

### Technical Requirements
- Python 3.9+
- Libraries: `pandas`, `pydantic`, `pytest`

### Data Modeling
- Validation rules:
	- Transaction amounts must match order amounts
	- Valid transaction statuses
	- Valid timestamp ranges
	- Currency validations

### Data Transformation
- Normalize transaction and order data
- Match chargebacks with original transactions
- Calculate payment success rates
- Currency conversion to USD

### Analysis
- Daily transaction volume and value
- Chargeback rates by payment method
- Failed transaction analysis
- Payment method performance

## Project Structure

```
mvp/
├── src/chargeflow/          # Core modules
│   ├── models.py            # Pydantic data models
│   ├── loaders.py           # Data loading functions
│   ├── transformers.py      # Data transformation
│   ├── analytics.py         # Business metrics
│   └── pipeline.py          # Pipeline orchestration
├── tests/                   # Unit tests
├── data/                    # Sample data files
├── docs/                    # AWS architecture diagram
├── requirements.txt         # Dependencies
└── README.md                # This file
```

## Sample Data

- `data/transactions.json` - Payment transactions
- `data/chargebacks.csv` - Chargeback and dispute data
- `data/orders.json` - Order and payment details

## Supported Currencies

USD, EUR, GBP, JPY, AUD, CAD, CHF

## Transaction Statuses

- `completed` - Successfully processed
- `failed` - Transaction failed
- `pending` - Awaiting processing

## AWS Architecture

See [docs/aws-architecture.md](docs/aws-architecture.md) for the deployment diagram and AWS design considerations.
