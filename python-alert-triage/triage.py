#!/usr/bin/env python3
"""Triage exported Wazuh alerts and optionally enrich IOCs with VirusTotal."""

from __future__ import annotations

import argparse
import ipaddress
import json
import os
import re
import sys
import urllib.error
import urllib.request
from collections.abc import Iterable
from pathlib import Path
from typing import Any

IPV4_RE = re.compile(r"(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?![\w.])")
HASH_RE = re.compile(r"(?i)\b(?:[a-f0-9]{32}|[a-f0-9]{40}|[a-f0-9]{64})\b")
VT_BASE_URL = "https://www.virustotal.com/api/v3"


def nested_get(data: dict[str, Any], dotted_path: str, default: Any = None) -> Any:
    """Read a dotted key path from nested dictionaries."""
    current: Any = data
    for part in dotted_path.split("."):
        if not isinstance(current, dict) or part not in current:
            return default
        current = current[part]
    return current


def load_alerts(path: str | Path) -> list[dict[str, Any]]:
    """Load a JSON array, single object, or newline-delimited JSON file."""
    raw = Path(path).read_text(encoding="utf-8")
    if not raw.strip():
        return []
    try:
        parsed = json.loads(raw)
        if isinstance(parsed, dict):
            return [parsed]
        if isinstance(parsed, list):
            if not all(isinstance(item, dict) for item in parsed):
                raise ValueError("JSON alert array must contain only objects")
            return parsed
        raise ValueError("Input JSON must be an object or an array of objects")
    except json.JSONDecodeError:
        alerts = []
        for line_number, line in enumerate(raw.splitlines(), start=1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_number}: {exc}") from exc
            if not isinstance(item, dict):
                raise ValueError(f"NDJSON line {line_number} must contain an object")
            alerts.append(item)
        return alerts


def extract_indicators(alert: dict[str, Any]) -> dict[str, list[str]]:
    """Extract IPv4 addresses and common file hashes from an alert."""
    serialised = json.dumps(alert, sort_keys=True)
    ips = set(IPV4_RE.findall(serialised))
    valid_ips = set()
    for candidate in ips:
        try:
            ipaddress.IPv4Address(candidate)
            valid_ips.add(candidate)
        except ipaddress.AddressValueError:
            continue
    hashes = set(HASH_RE.findall(serialised))
    return {"ips": sorted(valid_ips), "hashes": sorted(value.lower() for value in hashes)}


def is_public_ip(value: str) -> bool:
    """Return True only for globally routable IP addresses."""
    try:
        return ipaddress.ip_address(value).is_global
    except ValueError:
        return False


def calculate_priority(rule_level: int, vt_malicious: int = 0) -> tuple[int, str]:
    """Return an explainable 0-100 score and priority label."""
    level_score = round(max(0, min(rule_level, 15)) / 15 * 60)
    intel_score = round(max(0, min(vt_malicious, 10)) / 10 * 40)
    score = min(100, level_score + intel_score)
    if score >= 80:
        label = "CRITICAL"
    elif score >= 60:
        label = "HIGH"
    elif score >= 30:
        label = "MEDIUM"
    else:
        label = "LOW"
    return score, label


