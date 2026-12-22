# Reviewer workflow (v0.4)

FitRisk produces a queue. **A person makes every decision.** The tool only records that decision
next to the flag, with who made it and why.

## 1. Build the queue

```bash
python -m fitrisk.cli data/synthetic_fit_specs.csv --json queue.json --sensitivity
```

The JSON records the config fingerprint and a hash of the input file.

## 2. Record a decision

```bash
python -m fitrisk.review record --queue queue.json --log decisions.jsonl \
  --row SYN-TEE-01/L --decision request_remeasure --reviewer "Fictional Reviewer A" \
  --rationale "Chest 1.6 cm over tolerance; remeasure two more samples before deciding."
```

| Decision | Meaning |
|---|---|
| `accept_flag` | Reviewer agrees the row needs action before production |
| `dismiss_flag` | Reviewer judges the flag doesn't need action (rationale required) |
| `request_remeasure` | Measurements should be taken again |
| `request_data` | Missing or inconsistent inputs must be supplied first |
| `defer` | Parked, with a reason |

There is **no approve, sign-off or release decision**. Anything that looks like one is rejected.
Production approval happens outside FitRisk, under the brand's own process.

A rationale of at least 10 characters and a reviewer name are required for every record.

## 3. See the status

```bash
python -m fitrisk.review status --queue queue.json --log decisions.jsonl
python -m fitrisk.html_view --queue queue.json --log decisions.jsonl --out queue.html
```

The HTML page is static and read-only: no forms, buttons or scripts. It shows every row's tool
status, score, coverage, drivers, data gaps and the latest human decision.

## Audit log

- `decisions.jsonl` is append-only. Each record stores the tool's status and score at the time,
  the config fingerprint, the input hash and a hash chain link to the previous record.
- Editing, deleting or reordering a record breaks the chain, and every command refuses to read
  the log.
- A decision made on a different input file or config is shown as **stale**, so it never silently
  carries over to new data or new rules.

## Example

`examples/example_decisions.jsonl` and `examples/review_queue.html` show three fictional
decisions on the synthetic queue.
