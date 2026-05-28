# Skill: backtest

## Trigger
When the user asks to backtest a factor, run a backtest, or evaluate a factor's performance.
Also triggered automatically after a successful `/alpha` run.

## Input
- User provides: factor name (or directory for batch mode)
- Auto-fetched: node address from `/connect`

## Workflow

### Step 1: Confirm factor file exists
```bash
ssh <NODE> "ls output/factors/<factor_name>.parquet"
```

### Step 2: Run backtest
**Single factor:**
```bash
ssh <NODE> "cd <PROJECT_DIR> && nohup python <BACKTEST_SCRIPT> --factor <factor_name> > output/logs/bt_<factor_name>.log 2>&1 &"
```

**Batch (all factors in directory):**
```bash
ssh <NODE> "cd <PROJECT_DIR> && for f in output/factors/*.parquet; do python <BACKTEST_SCRIPT> --factor $(basename $f .parquet); done"
```

### Step 3: Wait and monitor
Poll log every 60 seconds:
```bash
ssh <NODE> "tail -10 output/logs/bt_<factor_name>.log"
```

### Step 4: Extract and display results
Parse the backtest report and surface these metrics:

| Metric | Target |
|--------|--------|
| IC Mean | > 0.03 |
| IC IR | > 0.4 |
| Rank IC Mean | > 0.03 |
| Rank IC IR | > 0.4 |
| Top decile annual return | > benchmark |
| Monotonicity | Long > Short across deciles |

Output format — single factor:
```
Factor: <name>
IC: <mean> (IR: <ir>)  |  Rank IC: <mean> (IR: <ir>)
Top10%: <ann_ret>  Bot10%: <ann_ret>  L/S Sharpe: <sharpe>
Monotonic: Yes / No
```

## Error Handling
- Missing factor file: trigger `/alpha` to recompute
- Backtest script not found: show expected path, ask user to confirm `<BACKTEST_SCRIPT>`
- All-NaN output: check factor shift logic

## Linked Skills
- Results automatically fed into `/evaluate` if batch mode