class VirusTotalClient:
    """Small VirusTotal v3 client using the Python standard library."""

    def __init__(self, api_key: str, timeout: int = 10) -> None:
        if not api_key:
            raise ValueError("VirusTotal API key is required")
        self.api_key = api_key
        self.timeout = timeout
        self.cache: dict[str, dict[str, Any]] = {}

    def lookup(self, indicator: str, kind: str) -> dict[str, Any]:
        cache_key = f"{kind}:{indicator}"
        if cache_key in self.cache:
            return self.cache[cache_key]
        if kind == "ip":
            endpoint = f"{VT_BASE_URL}/ip_addresses/{indicator}"
        elif kind == "file":
            endpoint = f"{VT_BASE_URL}/files/{indicator}"
        else:
            raise ValueError(f"Unsupported indicator type: {kind}")

        request = urllib.request.Request(
            endpoint,
            headers={"x-apikey": self.api_key, "Accept": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
            stats = payload.get("data", {}).get("attributes", {}).get("last_analysis_stats", {})
            result = {
                "malicious": int(stats.get("malicious", 0)),
                "suspicious": int(stats.get("suspicious", 0)),
                "harmless": int(stats.get("harmless", 0)),
                "undetected": int(stats.get("undetected", 0)),
                "status": "ok",
            }
        except urllib.error.HTTPError as exc:
            result = {"status": "error", "error": f"HTTP {exc.code}"}
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
            result = {"status": "error", "error": str(exc)}
        self.cache[cache_key] = result
        return result


def triage_alert(alert: dict[str, Any], client: VirusTotalClient | None = None) -> dict[str, Any]:
    """Normalise and score one Wazuh alert."""
    rule_level = nested_get(alert, "rule.level", 0)
    try:
        rule_level = int(rule_level)
    except (TypeError, ValueError):
        rule_level = 0

    indicators = extract_indicators(alert)
    enrichment: dict[str, dict[str, Any]] = {}
    malicious_total = 0

    if client:
        for ip in indicators["ips"]:
            if is_public_ip(ip):
                result = client.lookup(ip, "ip")
                enrichment[f"ip:{ip}"] = result
                malicious_total += int(result.get("malicious", 0))
        for file_hash in indicators["hashes"]:
            result = client.lookup(file_hash, "file")
            enrichment[f"hash:{file_hash}"] = result
            malicious_total += int(result.get("malicious", 0))

    score, priority = calculate_priority(rule_level, malicious_total)
    return {
        "timestamp": alert.get("timestamp") or alert.get("@timestamp") or "unknown",
        "agent": nested_get(alert, "agent.name", "unknown"),
        "rule_id": nested_get(alert, "rule.id", "unknown"),
        "rule_level": rule_level,
        "description": nested_get(alert, "rule.description", "Wazuh alert"),
        "priority": priority,
        "score": score,
        "indicators": indicators,
        "threat_intelligence": enrichment,
    }


def render_summary(results: Iterable[dict[str, Any]]) -> str:
    rows = list(results)
    lines = ["SOC ALERT TRIAGE", f"Alerts processed: {len(rows)}", ""]
    for item in sorted(rows, key=lambda row: row["score"], reverse=True):
        indicators = item["indicators"]
        all_iocs = indicators["ips"] + indicators["hashes"]
        lines.extend([
            f'[{item["priority"]}] {item["description"]}',
            f'  Agent: {item["agent"]}',
            f'  Rule: {item["rule_id"]} (level {item["rule_level"]})',
            f'  Indicators: {", ".join(all_iocs) if all_iocs else "None extracted"}',
            f'  Score: {item["score"]}/100',
            "",
        ])
    return "\n".join(lines).rstrip()


def main() -> int:
    parser = argparse.ArgumentParser(description="Triage exported Wazuh alerts.")
    parser.add_argument("--input", required=True, help="Path to Wazuh JSON or NDJSON export")
    parser.add_argument("--output", default="triage-report.json", help="Output JSON report path")
    parser.add_argument("--enrich", action="store_true", help="Opt in to VirusTotal lookups")
    args = parser.parse_args()

    try:
        alerts = load_alerts(args.input)
        client = None
        if args.enrich:
            api_key = os.getenv("VT_API_KEY")
            if not api_key:
                parser.error("--enrich requires the VT_API_KEY environment variable")
            client = VirusTotalClient(api_key)

        results = [triage_alert(alert, client) for alert in alerts]
        Path(args.output).write_text(json.dumps(results, indent=2), encoding="utf-8")
        print(render_summary(results))
        print(f"\nJSON report written to: {args.output}")
        return 0
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
