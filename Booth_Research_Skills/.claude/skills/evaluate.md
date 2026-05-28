# Skill: evaluate

## Trigger
When the user asks to compare factors, summarize results, rank factors, or evaluate multiple backtests.

## Input
- User provides: directory path containing backtest reports (default: `output/reports/`)
- Auto-fetched: all report files under that path

## Workflow

### Step 1: Scan for reports
```bash
ssh <NODE> "find output/reports/ -name '*.json' -o -name '*.csv' | sort"
```

### Step 2: Extract key metrics per factor
For each report file, parse:
- IC Mean, IC IR
- Rank IC Mean, Rank IC IR
- Top decile ann. return + Sharpe
- Bottom decile ann. return + Sharpe
- Long-short Sharpe
- Monotonicity flag

### Step 3: Output

**Single factor** — inline summary:
```
<factor_name>: IC=<val> (IR=<val>), RankIC=<val> (IR=<val>), LS_Sharpe=<val>
```

**Multiple factors** — ranked table (sorted by Rank IC IR desc):

| Factor | IC | IC IR | Rank IC | Rank IC IR | LS Sharpe | Monotonic |
|--------|----|-------|---------|------------|-----------|-----------|
| ...    |    |       |         |            |           |           |

### Step 4: Recommend
After the table, provide a 1-2 sentence recommendation on which factor(s) to carry forward.

## Error Handling
- Empty directory: remind user to run `/backtest` first
- Inconsistent report format: flag the offending file and skip it

## Linked Skills
- Strong factors can be developed further with `/alpha` (variations) or submitted to the pool
