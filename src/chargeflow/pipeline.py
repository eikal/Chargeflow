"""Pipeline orchestration."""

import json
import pandas as pd
from pathlib import Path
from .loaders import (
    load_transactions, load_chargebacks, load_orders, check_data_quality
)
from .transformers import (
    normalize_transactions, normalize_orders, match_chargebacks,
    enrich_with_orders, get_transformation_summary
)
from .analytics import (
    daily_transaction_metrics,
    chargeback_analysis,
    chargeback_reason_analysis,
    failed_transaction_analysis,
    payment_method_performance,
    payment_provider_performance,
    generate_executive_summary
)


class DataPipeline:
    """End-to-end data processing pipeline."""

    def __init__(
        self,
        transactions_path: str = "data/transactions.json",
        chargebacks_path: str = "data/chargebacks.csv",
        orders_path: str = "data/orders.json",
        output_dir: str = "output"
    ):
        self.transactions_path = transactions_path
        self.chargebacks_path = chargebacks_path
        self.orders_path = orders_path
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

        # Data containers
        self.transactions = []
        self.chargebacks = []
        self.orders = []

        # DataFrames
        self.transactions_df = None
        self.orders_df = None
        self.chargebacks_df = None

        # Results
        self.quality_report = None
        self.metrics = {}

    def load_data(self):
        """Load all data sources."""
        print("Loading data...")

        self.transactions, txn_errors = load_transactions(
            self.transactions_path
        )
        print(f"  Transactions: {len(self.transactions)} loaded, {len(txn_errors)} errors")

        self.chargebacks, cb_errors = load_chargebacks(
            self.chargebacks_path
        )
        print(f"  Chargebacks: {len(self.chargebacks)} loaded, {len(cb_errors)} errors")

        self.orders, order_errors = load_orders(
            self.orders_path
        )
        print(f"  Orders: {len(self.orders)} loaded, {len(order_errors)} errors")

        # Quality checks
        self.quality_report = check_data_quality(
            self.transactions, self.chargebacks, self.orders
        )
        print(f"  Quality score: {self.quality_report['quality_score']}/100")

    def transform_data(self):
        """Transform and normalize data."""
        print("\nTransforming data...")

        self.transactions_df = normalize_transactions(self.transactions)
        self.orders_df = normalize_orders(self.orders)
        self.chargebacks_df = match_chargebacks(
            self.transactions_df, self.chargebacks
        )

        self.chargebacks_df = enrich_with_orders(
            self.chargebacks_df, self.orders_df
        )

        print(f"  Transactions: {len(self.transactions_df)} records")
        print(f"  Orders: {len(self.orders_df)} records")
        print(f"  Chargebacks matched: {self.chargebacks_df['is_chargebacked'].sum()}")

    def analyze_data(self):
        """Run all analytics."""
        print("\nAnalyzing data...")

        daily = daily_transaction_metrics(self.transactions_df)
        self.metrics['daily'] = daily

        chargebacks = chargeback_analysis(self.chargebacks_df)
        self.metrics['chargebacks_by_method'] = chargebacks

        chargeback_reasons = chargeback_reason_analysis(self.chargebacks_df)
        self.metrics['chargebacks_by_reason'] = chargeback_reasons

        failed = failed_transaction_analysis(self.transactions_df)
        self.metrics['failed_transactions'] = failed

        methods = payment_method_performance(self.transactions_df)
        self.metrics['payment_methods'] = methods

        providers = payment_provider_performance(self.transactions_df)
        self.metrics['payment_providers'] = providers

        summary = generate_executive_summary(
            self.transactions_df, self.chargebacks_df, self.metrics
        )
        self.metrics['executive_summary'] = summary

        print("  Analytics complete")

    def export_results(self):
        """Export results to files."""
        print("\nExporting results...")

        # Daily metrics
        self.metrics['daily'].to_csv(
            self.output_dir / "daily_metrics.csv"
        )

        # Chargeback analysis
        self.metrics['chargebacks_by_method'].to_csv(
            self.output_dir / "chargeback_analysis.csv"
        )

        # Payment method performance
        self.metrics['payment_methods'].to_csv(
            self.output_dir / "payment_performance.csv"
        )

        # Executive summary
        with open(self.output_dir / "summary.json", "w") as f:
            json.dump(self.metrics['executive_summary'], f, indent=2)

        print(f"  Results exported to {self.output_dir}")

    def run(self):
        """Execute complete pipeline."""
        try:
            self.load_data()
            self.transform_data()
            self.analyze_data()
            self.export_results()

            return {
                'status': 'success',
                'quality_report': self.quality_report,
                'analytics': self.metrics
            }
        except Exception as e:
            print(f"Pipeline error: {e}")
            return {'status': 'failed', 'error': str(e)}


def main():
    """Main entry point."""
    pipeline = DataPipeline()
    results = pipeline.run()

    if results['status'] == 'success':
        summary = results['analytics']['executive_summary']
        print("\n" + "="*60)
        print("EXECUTIVE SUMMARY")
        print("="*60)
        print(f"Total Transactions: {summary['overview']['total_transactions']}")
        print(f"Total Volume: ${summary['overview']['total_volume_usd']:,.2f} USD")
        print(f"Success Rate: {summary['success_metrics']['success_rate']:.2f}%")
        print(f"Chargeback Rate: {summary['chargeback_metrics']['chargeback_rate']:.2f}%")
        print(f"Top Payment Method: {summary['top_payment_method']}")
        print("="*60)


if __name__ == "__main__":
    main()
