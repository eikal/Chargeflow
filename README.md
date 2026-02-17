# E-commerce Data Pipeline - MVP Edition

Minimal, clean implementation of an e-commerce data processing pipeline without development overhead.

## Quick Start

### Setup
```powershell
cd mvp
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

## Features

- **Data Validation**: Pydantic models with comprehensive validation rules
- **Data Loading**: Support for JSON and CSV formats with error handling
- **Transformations**: Currency conversion, data enrichment, aggregations
- **Analytics**: Daily metrics, chargeback analysis, payment method performance
- **Quality Checks**: Data integrity validation and issue detection

## Project Structure

```
mvp/
├── src/chargeflow/          # Core modules
│   ├── models.py            # Pydantic data models
│   ├── loaders.py           # Data loading functions
│   ├── transformers.py      # Data transformation
│   ├── analytics.py         # Business metrics
│   └── pipeline.py          # Pipeline orchestration
├── tests/                   # Comprehensive test suite
├── data/                    # Sample data files
├── requirements.txt         # Dependencies
└── README.md               # This file
```

## Sample Data

- `data/transactions.json` - 20 payment transactions
- `data/chargebacks.csv` - 12 chargeback disputes
- `data/orders.json` - 20 orders with items

## Supported Currencies

USD, EUR, GBP, JPY, AUD, CAD, CHF

## Transaction Statuses

- `completed` - Successfully processed
- `failed` - Transaction failed
- `pending` - Awaiting processing

## Payment Methods

- `credit_card`
- `debit_card`
- `bank_transfer`
- `digital_wallet`

---

**Status**: MVP Edition - Clean, production-ready implementation
