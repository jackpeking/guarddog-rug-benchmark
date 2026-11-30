"""Reproducible client-side benchmark for GuardDog pre-trade safety API."""

import argparse
import csv
import os
import statistics
import time
import httpx

API_URL = "https://api.guarddog.top/v1/check"


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, int(round((p / 100.0) * (len(ordered) - 1)))))
    return ordered[idx]


def run(csv_path: str) -> None:
    headers = {}
    token = os.getenv("ATG_TOKEN")
    if token:
        headers["X-ATG-Token"] = token

    rows = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    if not rows:
        print("No rows found in CSV.")
        return

    latencies_ms: list[float] = []
    verdicts = {"PASS": 0, "WARN": 0, "BITE": 0, "OTHER": 0}
    matched = 0
    errors = 0

    with httpx.Client(timeout=10.0) as client:
        for row in rows:
            chain = row["chain"].strip()
            address = row["address"].strip()
            expected = row["expected_label"].strip().lower()

            t0 = time.perf_counter()
            try:
                resp = client.get(
                    API_URL,
                    params={"chain": chain, "target": address, "action": "swap"},
                    headers=headers,
                )
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                if resp.status_code != 200:
                    errors += 1
                    print(f"[HTTP {resp.status_code}] {chain}:{address}")
                    continue

                data = resp.json()
                verdict = str(data.get("verdict", "OTHER")).upper()
                latencies_ms.append(elapsed_ms)
                verdicts[verdict if verdict in verdicts else "OTHER"] += 1

                is_match = (expected == "safe" and verdict in {"PASS", "WARN"}) or (
                    expected == "risky" and verdict in {"WARN", "BITE"}
                )
                if is_match:
                    matched += 1

                print(
                    f"[{verdict}] {chain}:{address[:10]}... | {elapsed_ms:.1f} ms | "
                    f"expected={expected} | match={is_match}"
                )
            except Exception as exc:
                errors += 1
                print(f"[ERROR] {chain}:{address} -> {exc}")

    total_ok = len(latencies_ms)
    print("\n--- Benchmark Summary ---")
    print(f"Total rows: {len(rows)} | Success: {total_ok} | Errors: {errors}")
    print(f"Verdicts: {verdicts}")
    if total_ok:
        acc = (matched / total_ok) * 100.0
        print(f"Expected-label match rate: {acc:.1f}% ({matched}/{total_ok})")
        print(
            f"Latency (ms) -> P50: {statistics.median(latencies_ms):.1f} | "
            f"P95: {percentile(latencies_ms, 95):.1f} | "
            f"Max: {max(latencies_ms):.1f}"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Benchmark GuardDog API accuracy and latency.")
    parser.add_argument("--csv", default="sample_tokens.csv", help="Path to labeled token CSV")
    args = parser.parse_args()
    run(args.csv)
