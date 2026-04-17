---
name: domain-backtest
description: "回测领域. 回测框架、绩效分析、稀疏调仓. Triggers: backtest, 回测,绩效, metrics, sparse, 调仓, backtest_from_weights"
user-invocable: false
---

# Backtest Domain

> **Layer 3: Domain Constraints**

Domain rules and patterns for backtesting strategies in Alpha Lab.

## Core Question

**How do I properly backtest a factor-based strategy?**

## Backtest Framework

### Alpha Lab Backtest API

```python
from alphamaster import backtest_from_weights

# Basic backtest from weights
result = backtest_from_weights(
    weight_df,
    beg_date="2024-01-01",
    end_date="2024-12-31",
    hold_between_rebalances=True,  # 稀疏调仓模式
)

# result contains:
# - daily_df: daily positions and returns
# - metrics: performance metrics
# - report: plotting and summary
```

### Weight DataFrame Format

```python
import polars as pl

weight_df = pl.DataFrame({
    "date": ["2024-01-03", "2024-01-03", "2024-01-10"],
    "asset": ["AAPL", "MSFT", "AAPL"],
    "weight": [0.6, 0.4, 0.5],  # Weights sum to 1
})

# Note: Only provide rebalance dates
# Non-rebalance dates use previous weights
```

## Sparse Rebalancing (稀疏调仓)

### When to Use

```
Sparse rebalancing is for rebalancing-period-based strategies:
- Monthly rebalancing: Only provide month-end weights
- Quarterly rebalancing: Only provide quarter-end weights

With hold_between_rebalances=True:
- Non-rebalance dates continue holding previous positions
- NOT interpreted as 0 weight (liquidating)
```

### Weight Format for Sparse

```python
# Only provide REBALANCE dates
weight_df = pl.DataFrame({
    "date": ["2024-01-31", "2024-02-29", "2024-03-31"],  # Month-end only
    "asset": ["AAPL", "AAPL", "MSFT"],
    "weight": [1.0, 1.0, 1.0],  # 100% in single stock until next rebalance
})

result = backtest_from_weights(
    weight_df,
    beg_date="2024-01-01",
    end_date="2024-03-31",
    hold_between_rebalances=True,  # 关键参数
)
```

## Performance Metrics

### Key Metrics

```python
result["metrics"].show()

# Common metrics:
# - Total Return
# - Annualized Return
# - Sharpe Ratio
# - Max Drawdown
# - Win Rate
```

### Report Generation

```python
# Print summary
result["report"].print_summary(result["metrics"])

# Plot equity curve
result["report"].plot_equity_curve().show()

# Other plots:
result["report"].plot_drawdown()
result["report"].plot_monthly_returns()
```

## Backtest Workflow

### Step 1: Generate Weights from Factor

```python
def generate_weights_from_factor(factor_df: pl.DataFrame, top_n: int = 30) -> pl.DataFrame:
    """Generate equal-weight portfolio from factor."""
    # Rank by factor
    ranked = factor_df.with_columns([
        pl.col("factor").rank(descending=True).over("date").alias("rank"),
    ])

    # Select top N
    selected = ranked.filter(pl.col("rank") <= top_n)

    # Equal weight
    weights = selected.with_columns([
        (1.0 / top_n).alias("weight"),
    ]).select(["date", "code", "weight"])

    return weights
```

### Step 2: Run Backtest

```python
result = backtest_from_weights(
    weight_df,
    beg_date="2023-01-01",
    end_date="2023-12-31",
    hold_between_rebalances=True,
)
```

### Step 3: Analyze Results

```python
# View daily results
result["daily_df"].show()

# View metrics
result["metrics"].show()

# Generate report
result["report"].print_summary(result["metrics"])
```

## Common Patterns

### Factor-Based Backtest

```python
from alphamaster.rack import Rack

# 1. Load data
rack = Rack()
rack.load_prices("2023-01-01", "2023-12-31")

# 2. Calculate factor
factor_df = calculate_your_factor()
rack.set_factor(factor_df)

# 3. Generate weights
weight_df = generate_weights_from_factor(rack.get_data())

# 4. Backtest
result = backtest_from_weights(weight_df, "2023-01-01", "2023-12-31")

# 5. Analyze
result["report"].print_summary(result["metrics"])
```

### Long-Short Backtest

```python
# Long top 20%, Short bottom 20%
weight_df = pl.DataFrame({
    "date": dates,
    "asset": long_codes + short_codes,
    "weight": [0.5/len(long_codes)] * len(long_codes) +
              [-0.5/len(short_codes)] * len(short_codes)
})
```

## Common Mistakes

| Mistake | Correct Approach |
|---------|------------------|
| Not setting hold_between_rebalances | Use True for sparse rebalancing |
| Weights don't sum to 1 | Normalize weights |
| Look-ahead bias in factor | Only use data available at time |
| Ignoring transaction costs | Use `cost_bps` parameter if available |

## Advanced Features

### Custom Engine

```python
from alphamaster.rack_bt import BacktestRack
from alphamaster.ptrader import LofiEx, Position, prepare_engine_input

# For custom backtest logic
rack_bt = BacktestRack()
rack_bt.load_prices("2023-01-01", "2023-12-31")
rack_bt.set_factor(factor_df)

# Prepare engine input
engine_input = prepare_engine_input(rack_bt.get_data())

# Custom backtest with LoFi
engine = LofiEx(engine_input)
```

### Performance Analysis

```python
# Daily analysis with benchmark
daily_analysis = result["daily_analysis"]
# Contains: benchmark_return, strategy_return, drawdown

# Monthly returns
monthly_returns = result["daily_df"].with_columns([
    pl.col("date").dt.strftime("%Y-%m").alias("month"),
]).group_by("month").agg([
    pl.col("return").sum().alias("monthly_return")
])
```

## Trace Down ↓

| Backtest Step | Implementation |
|---------------|----------------|
| Factor calculation | m02-factor-expressions |
| Weight generation | m03-grouping-aggregation |
| Performance analysis | polens-usage |

## Related Skills

| When | See |
|------|-----|
| Factor calculation | m02-factor-expressions |
| Weight generation | m03-grouping-aggregation |
| Performance analysis | polens-usage |
| Stock selection | domain-stock-selection |