# 🛡️ DevSecOps Security Scanner Platform

**Automated Vulnerability Analysis Platform for Dependencies in Production Environments**

[![Python](https://img.shields.io/badge/Python-3.11-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115.5-green)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-ready-blue)](https://www.docker.com/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Security](https://img.shields.io/badge/security-API%20Key%20%2B%20Rate%20Limit-success)]()

> **Developed by:** Otávio Augusto De Souza Tavares  
> **LinkedIn:** [linkedin.com/in/otavioaugustodesouzatavares](https://linkedin.com/in/otavioaugustodesouzatavares)  
> **GitHub:** [github.com/OtavioTavaresDev](https://github.com/OtavioTavaresDev)

---

## 📋 Table of Contents

- [🔥 The Problem](#-the-problem)
- [💡 The Solution](#-the-solution)
- [🏗️ System Architecture](#️-system-architecture)
- [⚙️ Technologies Used](#️-technologies-used)
- [🔒 Built-in Security](#-built-in-security)
- [📦 Project Structure](#-project-structure)
- [🚀 How to Run](#-how-to-run)
- [📊 Usage Examples](#-usage-examples)
- [📄 Exportable Reports](#-exportable-reports)
- [🧪 Tests Performed](#-tests-performed)
- [📈 Roadmap & Future Improvements](#-roadmap--future-improvements)
- [📝 License](#-license)
- [🤝 Contact](#-contact)

---

## 🔥 The Problem

**85% of security breaches in modern applications stem from outdated or vulnerable third-party dependencies.**  
Development teams often lack visibility into which libraries are compromised until an incident occurs. Commercial tools are expensive, complex, and frequently fail to integrate with agile workflows.

---

## 💡 The Solution

The **DevSecOps Security Scanner Platform** is an **open-source**, **lightweight**, **containerized** solution that automates vulnerability detection in **Python** and **Node.js** project dependencies.

### Key Differentiators:
- **Isolated execution in Docker containers** – no pollution of the local environment.
- **Asynchronous processing** with Redis queues – scalable and resilient.
- **Professional reports** in PDF, Excel, and SQL – ready for stakeholder presentations.
- **Built-in security** – authentication, rate limiting, and non‑root containers.
- **CI/CD ready** – can be integrated into GitHub Actions, GitLab CI, etc.

---

## 🏗️ System Architecture
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│ Client │─────▶│ API │─────▶│ Redis │
│ (curl/UI) │◀─────│ (FastAPI) │◀─────│ (Queue) │
└─────────────┘ └─────────────┘ └─────────────┘
│ │
▼ ▼
┌─────────────┐ ┌─────────────┐
│ PostgreSQL │ │ Worker │
│ (Results) │ │ (RQ) │
└─────────────┘ └─────────────┘
│
▼
┌─────────────┐
│ Scanners │
│ safety/npm │
└─────────────┘

text

### Execution Flow:

1. **Client** sends `POST /scan` with the repository URL and an **API Key**.
2. **API** validates the key, creates a database record with `status = "pending"`, and queues the job in **Redis**.
3. **Worker** (RQ) consumes the job:
   - Updates status to `"running"`.
   - Clones the repository into a temporary directory.
   - Executes the appropriate scanners (`safety` for Python, `npm audit` for Node.js).
   - Collects vulnerabilities, normalizes severities, and extracts descriptions/recommendations.
   - Updates status to `"completed"` and stores the result in **PostgreSQL**.
4. **Client** retrieves `GET /scan/{id}` to obtain the detailed report.
5. **Exportable reports** (PDF, Excel, SQL) can be downloaded via specific endpoints.

---

## ⚙️ Technologies Used

| Category                | Technology                                          | Justification                                                                 |
|-------------------------|-----------------------------------------------------|-------------------------------------------------------------------------------|
| **Language**            | Python 3.11                                         | Rich ecosystem for security and automation.                                   |
| **API Framework**       | FastAPI                                             | High performance, automatic documentation (Swagger), and async support.       |
| **Database**            | PostgreSQL 15                                       | Reliability, JSON support, and ACID transactions.                             |
| **Message Queue**       | Redis + RQ                                          | Decoupling between API and Workers, ensuring scalability.                     |
| **Containerization**    | Docker + Docker Compose                             | Full isolation, portability, and easy deployment.                             |
| **Scanners**            | `safety` (Python), `npm audit` (Node.js)            | Mature tools updated regularly.                                               |
| **Report Generation**   | ReportLab (PDF), OpenPyXL (Excel)                   | Professional and customizable output.                                         |
| **Security**            | API Key, SlowAPI (Rate Limiting), non‑root containers | Protection against unauthorized access and abuse.                            |

---

## 🔒 Built-in Security

The platform was developed following **DevSecOps** principles, with security embedded from the start:

| Layer                     | Implementation                                                                 |
|---------------------------|--------------------------------------------------------------------------------|
| **Authentication**        | API Key required for all sensitive endpoints (header `x-api-key`).             |
| **Rate Limiting**         | Limited to **5 requests/minute per IP** (configurable).                        |
| **Hardened Containers**   | Execution with **non‑root** user (`appuser`), following Docker best practices. |
| **Conditional Documentation** | Swagger UI can be disabled in production via `ENABLE_DOCS=false`.          |
| **Network Isolation**     | Internal services (Redis, PostgreSQL) are not exposed to external networks.    |
| **Timeouts & Limits**     | 3‑minute timeout for scans and 2GB memory limit for the Worker.                |

---

## 📦 Project Structure
devsecops-scanner/
├── backend/ # FastAPI API
│ ├── app/
│ │ ├── init.py
│ │ ├── main.py # REST endpoints and main logic
│ │ ├── models.py # SQLAlchemy models (Scan table)
│ │ ├── schemas.py # Pydantic schemas for validation
│ │ ├── database.py # PostgreSQL connection
│ │ ├── config.py # Environment‑based configuration
│ │ ├── tasks.py # RQ job queuing
│ │ ├── reporting.py # PDF, Excel, and SQL generation
│ │ └── utils/
│ │ └── logger.py # Structured logger
│ ├── requirements.txt # Python dependencies
│ └── Dockerfile # API image (non‑root)
├── worker/ # RQ Worker & Scanners
│ ├── worker.py # Consumes jobs and updates status
│ ├── scanner.py # Python and Node.js scanner logic
│ ├── requirements.txt # Worker dependencies
│ ├── Dockerfile # Worker image (non‑root, Git, npm)
│ └── utils/
│ └── logger.py
├── docker-compose.yml # Service orchestration
├── .env.example # Example environment variables
├── .gitignore # Git ignored files
└── README.md # This file

text

---

## 🚀 How to Run

### Prerequisites

- **Docker** (version 20.10+)
- **Docker Compose** (version 2.0+)
- **Git** (optional, for cloning the repository)

### Step by Step

1. **Clone the repository:**
   ```bash
   git clone https://github.com/OtavioTavaresDev/devsecops-scanner.git
   cd devsecops-scanner
Configure environment variables (optional):

bash
cp .env.example .env
# Edit the .env file with your own keys if desired.
Start the containers:

bash
docker compose up --build -d
Access the interactive documentation (if ENABLE_DOCS=true):

text
http://localhost:8000/docs
Run an example scan (NodeGoat):

bash
curl -X POST http://localhost:8000/scan \
  -H "Content-Type: application/json" \
  -H "x-api-key: dev-secure-key-change-in-prod" \
  -d '{"repo_url": "https://github.com/OWASP/NodeGoat"}'
Check the result (replace 1 with the returned ID):

bash
curl -H "x-api-key: dev-secure-key-change-in-prod" \
  http://localhost:8000/scan/1 | jq .
Download reports in PDF/Excel:

PDF: http://localhost:8000/scan/1/export/pdf

Excel: http://localhost:8000/scan/1/export/xlsx

📊 Usage Examples
Request with Authentication (API Key)
bash
curl -X POST http://localhost:8000/scan \
  -H "Content-Type: application/json" \
  -H "x-api-key: dev-secure-key-change-in-prod" \
  -d '{"repo_url": "https://github.com/psf/requests"}'
Response (202 Accepted)
json
{
  "id": 1,
  "repo_url": "https://github.com/psf/requests",
  "status": "pending",
  "created_at": "2026-04-21T22:52:48.061157Z",
  "updated_at": null,
  "result": null,
  "error_message": null
}
Final Result (GET /scan/1)
json
{
  "id": 1,
  "status": "completed",
  "result": {
    "vulnerabilities": [
      {
        "id": "NPM-adm-zip",
        "package": "adm-zip",
        "severity": "medium",
        "description": "Arbitrary File Write in adm-zip",
        "fix_recommendation": "Upgrade selenium-webdriver to version 4.43.0 or later. Run `npm audit fix`."
      }
    ],
    "summary": {
      "critical": 11,
      "high": 80,
      "medium": 50,
      "low": 0
    }
  }
}
📄 Exportable Reports
The platform automatically generates three report formats:

Format	Content	Target Audience
PDF	Executive summary (plain language), vulnerability table, general recommendations.	Managers, business teams.
Excel	"Summary" and "Vulnerabilities" tabs with all technical details.	Developers, security analysts.
SQL	INSERT/UPDATE commands ready for database migration.	DBAs, data engineers.
How to access:
GET /scan/{id}/export/pdf

GET /scan/{id}/export/xlsx

GET /scan/{id}/export/sql

All export endpoints also require API Key authentication.

🧪 Tests Performed
Scenario	Expected Result	Status
Request without API Key	401 Unauthorized	✅
Request with invalid API Key	401 Unauthorized	✅
Request with valid API Key	202 Accepted, scan created	✅
Rate limiting (6 requests in 1 minute)	6th returns 429 Too Many Requests	✅
Scan of vulnerable Python repository	Vulnerabilities detected via safety	✅
Scan of OWASP NodeGoat	141 vulnerabilities detected with precise descriptions and recommendations	✅
PDF generation	Valid PDF file with professional layout	✅
Excel generation	Spreadsheet with multiple sheets and correct data	✅
Non‑root execution in containers	whoami returns appuser	✅
📈 Roadmap & Future Improvements
Scanners for Python (safety) and Node.js (npm audit)

Reports in PDF, Excel, and SQL

API Key authentication and Rate Limiting

Non‑root containers

SAST (Static Application Security Testing): Integration with Bandit (Python) and ESLint (JavaScript)

Secrets Detection: Integration with TruffleHog or Gitleaks

IaC Scanning: Verification of Terraform/CloudFormation files with Checkov

Web Interface: Dashboard for interactive scan visualization

Webhooks: Notifications for Slack, Discord, or Microsoft Teams

Native integration with GitHub Actions / GitLab CI

📝 License
This project is licensed under the MIT License – see the LICENSE file for details.

🤝 Contact
Developed by Otávio Augusto De Souza Tavares
📧 Email: otaviotavaresdev@gmail.com
🔗 LinkedIn: linkedin.com/in/otavioaugustodesouzatavares
🐙 GitHub: github.com/OtavioTavaresDev

Contributions, suggestions, and feedback are always welcome! Feel free to open an issue or submit a pull request.

⭐ If this project was helpful to you, consider giving it a star on GitHub! ⭐
