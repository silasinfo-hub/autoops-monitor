import argparse
import time

import httpx
import psutil


def collect_metrics(host_name: str) -> dict:
    boot_time = psutil.boot_time()
    return {
        "host_name": host_name,
        "cpu_percent": psutil.cpu_percent(interval=1),
        "memory_percent": psutil.virtual_memory().percent,
        "disk_percent": psutil.disk_usage("/").percent,
        "uptime_seconds": int(time.time() - boot_time),
    }


def main():
    parser = argparse.ArgumentParser(description="AutoOps lightweight host agent")
    parser.add_argument("--api-url", required=True, help="Ex: http://localhost:8000/api/v1")
    parser.add_argument("--host-name", required=True, help="Host identifier")
    parser.add_argument("--api-key", required=True, help="API Key matching server .env")
    parser.add_argument("--interval", type=int, default=30, help="Seconds between heartbeats")
    args = parser.parse_args()

    endpoint = f"{args.api_url.rstrip('/')}/agents/heartbeat"
    headers = {"X-API-Key": args.api_key}

    while True:
        payload = collect_metrics(args.host_name)
        try:
            response = httpx.post(endpoint, json=payload, headers=headers, timeout=10)
            print(f"[{response.status_code}] Sent heartbeat for {args.host_name}")
        except httpx.HTTPError as exc:
            print(f"[ERROR] Failed to send heartbeat: {exc}")
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
