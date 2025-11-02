# GramAdvisor Quick Start Guide

**🚀 Get the platform running locally in 10 minutes**

---

## Prerequisites

- **Docker** 24+ and **Docker Compose** v2
- **Python** 3.10+ (for local ML development)
- **Node.js** 18+ (for mobile/web development)
- **8GB+ RAM** for running all services

---

## Quick Start (5 Commands)

```bash
# 1. Clone repository
git clone <repo-url> gramadvisor && cd gramadvisor

# 2. Copy environment config
cp .env.example .env

# 3. Start all services (Postgres, Redis, API, MLflow, etc.)
docker-compose up -d

# 4. Wait for services to be healthy (30-60 seconds)
docker-compose ps

# 5. Run end-to-end demo
./scripts/demo.sh
```

**That's it!** You now have:
- ✅ API running at `http://localhost:8000`
- ✅ Swagger docs at `http://localhost:8000/docs`
- ✅ MLflow at `http://localhost:5000`
- ✅ Airflow at `http://localhost:8080` (admin/admin)
- ✅ Grafana at `http://localhost:3001` (admin/admin)
- ✅ MinIO console at `http://localhost:9001` (minioadmin/minioadmin123)

---

## Verify Services

```bash
# Check all services
docker-compose ps

# API health check
curl http://localhost:8000/health

# View API logs
docker-compose logs -f api

# View database
docker-compose exec postgres psql -U gram_user -d gramadvisor
```

---

## Run Demo User Journey

The demo script simulates a complete user flow:

```bash
./scripts/demo.sh
```

**Demo flow:**
1. User onboards via OTP (phone: 9876543210)
2. Creates profile (Ramesh Kumar, 30, farmer, Jaunpur)
3. Sets financial goal (₹5L for child education in 10 years)
4. Gets 3 personalized recommendations from ML model
5. Accepts recommendation (Post Office RD at 6.5%)
6. Views explanation with SHAP values

**Output:** Complete dashboard with user ID, goal ID, recommendation ID

---

## Development Workflows

### Backend API Development

```bash
# Option 1: Inside Docker (recommended)
docker-compose exec api bash
cd api && python -m pytest tests/

# Option 2: Local development
cd api
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### ML Training

```bash
# Train baseline LightGBM model
cd ml/pipelines
python train_baseline.py --data ../../data/synthetic/100k_users.parquet

# View results in MLflow
open http://localhost:5000
```

### Mobile App (React Native)

```bash
cd mobile
npm install
npm run android  # or ios
```

### Web App (PWA)

```bash
cd web
npm install
npm start
# Open http://localhost:3000
```

---

## Key Files & Directories

```
gramadvisor/
├── README.md                      ← Start here (comprehensive docs)
├── QUICKSTART.md                  ← This file
├── docker-compose.yml             ← Local dev stack
├── openapi.yaml                   ← API specification
│
├── api/                           ← Backend services (FastAPI)
│   ├── main.py                   ← API entry point
│   ├── services/                 ← Business logic
│   └── routers/                  ← API routes
│
├── ml/
│   ├── pipelines/
│   │   └── train_baseline.py     ← LightGBM training script
│   └── model_cards/              ← Model documentation
│
├── migrations/
│   ├── 0001_create_core_tables.sql    ← User, products, goals
│   └── 0002_add_audit_and_analytics.sql ← ML registry, events
│
├── data/
│   ├── products/catalog_v1.json   ← 10 financial products
│   └── personas/farmer_r30_hi.json ← Sample persona
│
├── ussd/
│   └── flows.md                   ← USSD menu specification
│
├── scripts/
│   ├── demo.sh                    ← E2E demo (RUN THIS!)
│   └── setup_dev.sh              ← Dev environment setup
│
└── meta/
    ├── ASSUMPTIONS.md             ← Pilot assumptions
    └── ROADMAP.md                 ← 12-week plan
```

---

## Common Tasks

### 1. Add a New Financial Product

Edit `data/products/catalog_v1.json`:

```json
{
  "product_id": "prod-0011",
  "provider": "Your Bank",
  "product_type": "fd",
  "product_name": "My Fixed Deposit",
  "tenor_months": 12,
  "min_amount": 1000,
  "max_amount": 100000,
  "interest_rate": 0.07,
  ...
}
```

Then seed to database:
```bash
docker-compose exec api python scripts/seed_products.py
```

### 2. Test USSD Flow

```bash
# Start USSD simulator
python scripts/ussd_simulator.py

