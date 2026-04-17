---
name: alpha-data-guide
description: "Alpha Lab数据查询指南. 数据获取、交易日历、行情数据. Triggers: datacenter, get_tradingdays, read_data, jy, 行情, 数据, 交易日, stock, 股票"
user-invocable: true
---

# Alpha Data Guide

> **Utility: Data Access Layer**

Complete guide to data retrieval in Alpha Lab using the `datacenter` module.

## Core Modules

```python
import datacenter as dc
from tool_box.xcals import api
```

### 1. Trading Days Calendar

```python
from tool_box.xcals import api

# 获取交易日列表
trading_days = api.get_tradingdays("2023-01-01", "2023-12-31")
# Returns: Polars DataFrame with trading dates

# 获取指定日期前后的交易日
next_trading_day = api.get_tradingdays(start_date="2023-01-01", end_date="2023-12-31", direction="forward", offset=5)
```

### 2. Market Data (K线数据)

```python
import datacenter as dc

# 读取股票日线数据
df = dc.md.read_data_batch(
    start_date="2023-01-01",
    end_date="2023-12-31",
    instrument=dc.Instrument.STOCK,
    data_type=dc.DataType.KLINE_DAY
)

# data_type 选项:
# - KLINE_DAY: 日线
# - KLINE_1M: 1分钟线
# - KLINE_5M: 5分钟线
# - KLINE_15M: 15分钟线
# - KLINE_30M: 30分钟线
# - KLINE_60M: 60分钟线
# - KLINE_WEEK: 周线
# - KLINE_MONTH: 月线
```

### 3. Reference Data (基础信息)

```python
import datacenter as dc

# 可用股票列表
stocks = dc.jy.asset(date="2023-01-01")
# Returns: 能在指定日期交易的股票列表

# 行业分类
industry = dc.jy.industry(date="2023-01-01")
# Returns: 股票行业分类

# 复权因子
adj_factors = dc.jy.adj_factors(date="2023-01-01")
# Returns: 前后复权因子，用于价格调整

# 板块分类
sector = dc.jy.sector(date="2023-01-01")
# Returns: 股票板块信息
```

### 4. Financial Data (财务数据)

```python
# 获取财务数据
financial = dc.jy.financial(date="2023-12-31")
# Returns: 财务指标 (PE, PB, ROE等)

# 获取估值数据
valuation = dc.jy.valuation(date="2023-12-31")
```

## Common Patterns

### Pattern 1: Load Price Data with Date Range

```python
import polars as pl
import datacenter as dc

def load_price_data(start_date: str, end_date: str) -> pl.DataFrame:
    """Load daily price data for stocks."""
    df = dc.md.read_data_batch(
        start_date=start_date,
        end_date=end_date,
        instrument=dc.Instrument.STOCK,
        data_type=dc.DataType.KLINE_DAY
    )
    # Standard columns: date, code, open, high, low, close, volume, amount
    return df
```

### Pattern 2: Get Trading Days for Rebalancing

```python
from tool_box.xcals import api

def get_rebalance_dates(start_date: str, end_date: str, frequency: str = "W") -> list:
    """Get rebalance dates based on frequency.

    Args:
        frequency: "D" (daily), "W" (weekly), "M" (monthly)
    """
    all_days = api.get_tradingdays(start_date, end_date)

    if frequency == "W":
        # Get last trading day of each week
        return all_days.filter(pl.col("date").dt.week() != pl.col("date").shift(1).dt.week())
    elif frequency == "M":
        # Get last trading day of each month
        return all_days.filter(pl.col("date").dt.month() != pl.col("date").shift(1).dt.month())

    return all_days
```

### Pattern 3: Get Stocks with Filters

```python
import datacenter as dc

def get_tradeable_stocks(date: str, min_volume: float = 1_000_000) -> pl.DataFrame:
    """Get stocks that are tradeable and meet volume threshold."""
    stocks = dc.jy.asset(date=date)
    industry = dc.jy.industry(date=date)

    # Merge to get industry info
    stocks_with_industry = stocks.join(industry, on="code", how="left")

    return stocks_with_industry.filter(pl.col("volume") >= min_volume)
```

## Data Schema

### K线数据列

| 列名 | 类型 | 说明 |
|------|------|------|
| date | Date | 交易日期 |
| code | String | 股票代码 |
| open | Float64 | 开盘价 |
| high | Float64 | 最高价 |
| low | Float64 | 最低价 |
| close | Float64 | 收盘价 |
| volume | Float64 | 成交量 |
| amount | Float64 | 成交额 |

### 基础信息列

| 列名 | 类型 | 说明 |
|------|------|------|
| code | String | 股票代码 |
| name | String | 股票名称 |
| industry | String | 所属行业 |
| sector | String | 所属板块 |

## Trace to Skills

| Data Task | Skill |
|-----------|-------|
| Calculate returns from price data | m09-return-factors |
| Handle missing prices (stop trading) | m04-null-handling |
| Group by stock for calculations | m03-grouping-aggregation |
| Load into Rack for analysis | rack-usage |

## Error Handling

| Issue | Solution |
|-------|----------|
| "No trading days found" | Check date format (YYYY-MM-DD) |
| "No data for date range" | Verify instrument type and data_type |
| "Missing columns" | Check if specific data type is available |

## Related Skills

| When | See |
|------|-----|
| Load data into Rack | rack-usage |
| Calculate factors | m02-factor-expressions |
| Handle stop trading stocks | m04-null-handling |