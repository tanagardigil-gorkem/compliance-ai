# Compliance Automation MVP

A SOC 2 compliance automation SaaS for continuous evidence collection and monitoring.

## 🎯 Objective
Help mid-sized B2B SaaS companies automatically monitor compliance with frameworks like SOC 2 by integrating with development and cloud infrastructure tools.

## 🏗️ Architecture
- **Frontend**: Next.js + React + Tailwind CSS
- **Backend**: FastAPI (Python) + PostgreSQL
- **Authentication**: Clerk
- **Infrastructure**: Vercel (frontend) + Render (backend)
- **Storage**: AWS S3 for evidence blobs

## 🚀 Quick Start

### Prerequisites
- Node.js 18+
- Python 3.9+
- PostgreSQL
- Docker (optional)

### Installation

1. Clone the repository
2. Install backend dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```
3. Install frontend dependencies:
   ```bash
   cd frontend
   npm install
   ```
4. Set up environment variables (see `.env.example`)
5. Run database migrations:
   ```bash
   cd backend
   alembic upgrade head
   ```

### Development

1. Start backend server:
   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```

2. Start frontend development server:
   ```bash
   cd frontend
   npm run dev
   ```

## 📋 Features

### Core MVP Features
- **Dashboard**: Compliance score overview per control domain
- **Integrations**: GitHub, Google Workspace, AWS, Snyk/Trivy
- **Evidence Collection**: Automated API queries and structured storage
- **Audit Export**: JSON evidence + PDF reports

### Supported SOC 2 Controls
- Access Control (MFA enforcement)
- Change Management (GitHub PR protection)
- Vulnerability Management (CI/CD scans)
- Infrastructure Security (S3 bucket config)

## 🔧 Integrations

### GitHub (Read-only)
- Organization configuration
- Branch protection status
- Repository security settings

### Google Workspace (Read-only)
- User directory
- 2FA/MFA enforcement status

### AWS (Read-only)
- IAM roles and policies
- S3 bucket configurations
- CloudTrail logs
- AWS Config rules

### Vulnerability Scanning
- Snyk API integration
- Trivy scan results
- CI/CD pipeline validation

## 📊 Compliance Scoring

Each control domain is scored based on:
- Control implementation status
- Evidence freshness
- Configuration completeness

## 🔐 Security

- OAuth2/PAT-based integrations
- Encrypted secrets (AES-256)
- Rate limiting and logging
- Immutable evidence storage
- 12+ month retention

## 📈 Pricing Model

### Free Tier
- 1 framework (SOC 2)
- 2 integrations (GitHub + GSuite)
- 30-day evidence retention

### Starter Tier ($99/mo)
- SOC 2 framework
- 5 integrations
- Audit exports

### Growth Tier ($249/mo)
- SOC 2 + ISO 27001
- 10 integrations
- Control mapping editor

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## 📝 License

MIT License - see LICENSE file for details.
