# Polens Report Template

Template for generating factor analysis reports using Polens.

## Basic Analysis Structure

```python
import polars as pl
import datacenter as dc
from alphamaster.rack import Rack
from alphamaster.polens import FactorAnalyzer


def analyze_factor(
    factor_df: pl.DataFrame,
    start_date: str,
    end_date: str,
    group_col: str = "industry",
    periods: list = None,
    quantiles: int = 5
) -> FactorAnalyzer:
    """Run full factor analysis using Polens.

    Args:
        factor_df: Factor DataFrame with date, code, factor columns
        start_date: Analysis start date
        end_date: Analysis end date
        group_col: Grouping column for IC calculation (e.g., industry)
        periods: List of holding periods for layered return analysis
        quantiles: Number of quantile portfolios

    Returns:
        FactorAnalyzer instance with results
    """
    if periods is None:
        periods = [1, 5, 10, 20]

    # Initialize Rack and load data
    rack = Rack()
    rack.load_prices(start_date, end_date)
    rack.set_factor(factor_df)

    # Get combined data
    data = rack.get_data()

    # Initialize analyzer
    analyzer = FactorAnalyzer(data, group_col=group_col)

    # Preprocess
    analyzer.preprocess(periods=periods, quantiles=quantiles)

    # Run analysis
    analyzer.analyze()

    return analyzer


def generate_report(analyzer: FactorAnalyzer, output_path: str = None):
    """Generate analysis report.

    Args:
        analyzer: FactorAnalyzer instance
        output_path: Optional path to save report
    """
    # Summary statistics
    stats = analyzer.summary_stats()

    print("=" * 60)
    print("FACTOR ANALYSIS REPORT")
    print("=" * 60)

    print(f"\nIC Statistics:")
    print(f"  IC Mean: {stats['ic_mean']:.4f}")
    print(f"  IC Std:  {stats['ic_std']:.4f}")
    print(f"  IC IR:   {stats['ic_ir']:.4f}")
    print(f"  IC > 0:  {stats['ic_positive_ratio']:.2%}")

    print(f"\nReturn Statistics:")
    print(f"  Top Q Return: {stats['top_quantile_return']:.4f}")
    print(f"  Bottom Q Return: {stats['bottom_quantile_return']:.4f}")
    print(f"  Long-Short Return: {stats['long_short_return']:.4f}")

    # Generate plots
    analyzer.plot("ic_ts").show()
    analyzer.plot("quantile_cum").show()
    analyzer.plot("ic_distribution").show()

    if output_path:
        analyzer.save_report(output_path)


if __name__ == "__main__":
    from your_factor_module import calculate_your_factor

    # Load data and calculate factor
    price_df = dc.md.read_data_batch(
        start_date="2023-01-01",
        end_date="2023-12-31",
        instrument=dc.Instrument.STOCK,
        data_type=dc.DataType.KLINE_DAY
    )

    factor_df = calculate_your_factor(price_df)

    # Run analysis
    analyzer = analyze_factor(
        factor_df=factor_df,
        start_date="2023-01-01",
        end_date="2023-12-31",
        group_col="industry",
        periods=[1, 5, 10, 20],
        quantiles=5
    )

    # Generate report
    generate_report(analyzer)
```

## Layered Return Analysis

```python
def layered_return_analysis(
    factor_df: pl.DataFrame,
    returns: pl.DataFrame,
    periods: list = None
) -> pl.DataFrame:
    """Calculate returns for different holding periods.

    Args:
        factor_df: Factor DataFrame
        returns: Return DataFrame (date, code, ret)
        periods: List of periods to analyze

    Returns:
        DataFrame with layered return analysis
    """
    if periods is None:
        periods = [1, 5, 10, 20]

    # Merge factor and returns
    data = factor_df.join(returns, on=["date", "code"], how="left")

    results = []

    for period in periods:
        # Calculate forward return for this period
        period_data = (
            data.with_columns([
                pl.col("ret")
                .shift(-period)
                .over("code")
                .alias(f"fwd_ret_{period}d")
            ])
            # Rank into quantiles
            .with_columns([
                pl.col("factor")
                .rank(method="ordinal", descending=True)
                .over("date")
                .alias("rank")
            ])
            # Calculate quantile returns
            .group_by(["date", f"fwd_ret_{period}d"])
            .agg([
                pl.col("factor").mean().alias("avg_factor"),
            ])
        )

        results.append({
            "period": period,
            "data": period_data
        })

    return results
```

## IC Stability Analysis

```python
def ic_stability_analysis(
    analyzer: FactorAnalyzer,
    window: int = 20
) -> pl.DataFrame:
    """Analyze IC stability over rolling windows.

    Args:
        analyzer: FactorAnalyzer instance
        window: Rolling window size

    Returns:
        DataFrame with rolling IC statistics
    """
    ic_series = analyzer.get_ic_series()

    return (
        ic_series
        .with_columns([
            pl.col("ic")
            .rolling_mean(window)
            .alias("ic_rolling_mean"),
            pl.col("ic")
            .rolling_std(window)
            .alias("ic_rolling_std"),
        ])
        .with_columns([
            (pl.col("ic_rolling_mean") / pl.col("ic_rolling_std"))
            .alias("ic_rolling_ir")
        ])
    )
```