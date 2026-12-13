#!/usr/bin/env python3
"""Send concurrent status requests and count which API replica handled each one."""
from __future__ import annotations

import argparse
import json
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.error import URLError, HTTPError
from urllib.request import Request, urlopen


def fetch(url: str) -> tuple[str | None, float, str | None]:
    start = time.perf_counter()
    try:
        request = Request(url, headers={"Cache-Control": "no-cache"})
        with urlopen(request, timeout=8) as response:
            payload = json.loads(response.read().decode("utf-8"))
            return payload.get("instance"), time.perf_counter() - start, None
    except (URLError, HTTPError, TimeoutError, json.JSONDecodeError) as exc:
        return None, time.perf_counter() - start, str(exc)


def main() -> None:
    parser = argparse.ArgumentParser(description="CloudQuiz concurrent request test")
    parser.add_argument("--url", default="http://localhost:8080/api/status")
    parser.add_argument("--requests", type=int, default=60)
    parser.add_argument("--workers", type=int, default=12)
    args = parser.parse_args()
    if args.requests < 1 or args.workers < 1:
        parser.error("--requests and --workers must both be at least 1")

    started = time.perf_counter()
    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = [executor.submit(fetch, args.url) for _ in range(args.requests)]
        for future in as_completed(futures):
            results.append(future.result())
    elapsed = time.perf_counter() - started

    distribution = Counter(instance for instance, _, error in results if instance)
    errors = [error for _, _, error in results if error]
    latencies = sorted(duration for _, duration, error in results if not error)
    print(f"CloudQuiz load test: {args.requests} requests, {args.workers} concurrent workers")
    print(f"Completed: {len(latencies)} / {args.requests}; errors: {len(errors)}; elapsed: {elapsed:.2f}s")
    if latencies:
        median = latencies[len(latencies) // 2]
        print(f"Average response: {sum(latencies) / len(latencies) * 1000:.1f} ms")
        print(f"Median response:  {median * 1000:.1f} ms")
        print("Requests handled by application replica:")
        for instance, count in sorted(distribution.items()):
            print(f"  {instance}: {count}")
    if errors:
        print("First error:", errors[0])


if __name__ == "__main__":
    main()
