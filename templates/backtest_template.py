# Backtest Template

Template for running backtests in Alpha Lab using Ptrader.

## Basic Backtest Structure

```python
import polars as pl
from alphamaster.rack import Rack
from alphamaster.ptrader import BacktestEngine

def generate_equal_weight(factor_df: pl.DataFrame, top_n: int = 30) -> pl.DataFrame:
    """Generate equal-weight portfolio from factor ranking.

    Args:
        factor_df: DataFrame with date, code, factor columns
        top_n: Number of stocks to select

    Returns:
        DataFrame with date, code, weight columns
    """
    return (
        factor_df
        .with_columns([
            pl.col("factor")
            .rank(descending=True, method="ordinal")
            .over("date")
            .alias("rank")
        ])
        .filter(pl.col("rank") <= top_n)
        .with_columns([
            (1.0 / top_n).alias("weight")
        ])
        .select(["date", "code", "weight"])
    )


def run_backtest(
    factor_df: pl.DataFrame,
    start_date: str,
    end_date: str,
    top_n: int = 30,
    hold_between: bool = True
) -> dict:
    """Run backtest for a factor.

    Args:
        factor_df: Factor DataFrame with date, code, factor columns
        start_date: Backtest start date
        end_date: Backtest end date
        top_n: Number of stocks in portfolio
        hold_between: Whether to hold between rebalance dates

    Returns:
        Backtest results dictionary
    """
    # Generate weights
    weight_df = generate_equal_weight(factor_df, top_n)

    # Initialize engine
    engine = BacktestEngine()

    # Run backtest
    result = engine.run(
        weight_df=weight_df,
        beg_date=start_date,
        end_date=end_date,
        hold_between_rebalances=hold_between,
    )

    return result


def analyze_results(result: dict):
    """Analyze and display backtest results.

    Args:
        result: Backtest result dictionary
    """
    metrics = result["metrics"]
    report = result["report"]

    # Print summary
    report.print_summary(metrics)

    # Key metrics
    print(f"\nTotal Return: {metrics['total_return']:.2%}")
    print(f"Annual Return: {metrics['annual_return']:.2%}")
    print(f"Sharpe Ratio: {metrics['sharpe']:.2f}")
    print(f"Max Drawdown: {metrics['max_drawdown']:.2%}")
    print(f"Calmar Ratio: {metrics['calmar']:.2f}")

    # Plot
    report.plot_equity_curve().show()
    report.plot_drawdown().show()


if __name__ == "__main__":
    # Example usage
    from your_factor_module import calculate_your_factor
    import datacenter as dc

    # Load data and calculate factor
    price_df = dc.md.read_data_batch(
        start_date="2023-01-01",
        end_date="2023-12-31",
        instrument=dc.Instrument.STOCK,
        data_type=dc.DataType.KLINE_DAY
    )

    factor_df = calculate_your_factor(price_df)

    # Run backtest
    result = run_backtest(
        factor_df=factor_df,
        start_date="2023-01-01",
        end_date="2023-12-31",
        top_n=30,
        hold_between=True
    )

    # Analyze results
    analyze_results(result)
```

## Advanced: Factor Decay Weighting

```python
def generate_decay_weight(
    factor_df: pl.DataFrame,
    top_n: int = 30,
    decay_factor: float = 0.9
) -> pl.DataFrame:
    """Generate weights with decay based on factor rank.

    Args:
        factor_df: Factor DataFrame
        top_n: Number of stocks
        decay_factor: Weight decay per rank position

    Returns:
        Weight DataFrame
    """
    return (
        factor_df
        .with_columns([
            pl.col("factor")
            .rank(descending=True, method="ordinal")
            .over("date")
            .alias("rank")
        ])
        .filter(pl.col("rank") <= top_n)
        .with_columns([
            (pl.col("rank") * -1 + top_n + 1)  # 1 to top_n
            .cast(pl.Float64)
            .alias("raw_weight")
        ])
        .with_columns([
            (pl.col("raw_weight") / pl.col("raw_weight").sum().over("date"))
            .alias("weight")
        ])
        .select(["date", "code", "weight"])
    )
```

## Advanced: Industry Neutral Portfolio

```python
def generate_industry_neutral_weight(
    factor_df: pl.DataFrame,
    industry_df: pl.DataFrame,
    top_n: int = 30
) -> pl.DataFrame:
    """Generate industry-neutral equal-weight portfolio.

    Args:
        factor_df: Factor DataFrame
        industry_df: Industry classification (date, code, industry)
        top_n: Stocks per industry

    Returns:
        Weight DataFrame
    """
    # Join industry info
    merged = factor_df.join(industry_df, on=["date", "code"], how="left")

    return (
        merged
        .with_columns([
            pl.col("factor")
            .rank(descending=True, method="ordinal")
            .over(["date", "industry"])
            .alias("rank")
        ])
        .filter(pl.col("rank") <= top_n)
        .with_columns([
            (1.0 / pl.col("rank").count().over(["date", "industry"]))
            .alias("weight")
        ])
        .with_columns([
            (pl.col("weight") / pl.col("weight").sum().over("date"))
            .alias("weight")
        ])
        .select(["date", "code", "weight"])
    )
```