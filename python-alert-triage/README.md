# SOC Alert Triage & Threat Intelligence Tool

A Python command-line tool for triaging exported Wazuh alerts. It normalises alert fields, extracts IP addresses and file hashes, optionally enriches public indicators with VirusTotal, calculates a transparent priority score, and writes an investigation summary.

## Features

- Read Wazuh JSON exports as a JSON array, a single JSON object, or newline-delimited JSON (NDJSON).
- Extract IPv4 addresses and MD5, SHA-1, and SHA-256 hashes from common alert fields and nested event data.
- Avoid sending private, loopback, link-local, reserved, and documentation IP addresses to external services.
- Optional VirusTotal enrichment for public IP addresses and file hashes.
- Explainable severity scoring with Critical, High, Medium, and Low priority bands.
- Export triage results as JSON and print a human-readable summary.
- Unit tests using only Python's standard library.

## Requirements

- Python 3.10+
- Optional: a VirusTotal API key for live enrichment.

No third-party Python packages are required.

## Quick start

```bash
git clone https://github.com/tennylovescode/Software_Portfolio.git
cd Software_Portfolio/python-alert-triage
python -m unittest discover -s tests -v
python triage.py --input samples/wazuh-alerts.json --output triage-report.json
```

The sample uses documentation-only IP addresses and a synthetic hash. It is safe for offline demonstration and will not produce real threat-intelligence findings.

## VirusTotal enrichment

Set your API key as an environment variable. Do not put API keys in source code or commit them.

Linux/macOS:
```bash
export VT_API_KEY="your_api_key"
python triage.py --input samples/wazuh-alerts.json --output triage-report.json --enrich
```

PowerShell:
```powershell
$env:VT_API_KEY="your_api_key"
python triage.py --input samples/wazuh-alerts.json --output triage-report.json --enrich
```

VirusTotal's public API has usage limits and terms. The tool makes one lookup per unique eligible indicator and reports lookup errors without stopping the full triage run. Enrichment is opt-in; without `--enrich`, the program performs offline analysis only.

## Input format

Export alerts from Wazuh as JSON. The parser accepts a JSON array, one alert object, or one JSON object per line. It recognises common Wazuh fields such as `timestamp`, `rule.id`, `rule.level`, `rule.description`, `agent.name`, `data.srcip`, `data.dstip`, and `full_log`.

Example:
```json
{
  "timestamp": "2026-12-24T10:15:00Z",
  "rule": {"id": "5710", "level": 10, "description": "Multiple authentication failures"},
  "agent": {"name": "linux-endpoint"},
  "data": {"srcip": "198.51.100.24"},
  "full_log": "Repeated failed SSH login attempts from 198.51.100.24"
}
```

## How prioritisation works

The score is deliberately simple and explainable:

- Wazuh rule level contributes up to 60 points.
- VirusTotal malicious detections contribute up to 40 points when enrichment is enabled.
- Priority bands: Critical (80+), High (60–79), Medium (30–59), Low (0–29).

This is a triage aid, not a definitive verdict. Validate context, asset criticality, false-positive history, and the original event before taking action. VirusTotal results can be incomplete or stale.

## Example output

```text
SOC ALERT TRIAGE
Alerts processed: 1

[MEDIUM] Multiple authentication failures
  Agent: linux-endpoint
  Rule: 5710 (level 10)
  Indicators: 198.51.100.24
  Score: 40/100
```

The score shown above is an illustrative offline result; the sample IP is reserved for documentation and cannot be treated as a real hostile source.

## Security and privacy notes

- Review exported logs before processing; logs may contain usernames, hostnames, internal addresses, and other sensitive information.
- Enrichment sends eligible public IP addresses and file hashes to VirusTotal. Only enable it when you are authorised to share those indicators.
- Never commit API keys, production logs, or sensitive incident data.
- Do not use the tool as an automated blocking or containment system.

## Limitations and next steps

This version ingests Wazuh JSON exports; it does not connect to a live Wazuh manager or indexer. A future extension could add authenticated Wazuh API retrieval, caching, additional threat-intelligence providers, asset criticality, and analyst feedback.

## SOC lab extension

The `lab/` folder contains a Wazuh home-lab deployment guide, starter local detection rules, and an exercise evidence log. The `reports/` folder contains an incident-report template and a plan for three evidence-based case studies. These are setup materials; they do not claim that the lab has been deployed or that simulations have been run.

- [Home SOC lab setup](lab/README.md)
- [Starter Wazuh local rules](lab/wazuh-local-rules.xml)
- [Exercise evidence log](lab/EXERCISE-LOG.md)
- [Incident response reports](reports/README.md)

GitHub Actions runs the unit tests and sample triage command when this project changes. Check the repository's Actions tab for the latest run status.

## Project status

Initial working implementation with offline parsing, explainable scoring, optional VirusTotal enrichment, sample data, and unit tests.
