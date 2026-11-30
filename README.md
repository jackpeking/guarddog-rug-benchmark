# GuardDog Public Verification Benchmark

Reproducible, client-side benchmark script to independently verify **GuardDog (`GET https://api.guarddog.top/v1/check?chain={chain}&target={address}&action={swap|approve}`)** verdict accuracy (`PASS` / `WARN` / `BITE`) and latency (`hot-cache sub-50ms, cold path <1s`) on your own hardware and network.

## Why This Repo Exists
Security tools for autonomous trading agents should be verifiable, not a black box. Anyone can run this script against public control tokens or any labeled rug-pull / honeypot CSV (such as subsets of the ACM SolRPDS dataset).

## Quickstart

```bash
pip install httpx
python run_benchmark.py --csv sample_tokens.csv
```

> **Batch Size & Quota Note**: Anonymous IPs are limited to **50 checks/day**. Running a 1,000-address batch (e.g., an ACM SolRPDS subset) requires a beta `X-ATG-Token` — request one instantly at [guarddog.top/token](https://guarddog.top/token) (or DM `@OnchainGuardDog`).

```bash
export ATG_TOKEN="your_beta_token"
python run_benchmark.py --csv your_labeled_dataset.csv
```

## Performance Reference
- Expected latency profile: **hot-cache sub-50ms, cold path <1s** (actual end-to-end RTT varies with client region and cache warmth).

## CSV Schema
`chain,address,expected_label,notes`
- `chain`: `eth` | `bsc` | `sol` | `base`
- `expected_label`: `safe` (expects `PASS` or `WARN`) or `risky` (expects `WARN` or `BITE`)