# Follow prompts to test menu navigation
```

### 3. Train ML Model

```bash
# Generate synthetic training data
python ml/data/generate_synthetic.py --users 100000 --output data/synthetic/

# Train model
python ml/pipelines/train_baseline.py

# Check MLflow for metrics
open http://localhost:5000
```

### 4. Run Tests

```bash
# All tests
pytest tests/ -v

# Unit tests only
pytest tests/unit/ -v

# With coverage
pytest tests/ --cov=api --cov=ml --cov-report=html
```

### 5. Database Migrations

```bash
# Apply new migration
docker-compose exec postgres psql -U gram_user -d gramadvisor -f /migrations/0003_new_feature.sql

# Rollback (manual - write reverse SQL)
docker-compose exec postgres psql -U gram_user -d gramadvisor -c "DROP TABLE IF EXISTS new_table;"
```

---

## Environment Variables

Create `.env` file:

```bash
# Database
DATABASE_URL=postgresql://gram_user:gram_pass_dev_only@localhost:5432/gramadvisor

# Redis
REDIS_URL=redis://:redis_pass_dev_only@localhost:6379/0

# MinIO (S3-compatible)
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin123

# MLflow
MLFLOW_TRACKING_URI=http://localhost:5000

# Kafka
KAFKA_BOOTSTRAP_SERVERS=localhost:9092

# JWT Auth
JWT_SECRET_KEY=dev_secret_key_change_in_production
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=15

# OTP (for testing)
OTP_BYPASS_CODE=123456

# Environment
ENVIRONMENT=development
LOG_LEVEL=DEBUG
```

---

## Troubleshooting

### Services not starting?

```bash
# Check logs
docker-compose logs

# Restart specific service
docker-compose restart api

# Reset everything (DANGER: deletes data)
docker-compose down -v
docker-compose up -d
```

### Database connection errors?

```bash
# Check Postgres is healthy
docker-compose ps postgres

# Connect manually
docker-compose exec postgres psql -U gram_user -d gramadvisor

# Check tables exist
\dt
```

### API returns 500 errors?

```bash
# Check API logs
docker-compose logs -f api

# Restart API
docker-compose restart api

# Check database migrations
docker-compose exec postgres psql -U gram_user -d gramadvisor -c "\dt"
```

### MLflow not tracking experiments?

```bash
# Check MLflow is running
curl http://localhost:5000/health

# Check S3 connection
docker-compose exec api python -c "import boto3; print('OK')"

# View MLflow logs
docker-compose logs -f mlflow
```

---

## Next Steps

After running the quick start:

1. **Read full documentation**: [README.md](./README.md)
2. **Explore API**: http://localhost:8000/docs (Swagger UI)
3. **Review assumptions**: [meta/ASSUMPTIONS.md](./meta/ASSUMPTIONS.md)
4. **Check roadmap**: [meta/ROADMAP.md](./meta/ROADMAP.md)
5. **Study ML pipeline**: [ml/pipelines/train_baseline.py](./ml/pipelines/train_baseline.py)
6. **Test USSD flows**: [ussd/flows.md](./ussd/flows.md)
7. **Customize products**: [data/products/catalog_v1.json](./data/products/catalog_v1.json)

---

## Production Deployment

**NOT READY FOR PRODUCTION YET** - This is a pilot scaffold.

Before production:
- [ ] Replace all `dev_only` passwords
- [ ] Set up proper secrets management (AWS Secrets Manager, Vault)
- [ ] Configure TLS/SSL certificates
- [ ] Set up monitoring alerts (PagerDuty, Opsgenie)
- [ ] Enable database backups and replication
- [ ] Configure auto-scaling policies
- [ ] Set up WAF and DDoS protection
- [ ] Complete security audit
- [ ] Load test with 10x expected traffic
- [ ] Set up disaster recovery plan
- [ ] Review compliance (PCI-DSS, RBI guidelines)

See [infra/terraform/](./infra/terraform/) for infrastructure as code.

---

## Getting Help

- **Documentation**: [docs/](./docs/)
- **API Reference**: http://localhost:8000/docs
- **GitHub Issues**: <repo-url>/issues
- **Email**: support@gramadvisor.in

---

## Contributing

1. Read [CONTRIBUTING.md](./CONTRIBUTING.md)
2. Fork repository
3. Create feature branch: `git checkout -b feature/amazing-feature`
4. Run tests: `pytest tests/ -v`
5. Submit PR with description

---

**Built for 500M+ rural Indians** 🇮🇳 | MIT License | Version 0.1.0
