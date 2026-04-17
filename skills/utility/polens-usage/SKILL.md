---
name: polens-usage
description: "Polens因子分析. FactorAnalyzer, IC分析, 分层收益. Triggers: polens, FactorAnalyzer, ic, analyze, 因子分析"
user-invocable: true
---

# Polens Usage

> **Utility: Factor Analysis**

Using Polens for professional factor analysis and evaluation.

## Core Question

**How do I analyze factor quality with Polens?**

## Setup

```python
from alphamaster.rack import Rack
from alphamaster.polens import FactorAnalyzer

# Load data with Rack
rack = Rack()
rack.load_prices("2023-01-01", "2023-12-31")
rack.set_factor(factor_df)

# Create analyzer
analyzer = FactorAnalyzer(
    rack.get_data(),
    group_col="industry"  # For grouped analysis
)
```

## Core Analysis

### Preprocess

```python
# Define analysis parameters
analyzer.preprocess(
    periods=[1, 5, 10, 20],  # Return horizons
    quantiles=5,  # Number of quantile groups
)
```

### Run Analysis

```python
# Run full analysis
analyzer.analyze()
```

### Get Statistics

```python
# Summary statistics
stats = analyzer.summary_stats()
print(stats)
# Contains: ic_mean, ic_ir, quantile_returns, turnover, etc.
```

## Analysis Methods

### IC Analysis

```python
# IC time series
ic_ts = analyzer.ic_series()
# Plot: analyzer.plot("ic_ts")

# IC statistics
ic_stats = analyzer.ic_stats()
# ic_mean, ic_std, ic_ir, t_stat
```

### Quantile Returns

```python
# Quantile returns
quantile_ret = analyzer.quantile_returns()
# Shows: Q1 (bottom), Q2, Q3, Q4, Q5 (top) returns

# Long-short spread
spread = quantile_ret["Q5"] - quantile_ret["Q1"]
```

### Cumulative Returns

```python
# Cumulative returns by quantile
cum_ret = analyzer.cumulative_returns()

# Plot
analyzer.plot("quantile_cum")
```

## Plotting

### Available Plots

```python
# IC time series
analyzer.plot("ic_ts")

# IC distribution
analyzer.plot("ic_dist")

# Quantile cumulative returns
analyzer.plot("quantile_cum")

# Factor stability
analyzer.plot("stability")

# Turnover analysis
analyzer.plot("turnover")
```

### Save Plots

```python
# Save to file
analyzer.plot("ic_ts").save("ic_analysis.html")
analyzer.plot("quantile_cum").save("quantile_returns.html")
```

## Output Statistics

### Summary Stats DataFrame

```python
stats = analyzer.summary_stats()
# Columns:
# - ic_mean: Mean IC
# - ic_ir: IC / std(IC)
# - ret_Q5: Top quantile return
# - ret_Q1: Bottom quantile return
# - ret_spread: Q5 - Q1
# - turnover_Q5: Top quantile turnover
```

### Full Report

```python
# Generate full analysis report
report = analyzer.full_report()

# Print IC summary
print(f"IC Mean: {report['ic_mean']:.4f}")
print(f"IC IR: {report['ic_ir']:.4f}")
print(f"Q5-Q1 Spread: {report['ret_spread']:.4f}")
```

## Common Patterns

### Basic Factor Analysis

```python
def analyze_factor(factor_df: pl.DataFrame, name: str = "factor"):
    """Full factor analysis workflow."""
    # Setup
    rack = Rack()
    rack.load_prices("2023-01-01", "2023-12-31")
    rack.set_factor(factor_df)

    analyzer = FactorAnalyzer(rack.get_data(), group_col="industry")

    # Analyze
    analyzer.preprocess(periods=[1, 5, 10, 20], quantiles=5)
    analyzer.analyze()

    # Report
    stats = analyzer.summary_stats()
    print(f"Factor: {name}")
    print(f"IC Mean: {stats['ic_mean']:.4f}")
    print(f"IC IR: {stats['ic_ir']:.4f}")

    # Plot
    analyzer.plot("ic_ts").show()
    analyzer.plot("quantile_cum").show()

    return analyzer
```

### Comparing Factors

```python
# Analyze multiple factors
factors = {"momentum": momentum_df, "value": value_df}

results = {}
for name, df in factors.items():
    rack = Rack()
    rack.load_prices("2023-01-01", "2023-12-31")
    rack.set_factor(df)

    analyzer = FactorAnalyzer(rack.get_data(), group_col="industry")
    analyzer.preprocess(periods=[5], quantiles=5)
    analyzer.analyze()

    results[name] = analyzer.summary_stats()

# Compare
for name, stats in results.items():
    print(f"{name}: IC={stats['ic_mean']:.4f}, IR={stats['ic_ir']:.4f}")
```

## Error Handling

| Issue | Solution |
|-------|----------|
| "No factor column" | Check factor_df has factor column name |
| "Missing dates" | Ensure factor_df covers date range |
| "IC too low" | Factor may have no predictive power |

## Trace Up ↑

| Task | Polens Usage |
|------|-------------|
| Factor research | Research with polens |
| Backtesting | First analyze, then backtest |

## Trace Down ↓

| Polens Step | Implementation |
|-------------|----------------|
| Factor calculation | m02-factor-expressions |
| Factor combination | m14-factor-combination |

## Related Skills

| When | See |
|------|-----|
| Factor calculation | m02-factor-expressions |
| Factor evaluation | domain-factor-research |
| Factor combination | m14-factor-combination |
| Backtesting | domain-backtest |