# Software Engineering Portfolio

A collection of practical projects demonstrating software development, cloud architecture, concurrent programming, data analysis and scientific computing.

## Projects

| Project | Technologies | Overview |
|---|---|---|
| [GridMind — Energy Intelligence](./gridmind-energy-intelligence/) | Python, scikit-learn, SciPy, Streamlit, Plotly | Forecasts simulated electricity demand, flags anomalous observations and optimises battery dispatch under physical constraints |
| [Bitcoin Data Scraper & Analyser](./bitcoin-data-scraper/) | Python, CoinGecko API, JSON, CSV, Matplotlib | Retrieves BTC/USD market snapshots, stores timestamped observations, calculates descriptive statistics and plots recorded prices |
| [Secure Local Password Manager](./password-manager/) | Python, cryptography, PBKDF2, Fernet | Encrypts a local credential vault using a key derived from a master password; includes password generation and retrieval |
| [Flask To-Do Application](./flask-todo-app/) | Python, Flask, SQLite | Authenticated task management with CRUD operations, password hashing and validation |
| [Serverless REST API](./serverless-rest-api/) | AWS Lambda, API Gateway, DynamoDB, CloudWatch | Serverless task API with validation, logging and error handling |
| [Static Website Deployment](./aws-static-website/) | HTML, CSS, JavaScript, S3, CloudFront | Responsive static portfolio site and AWS deployment guide |
| [Multi-Threaded Task Scheduler](./multithreaded-task-scheduler/) | Python, threading, queues | Concurrent task execution with worker threads and safe queue handling |
| [SOC Alert Triage & Threat Intelligence](./python-alert-triage/) | Python, Wazuh JSON, VirusTotal API | Parses exported security alerts, extracts indicators, optionally enriches IOCs and prioritises investigations |

Each project has its own README with setup and usage instructions. Cloud deployment guides describe configuration requirements; actual deployment requires the relevant cloud account and resources.

## Getting started

Open a project folder and follow its README. Python projects list their dependencies and tests. To run the new projects' unit tests, install each folder's requirements and run:

```bash
python -m unittest discover -s tests -v
```

## Notes

- The Bitcoin analyser uses CoinGecko's public API; availability and rate limits are controlled by the provider.
- The password manager is an educational local application, not an independently audited enterprise password manager. Read its security notes before storing real credentials.
- Never commit real passwords, API keys, private vault files or other secrets.

## Author

GitHub: [@tennylovescode](https://github.com/tennylovescode)
