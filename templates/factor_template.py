# Factor Template

Template for creating a new factor in Alpha Lab.

## Basic Factor Structure

```python
import polars as pl
import datacenter as dc
from alphamaster.rack import Rack
from alphamaster.polens import FactorAnalyzer


def calculate_your_factor(df: pl.DataFrame) -> pl.DataFrame:
    """Calculate your factor.

    Args:
        df: Price data with date, code, close, volume, etc.

    Returns:
        DataFrame with date, code, and factor column
    """
    return (
        df.with_columns([
            # Your factor calculation here
            pl.col("close").pct_change(20).alias("factor"),
        ])
        .select(["date", "code", "factor"])
        .filter(pl.col("factor").is_not_null())
    )


def analyze_factor(factor_df: pl.DataFrame, start_date: str, end_date: str):
    """Analyze factor performance.

    Args:
        factor_df: Factor DataFrame
        start_date: Start date
        end_date: End date
    """
    rack = Rack()
    rack.load_prices(start_date, end_date)
    rack.set_factor(factor_df)

    analyzer = FactorAnalyzer(rack.get_data(), group_col="industry")
    analyzer.preprocess(periods=[1, 5, 10, 20], quantiles=5)
    analyzer.analyze()

    stats = analyzer.summary_stats()
    print(f"IC Mean: {stats['ic_mean']:.4f}")
    print(f"IC IR: {stats['ic_ir']:.4f}")

    analyzer.plot("ic_ts").show()
    analyzer.plot("quantile_cum").show()

    return analyzer


if __name__ == "__main__":
    # Load price data
    price_df = dc.md.read_data_batch(
        start_date="2023-01-01",
        end_date="2023-12-31",
        instrument=dc.Instrument.STOCK,
        data_type=dc.DataType.KLINE_DAY
    )

    # Calculate factor
    factor_df = calculate_your_factor(price_df)

    # Analyze
    analyze_factor(factor_df, "2023-01-01", "2023-12-31")
```

## Common Factor Patterns

### Momentum Factor

```python
def calculate_momentum(df: pl.DataFrame, window: int = 20) -> pl.DataFrame:
    """20-day momentum factor."""
    return (
        df.with_columns([
            pl.col("close").pct_change(window).alias("factor"),
        ])
        .filter(pl.col("volume") > 0)  # Remove stop-trading
        .select(["date", "code", "factor"])
    )
```

### Volume Factor

```python
def calculate_volume_factor(df: pl.DataFrame, window: int = 20) -> pl.DataFrame:
    """Volume relative to average."""
    return (
        df.with_columns([
            (pl.col("volume") / pl.col("volume").rolling_mean(window))
            .alias("factor")
        ])
        .filter(pl.col("volume") > 0)
        .select(["date", "code", "factor"])
    )
```

### Combined Factor

```python
def calculate_combined_factor(df: pl.DataFrame) -> pl.DataFrame:
    """Combine momentum and volume."""
    return (
        df.with_columns([
            pl.col("close").pct_change(20).alias("momentum"),
            (pl.col("volume") / pl.col("volume").rolling_mean(20)).alias("volume_ratio"),
        ])
        .filter(pl.col("volume") > 0)
        .with_columns([
            (pl.col("momentum").rank().over("date") +
             pl.col("volume_ratio").rank().over("date"))
            .alias("factor")
        ])
        .select(["date", "code", "factor"])
    )
```

## Backtest Template

```python
from alphamaster import backtest_from_weights

def generate_weights(factor_df: pl.DataFrame, top_n: int = 30) -> pl.DataFrame:
    """Generate equal-weight portfolio from factor."""
    return (
        factor_df.with_columns([
            pl.col("factor").rank(descending=True).over("date").alias("rank"),
        ])
        .filter(pl.col("rank") <= top_n)
        .with_columns([
            (1.0 / top_n).alias("weight"),
        ])
        .select(["date", "code", "weight"])
    )


def backtest_factor(factor_df: pl.DataFrame, start_date: str, end_date: str):
    """Run backtest for factor."""
    weight_df = generate_weights(factor_df)

    result = backtest_from_weights(
        weight_df,
        beg_date=start_date,
        end_date=end_date,
        hold_between_rebalances=True,
    )

    result["report"].print_summary(result["metrics"])
    result["report"].plot_equity_curve().show()

    return result
```