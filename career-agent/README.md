# Tenny Career Agent

A free-first, scheduled career assistant for South African software, data, cybersecurity and IT opportunities. It runs in GitHub Actions and uses public RSS feeds; no paid AI API, browser credits, passwords, or secret keys are required for the starter version.

## What it does
- Runs weekly in GitHub Actions (Monday, 07:00 UTC / 09:00 SAST).
- Collects public job-search results from Google News RSS queries.
- Deduplicates links and ranks listings against the candidate profile.
- Keeps roles scoring 65+ in a CSV and Markdown report.
- Creates tailored application preparation notes and LinkedIn post ideas locally from templates.
- Never submits applications, sends messages, or changes LinkedIn/GitHub content. It prepares drafts for your approval.

## Candidate profile
Edit `config/profile.json` before relying on the scores. The initial profile reflects details supplied by the user: South African citizen with work authorisation; BSc Computer Science and Physics at UWC; entering final year in 2027; Python and Java; currently developing C#; intermediate Linux and networking; computational physics demonstrator experience; interested in software development, data, cybersecurity and IT. Do not represent a skill as professional experience unless the CV supports it.

## Run locally
Python 3.11+
```bash
python -m pip install -r requirements.txt
python src/run.py
```

## GitHub Actions
Enable Actions in repository settings if needed. The workflow runs weekly and can also be started manually from Actions → Career Agent → Run workflow. Reports are committed to `career-agent/output/`.

## Free-tier caveats
GitHub Actions has usage limits and public RSS endpoints can change or rate-limit. This starter uses no paid API. GitHub-hosted runners are not an always-on server. It cannot bypass logins, CAPTCHAs, job-board restrictions, or submit forms. The 10 applications/week and 5 recruiter messages/week are planning limits, not automatic sending.

## Next integrations
Add approved, read-only job feeds first. Any account-based application or messaging integration must be explicitly connected and reviewed. Keep credentials in GitHub Actions secrets; never put tokens in this repository.
