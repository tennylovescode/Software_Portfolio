# Incident Response Report — Template

> This is a blank reporting template. Populate it with evidence from a real, authorised lab investigation. Do not present hypothetical events as completed investigations.

## 1. Executive summary

- Incident title:
- Severity:
- Status:
- Environment:
- Date investigated:
- Analyst:

Summarise what happened, the affected asset, business/security impact, and current status.

## 2. Scope and evidence

List the affected lab assets, Wazuh alert IDs, relevant log sources, exported files, screenshots, and hashes of evidence files. Record collection times and timezone.

## 3. Timeline

| Time (UTC or stated timezone) | Event / observation | Evidence source |
|---|---|---|
| | | |

## 4. Detection and analysis

- Initial detection:
- Alert rule and severity:
- Indicators:
- Related events:
- MITRE ATT&CK mapping:
- Confirmed facts:
- Hypotheses requiring validation:

## 5. Root cause

Explain the verified entry point or triggering activity. Distinguish confirmed root cause from assumptions. If the available evidence is insufficient, state that clearly.

## 6. Containment, eradication and recovery

Describe actions actually performed, who performed them, and how their success was verified. For a lab exercise, include snapshot restoration and Atomic test cleanup.

## 7. Lessons learned

- What worked:
- What did not work:
- Detection gaps:
- Recommended rule/configuration changes:
- Preventive controls:

## 8. Appendix

Attach sanitised alert excerpts, relevant event IDs, screenshots, and a reproducible test procedure. Never include credentials, API keys, or unredacted personal data.
