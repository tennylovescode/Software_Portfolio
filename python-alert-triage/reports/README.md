# Incident Response Reports

The project is intended to produce three evidence-based case studies after the lab is running:

1. **Authentication attack / brute-force pattern** — investigate repeated failed SSH authentication events, identify the source and affected account, establish a timeline, and recommend controls such as MFA, key-based authentication, rate limiting, and alert tuning.
2. **Persistence indicator** — investigate a benign Run-key modification in a disposable Windows VM, correlate Sysmon registry telemetry with Wazuh, verify cleanup, and explain the persistence technique without deploying malware.
3. **Phishing investigation tabletop** — analyse a synthetic phishing email and its indicators without sending it or opening live malicious links. Record sender/domain/header clues, attachment or URL indicators, user impact assumptions, containment recommendations, and evidence limitations.

Use `incident-report-template.md` for each case. These are planned exercises, not completed incident investigations. A report should only be marked complete when its timeline and conclusions are supported by collected evidence.
