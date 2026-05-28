# Skill: connect

## Trigger
When the user asks to connect to the compute node, check node availability, or get the SSH address.

## Input
- Auto-fetched: current job queue via `squeue`

## Workflow

### Step 1: Query available nodes
Run the following on the login node:
```bash
squeue -u $USER --format="%i %j %N %T" -h
```

### Step 2: Extract node name
Parse the output to find nodes in RUNNING state. The node name is the third field (e.g., `gpu001`).

### Step 3: Output SSH command
Format and print a ready-to-copy SSH command:
```
Node: <node_name>
SSH:  ssh <YOUR_HPC_USER>@<node_name>.<YOUR_HPC_DOMAIN>
```

## Error Handling
- No running jobs: prompt the user to submit a job first, or allocate a node with `srun --pty bash`
- Multiple nodes: list all and ask the user which to use

## Notes
This is a prerequisite for `/alpha`, `/backtest`, and `/evaluate`.
