---
name: ptrader-usage
description: "Ptrader回测执行. LofiEx, Position, 自定义回测. Triggers: ptrader, LofiEx, Position, backtest, custom, 自定义, 回测"
user-invocable: true
---

# Ptrader Usage

> **Utility: Backtest Execution**

Using Ptrader for custom backtest logic and execution.

## Core Question

**How do I use Ptrader for custom backtesting?**

## Ptrader Components

```python
from alphamaster.ptrader import LofiEx, Position, prepare_engine_input
from alphamaster.rack_bt import BacktestRack
```

### LofiEx

```python
# Main backtest engine
engine = LofiEx(engine_input)
```

### Position

```python
# Individual position tracking
position = Position(
    code="AAPL",
    size=100,
    entry_price=150.0,
    entry_date=date(2023, 1, 3),
)
```

### prepare_engine_input

```python
# Prepare backtest input from Rack
engine_input = prepare_engine_input(rack_bt.get_data())
```

## BacktestRack

```python
from alphamaster.rack_bt import BacktestRack

# Load data for backtest
rack_bt = BacktestRack()
rack_bt.load_prices("2023-01-01", "2023-12-31")
rack_bt.set_factor(factor_df)

# Get data for engine
bt_data = rack_bt.get_data()
```

## Workflow

### Step 1: Load Data

```python
from alphamaster.rack_bt import BacktestRack

rack_bt = BacktestRack()
rack_bt.load_prices("2023-01-01", "2023-12-31")
rack_bt.set_factor(factor_df)
```

### Step 2: Prepare Engine Input

```python
from alphamaster.ptrader import prepare_engine_input

engine_input = prepare_engine_input(rack_bt.get_data())
```

### Step 3: Create Engine

```python
from alphamaster.ptrader import LofiEx

engine = LofiEx(engine_input)
```

### Step 4: Run Backtest

```python
# Run with weights
result = engine.run(weight_df)
```

## Advanced Usage

### Custom Rebalancing Logic

```python
from alphamaster.ptrader import LofiEx

class CustomEngine(LofiEx):
    def rebalance(self, date, positions, target_weights):
        """Custom rebalancing logic."""
        # Your logic here
        return new_positions
```

### Transaction Cost Modeling

```python
# Estimate transaction costs
def estimate_cost(old_weights, new_weights, price_df):
    """Estimate transaction costs in basis points."""
    turnover = (old_weights - new_weights).abs().sum()
    cost_bps = turnover * 50  # 50 bps per turnover unit
    return cost_bps
```

### Performance Analysis

```python
# Get daily results
daily = engine.get_daily_results()

# Analyze
daily.with_columns([
    pl.col("return").cumprod().alias("equity_curve"),
    (pl.col("return") - pl.col("benchmark")).alias("alpha"),
])
```

## Common Patterns

### Full Custom Backtest

```python
from alphamaster.rack_bt import BacktestRack
from alphamaster.ptrader import LofiEx, prepare_engine_input

def custom_backtest(factor_df, start_date, end_date):
    # 1. Setup
    rack_bt = BacktestRack()
    rack_bt.load_prices(start_date, end_date)
    rack_bt.set_factor(factor_df)

    # 2. Prepare
    engine_input = prepare_engine_input(rack_bt.get_data())
    engine = LofiEx(engine_input)

    # 3. Generate weights
    weight_df = generate_weights(rack_bt.get_data())

    # 4. Run
    result = engine.run(weight_df)

    return result
```

## Error Handling

| Issue | Solution |
|-------|----------|
| "Missing price data" | Check rack_bt loaded prices |
| "Weight mismatch" | Ensure weights sum to 1 |
| "Date alignment" | Check weight_df dates are valid |

## Trace Up ↑

| Task | Ptrader Usage |
|------|-------------|
| Stock selection | Use rack_bt to prepare |
| Factor evaluation | First analyze with polens |

## Related Skills

| When | See |
|------|-----|
| Backtesting basics | domain-backtest |
| Factor analysis | polens-usage |
| Rack usage | rack-usage |