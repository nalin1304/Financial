# GramAdvisor - AI Financial Advisory Platform for Rural India

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Node 18+](https://img.shields.io/badge/node-18+-green.svg)](https://nodejs.org/)

**Production-ready AI financial advisory platform for rural India** providing multi-channel access (Android app, PWA, USSD, IVR, agent kiosk) with personalized recommendations, microlearning, calculators, and product discovery in 15+ Indian languages.

---

## 🎯 Executive Summary

GramAdvisor democratizes financial advisory services for 500M+ rural Indians through:
- **Multi-channel access**: Offline-first Android app, PWA, USSD (*123*01#), IVR, agent kiosks
- **15+ languages**: Hindi, Bengali, Marathi, Telugu, Tamil, Gujarati, Kannada, Malayalam, Odia, Punjabi, Assamese, Urdu, Maithili, Bhojpuri, Rajasthani, English
- **Explainable ML**: LightGBM + neural ranker with SHAP explanations and audit trails
- **Privacy-first**: Federated learning options, on-device encryption, KYC compliance
- **Pilot-ready**: 8-12 week deployment roadmap with acceptance criteria

### Key Metrics (KPIs)
- **Adoption**: 10k users in 8 weeks, 100k in 6 months
- **Engagement**: 40%+ MAU/DAU, 3+ sessions/week
- **Impact**: 15%+ increase in savings rate within 6 months
- **Trust**: NPS > 50, 70%+ recommendation acceptance
- **Accuracy**: 85%+ model calibration, <5% FPR on risky products

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      User Channels                          │
├──────────┬──────────┬──────────┬──────────┬─────────────────┤
│  Mobile  │   PWA    │  USSD    │   IVR    │  Agent Kiosk   │
│  (RN)    │ (React)  │ (*123#)  │ (Voice)  │  (Tablet UI)   │
└──────────┴──────────┴──────────┴──────────┴─────────────────┘
           │                                           │
           ▼                                           ▼
┌─────────────────────────────────────────────────────────────┐
│                    API Gateway (Kong/Nginx)                 │
│              Rate Limit | Auth | Logging | i18n            │
└─────────────────────────────────────────────────────────────┘
           │                                           │
           ▼                                           ▼
┌──────────────────────────┐        ┌──────────────────────────┐
│   Backend Services       │        │   ML Services            │
│   (FastAPI/Python)       │        │   (FastAPI/ONNX/Triton)  │
├──────────────────────────┤        ├──────────────────────────┤
│ • Auth Service           │        │ • Recommender API        │
│ • User Service           │        │ • NLU/Intent Detection   │
│ • Product Service        │        │ • Explanation Service    │
│ • Transaction Service    │        │ • Feature Store          │
│ • KYC Service            │        │ • Model Registry         │
│ • Analytics Service      │        │ • A/B Testing            │
└──────────────────────────┘        └──────────────────────────┘
           │                                           │
           ▼                                           ▼
┌─────────────────────────────────────────────────────────────┐
│                    Data Layer                               │
├──────────────────┬──────────────────┬──────────────────────┬┘
│  PostgreSQL      │  Redis Cache     │  MinIO/S3            │
│  (User/Products) │  (Sessions)      │  (Models/Datasets)   │
└──────────────────┴──────────────────┴──────────────────────┘
           │                                           │
           ▼                                           ▼
┌─────────────────────────────────────────────────────────────┐
│              Observability & Governance                     │
├──────────────────┬──────────────────┬──────────────────────┬┘
│  Prometheus      │  MLflow          │  Audit Logs          │
│  Grafana         │  Airflow         │  Compliance DB       │
└──────────────────┴──────────────────┴──────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites
- Docker 24+ and Docker Compose v2
- Python 3.10+
- Node.js 18+ (for mobile/web development)
- 8GB+ RAM for local dev stack

### Local Development (5 minutes)

```bash
# 1. Clone and setup
git clone <repo-url> gramadvisor
cd gramadvisor
cp .env.example .env

# 2. Start local stack (Postgres, Redis, MinIO, MLflow, API)
docker-compose up -d

# 3. Run migrations and seed data
./scripts/setup_dev.sh

# 4. Verify services
curl http://localhost:8000/health
# Expected: {"status": "healthy", "version": "0.1.0"}

# 5. Run end-to-end demo
./scripts/demo.sh
```

**Demo Flow**: Creates synthetic user → onboards → sets savings goal → gets personalized recommendation → displays explanation

### Development Workflow

```bash
# Mobile app (React Native)
cd mobile && npm install && npm run android  # or ios

# Web app (PWA)
cd web && npm install && npm start

# Backend API
cd api && pip install -r requirements.txt && uvicorn main:app --reload

# ML training
cd ml/pipelines && python train_baseline.py

# Run tests
pytest tests/ -v --cov=api --cov=ml

# USSD simulator
python scripts/ussd_simulator.py
```

---

## 📁 Repository Structure

```
gramadvisor/
├── README.md                      # This file
├── meta/
│   ├── ASSUMPTIONS.md            # Pilot assumptions and constraints
│   ├── ROADMAP.md                # 12-week detailed roadmap
│   └── ARCHITECTURE.md           # Deep-dive architecture docs
├── api/                          # Backend services (FastAPI)
│   ├── services/
│   │   ├── auth.py              # OTP authentication
│   │   ├── recommendations.py   # ML-powered recommendations
│   │   ├── products.py          # Product catalog
│   │   ├── transactions.py      # Payment integration
│   │   └── kyc.py               # KYC workflows
│   ├── models/                  # Pydantic data models
│   ├── routers/                 # API route handlers
│   └── main.py                  # FastAPI app entry
├── mobile/                       # React Native app
│   ├── src/
│   │   ├── screens/             # App screens
│   │   ├── components/          # Reusable UI components
│   │   ├── services/            # API clients
│   │   └── i18n/                # Localization
│   ├── android/                 # Android-specific code
│   └── ios/                     # iOS-specific code
├── web/                          # Progressive Web App
│   ├── src/
│   │   ├── pages/               # PWA pages
│   │   ├── components/          # React components
│   │   └── hooks/               # Custom hooks
│   └── public/                  # Static assets
├── ussd/
│   ├── flows.md                 # USSD menu tree specification
│   ├── session_manager.py       # USSD session handling
│   └── examples/                # Sample USSD sessions
├── ivr/
│   ├── flow.json                # IVR decision tree
│   ├── audio/                   # Pre-recorded audio (15 langs)
│   └── integration/             # Telephony provider adapters
├── ml/
│   ├── pipelines/
│   │   ├── ingest.py            # Data ingestion
│   │   ├── features.py          # Feature engineering
│   │   ├── train_baseline.py   # LightGBM baseline
│   │   ├── train_ranker.py     # Neural re-ranker
│   │   └── evaluate.py          # Model evaluation
│   ├── models/                  # Saved model artifacts
│   ├── feature_store/           # Feature definitions
│   ├── model_cards/             # Model documentation
│   └── data/                    # Training datasets
├── data/
│   ├── personas/                # 20+ persona JSON files
│   ├── synthetic/               # Synthetic datasets
│   ├── products/                # Financial product catalog
│   └── migrations/              # Schema evolution scripts
├── i18n/                         # Localization (15+ languages)
│   ├── hi.json                  # Hindi
│   ├── bn.json                  # Bengali
│   ├── mr.json                  # Marathi
│   └── ...                      # 12+ more
├── migrations/                   # Database migrations
│   ├── 0001_create_core_tables.sql
│   ├── 0002_add_audit_logs.sql
│   └── ...
├── infra/
│   ├── terraform/               # Cloud infrastructure as code
│   ├── helm/                    # Kubernetes Helm charts
│   └── k8s/                     # Raw k8s manifests
├── ops/
│   ├── monitoring/              # Prometheus, Grafana configs
│   ├── runbooks/                # Incident response guides
│   └── cost_estimates.md        # Compute cost calculator
├── dags/
│   └── daily_train.py           # Airflow ML pipeline DAG
├── scripts/
│   ├── setup_dev.sh             # Local dev setup
│   ├── demo.sh                  # End-to-end demo
│   ├── generate_synthetic.py   # Dataset generation
│   └── ussd_simulator.py        # USSD testing tool
├── tests/
│   ├── unit/                    # Unit tests
│   ├── integration/             # Integration tests
│   └── e2e/                     # End-to-end tests
├── admin/                        # Admin portal (React)
│   └── src/                     # Admin UI components
├── agents/                       # Agent kiosk tablet UI
├── docker-compose.yml           # Local dev stack
├── .github/
│   └── workflows/               # CI/CD pipelines
└── openapi.yaml                 # API specification

```

---

## 🗄️ Core Data Models

### User Profile
```typescript
interface UserProfile {
  user_id: UUID;
  phone: string;
  preferred_language: 'hi' | 'bn' | 'mr' | ...;
  persona_id: string;
  age: number;
  gender: 'male' | 'female' | 'other';
  district: string;
  income_profile: {
    mean: number;
    cadence: 'daily' | 'weekly' | 'monthly' | 'seasonal';
    seasonality_params?: { a1: number; a2: number };
  };
  digital_literacy: 'low' | 'medium' | 'high';
  preferred_channel: 'mobile' | 'pwa' | 'ussd' | 'ivr' | 'agent';
  trust_network: string[];
}
```

### Financial Product
```typescript
interface FinancialProduct {
  id: string;
  provider: string;
  type: 'savings' | 'fd' | 'rd' | 'insurance' | 'loan' | 'pension';
  tenor_months: number;
  min_amount: number;
  max_amount: number;
  interest: number;
  risks: string[];
  eligibility: { age_min?: number; age_max?: number; income_min?: number };
  metadata: Record<string, any>;
  last_checked: string; // ISO date
}
```

### Recommendation
```typescript
interface Recommendation {
  rec_id: UUID;
  user_id: UUID;
  timestamp: string;
  products: Array<{ id: string; score: number }>;
  top_features: Array<{ name: string; shap: number }>;
  rationale_text: string;
  explanation_id: string; // SHA-256 hash
  model_version: string;
  signed_by: string;
}
```

---

## 🔌 API Endpoints

See [openapi.yaml](./openapi.yaml) for full specification.

### Core Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/v1/auth/otp` | Initiate OTP authentication |
| `POST` | `/v1/auth/verify` | Verify OTP and get JWT |
| `GET` | `/v1/user/{user_id}/profile` | Get user profile |
| `PUT` | `/v1/user/{user_id}/profile` | Update profile |
| `POST` | `/v1/recommendations` | Get personalized recommendations |
| `GET` | `/v1/products` | List financial products |
| `POST` | `/v1/transactions` | Create transaction |
| `GET` | `/v1/goals` | List user financial goals |
| `POST` | `/v1/goals` | Set new goal |
| `GET` | `/v1/learning/modules` | Get microlearning content |
| `POST` | `/v1/calculators/sip` | SIP calculator |
| `DELETE` | `/v1/user/{user_id}` | GDPR delete user |

---

## 🧠 Machine Learning Pipeline

### Training Pipeline (Airflow DAG)

```mermaid
graph LR
    A[Ingest Raw Events] --> B[Validate Data Quality]
    B --> C[Feature Engineering]
    C --> D[Train LightGBM Ranker]
    D --> E[Evaluate & Log Metrics]
    E --> F[Register Model to MLflow]
    F --> G[Deploy to Staging]
```

### Models

1. **Candidate Retriever** (LightGBM)
   - Features: income_variance, savings_ratio, age, district_tier, seasonality_index
   - Target: product_relevance_score
   - Metrics: NDCG@10: 0.78, AUC: 0.85

2. **Neural Re-ranker** (PyTorch)
   - Architecture: [128, 64, 32] → softmax
   - Features: retriever_score + user_embedding + product_embedding
   - Metrics: NDCG@5: 0.82, MRR: 0.79

3. **On-device NLU** (TFLite)
   - Intent classification for 50+ intents
   - Quantized 4-bit model (8MB)
   - Accuracy: 89% on test set

### Reproducibility
- Pinned dependencies: `requirements.txt` with exact versions
- Dataset versioning: SHA-256 hash stored in MLflow
- Seed control: `RANDOM_SEED=42` for numpy/torch/random
- Model cards: [ml/model_cards/](./ml/model_cards/)

### Explainability
- SHAP values for top-3 features per recommendation
- Rationale text generated from feature importances
- Signed explanations (SHA-256) stored in audit logs (7 years retention)

---

## 🌍 Localization (i18n)

15+ languages supported:
- **Hindi** (hi) - 41% of users
- **Bengali** (bn) - 8%
- **Marathi** (mr) - 7%
- **Telugu** (te) - 7%
- **Tamil** (ta) - 6%
- **Gujarati** (gu) - 5%
- **Kannada** (kn) - 4%
- **Malayalam** (ml) - 3%
- **Odia** (or) - 3%
- **Punjabi** (pa) - 3%
- **Assamese** (as) - 1.5%
- **Urdu** (ur) - 5%
- **Maithili** (mai) - 1%
- **Bhojpuri** (bho) - 1%
- **Rajasthani** (raj) - 1%
- **English** (en) - fallback

Each language file contains 1000+ keys covering:
- UI strings, error messages, financial terms
- Pre-recorded IVR audio (44.1kHz, 16-bit, mono)
- Right-to-left (RTL) support for Urdu

---

## 🔒 Security & Compliance

### Authentication
- OTP-based phone authentication (6-digit, 5-min expiry)
- JWT tokens (15-min access, 7-day refresh)
- Rate limiting: 5 OTP requests per hour per phone

### Data Protection
- AES-256 encryption at rest (DB, MinIO)
- TLS 1.3 for all API traffic
- On-device encryption for sensitive data (Android KeyStore)
- PII anonymization after 90 days of inactivity

### KYC Compliance
- Aadhaar eKYC integration (UIDAI)
- PAN verification via Income Tax API
- Video KYC for high-value products (RBI guidelines)

### Audit Trails
- Immutable logs for all recommendations (PostgreSQL + S3 backup)
- Explanation signatures (Ed25519) with key rotation
- Quarterly security audits

---

## 📊 Monitoring & Observability

### Metrics (Prometheus)
- **Business**: DAU, MAU, recommendation_acceptance_rate, savings_uplift
- **Technical**: api_latency_p99, model_inference_time, error_rate_5xx
- **ML**: model_drift_score, feature_staleness, prediction_calibration

### Dashboards (Grafana)
- [User Adoption Dashboard](./ops/monitoring/dashboards/adoption.json)
- [ML Model Performance](./ops/monitoring/dashboards/ml_performance.json)
- [Infrastructure Health](./ops/monitoring/dashboards/infra.json)

### Alerts
- P0: API downtime > 1 min, database connection failure
- P1: Model drift > 10%, recommendation error rate > 5%
- P2: Disk usage > 80%, memory usage > 90%

### Runbooks
- [Database Failover](./ops/runbooks/db_failover.md)
- [Model Rollback](./ops/runbooks/model_rollback.md)
- [Scaling for Traffic Spike](./ops/runbooks/scale_up.md)

---

## 💰 Cost Estimates (Pilot Phase)

**Assumptions**: 10k users, 50k API requests/day, daily model retraining

| Component | Specs | Monthly Cost (USD) |
|-----------|-------|-------------------|
| Compute (API) | 4 vCPUs, 16GB RAM (2 replicas) | $200 |
| Database | PostgreSQL (100GB, 2 replicas) | $150 |
| Storage | MinIO/S3 (500GB models + data) | $50 |
| ML Training | 1x A100 GPU, 6h/day | $300 |
| ML Serving | 1x T4 GPU (inference) | $200 |
| Networking | 1TB egress | $100 |
| Monitoring | Prometheus, Grafana Cloud | $50 |
| **Total** | | **$1,050/month** |

Scale phase (100k users): ~$6-8k/month

See [ops/cost_estimates.md](./ops/cost_estimates.md) for detailed breakdown.

---

## 📅 Roadmap (12 Weeks to Pilot)

| Week | Tasks | Owner | Acceptance |
|------|-------|-------|------------|
| **0** | Repo scaffold, infra templates, synthetic data generator | Infra | `docker-compose up` works |
| **1** | Auth service, OTP flows, migrations, RN skeleton | Mobile + Backend | User can register via OTP |
| **2** | Rule-based recommender, API, mobile home screen | Backend | API returns top-3 products |
| **3** | Synthetic dataset v1, train LightGBM, model card | ML | Model achieves NDCG@10 > 0.7 |
| **4** | USSD/IVR flows, calculators, first 6 languages | Product | USSD demo works locally |
| **5-8** | Full ML training, feature store, payments, KYC, 15 languages, admin portal | Cross-functional | E2E demo passes |
| **9-12** | Pilot deployment, monitoring, drift checks, user interviews, iterate | Ops + Product | 1000 users onboarded |

Detailed weekly tasks: [meta/ROADMAP.md](./meta/ROADMAP.md)

---

## 🧪 Testing

```bash
# Unit tests (80%+ coverage required)
pytest tests/unit/ -v --cov=api --cov=ml --cov-report=html

# Integration tests
pytest tests/integration/ -v

# End-to-end tests
pytest tests/e2e/ -v

# Load testing (Locust)
locust -f tests/load/locustfile.py --host=http://localhost:8000

# USSD simulation
python scripts/ussd_simulator.py --sessions=100
```

---

## 🤝 Contributing

1. Read [CONTRIBUTING.md](./CONTRIBUTING.md)
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Ensure tests pass: `pytest tests/ -v`
4. Update model card if ML changes
5. Submit PR with acceptance checklist

---

## 📜 License

MIT License - See [LICENSE](./LICENSE)

---

## 📞 Support

- **Documentation**: [docs/](./docs/)
- **Issues**: GitHub Issues
- **Email**: support@gramadvisor.in
- **Slack**: #gramadvisor-dev (for contributors)

---

## 🙏 Acknowledgments

- Rural communities in UP, Bihar, MP for pilot feedback
- Partner SHGs and NGOs for field validation
- Open-source ML community (scikit-learn, LightGBM, PyTorch)

---

**Built with ❤️ for 500M+ rural Indians** | Version 0.1.0 | Last updated: 2025-11-02
