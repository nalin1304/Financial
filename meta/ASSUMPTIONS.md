# Assumptions & Constraints for GramAdvisor Pilot

**Version**: 0.1.0
**Last Updated**: 2025-11-02
**Pilot Duration**: 8-12 weeks
**Target Districts**: Jaunpur (UP), Sitamarhi (Bihar), Khandwa (MP)

---

## Geographic & Demographic Assumptions

### Pilot Districts
1. **Jaunpur, Uttar Pradesh**
   - Population: ~4.5M (75% rural)
   - Primary languages: Hindi (90%), Bhojpuri (40%)
   - Average household income: ₹8-12k/month
   - Smartphone penetration: 35%
   - 2G/3G coverage: 85%, 4G: 60%
   - Active SHGs: ~250 groups, 3000+ members

2. **Sitamarhi, Bihar**
   - Population: ~3.8M (88% rural)
   - Primary languages: Hindi (85%), Maithili (60%)
   - Average household income: ₹6-10k/month
   - Smartphone penetration: 28%
   - 2G/3G coverage: 80%, 4G: 45%
   - Active SHGs: ~180 groups, 2200+ members

3. **Khandwa, Madhya Pradesh**
   - Population: ~1.3M (65% rural)
   - Primary languages: Hindi (95%), Marathi (15%)
   - Average household income: ₹10-15k/month
   - Smartphone penetration: 40%
   - 2G/3G coverage: 90%, 4G: 70%
   - Active SHGs: ~120 groups, 1800+ members

### User Personas (Primary)
- **Small farmers** (40%): 25-50 years, seasonal income (₹80-150k/year), low digital literacy
- **Agricultural laborers** (25%): 20-55 years, daily/weekly income (₹200-400/day), very low digital literacy
- **SHG members** (20%): 25-45 years, mostly women, monthly income (₹5-12k), medium digital literacy
- **Rural entrepreneurs** (10%): 25-40 years, monthly income (₹15-30k), medium-high digital literacy
- **Others** (5%): Teachers, shopkeepers, artisans

---

## Technical Assumptions

### Connectivity
- **Mobile network**: 2G minimum for USSD/SMS, 3G+ for app
- **Internet penetration**: 45% overall (20% in remote villages)
- **Peak usage hours**: 7-9 PM (post-work)
- **Avg session duration**: USSD 2-4 min, App 8-12 min
- **Offline-first**: App must work 80%+ of time without internet

### Device Landscape
- **Feature phones**: 40% (USSD/SMS only)
- **Budget Android** (<₹8k): 45% (Android 9-11, 2GB RAM, 16-32GB storage)
- **Mid-range Android** (₹8-15k): 12% (Android 11-13, 4GB RAM, 64GB+)
- **Higher-end**: 3% (not primary target)
- **Avg storage available**: 3-5GB free for app + data

### Telco Partnerships
- **Primary**: Jio, Airtel (95% combined coverage)
- **USSD code**: `*123*01#` (pending approval)
- **SMS gateway**: Via Twilio/MSG91 (backup to native USSD)
- **IVR provider**: Exotel/Knowlarity (₹0.30-0.50/min)
- **Toll-free number**: 1800-XXX-XXXX (applied)

---

## Financial Products Assumptions

### Partner Institutions (Pilot)
1. **Grameena Bank** - RDs, FDs (₹100 min), microcredit
2. **India Post Payments Bank** - Savings accounts, Suraksha insurance
3. **Bajaj Finserv** - Fixed deposits (₹1000 min)
4. **Local SHG networks** - Rotating savings, small loans (₹500-5000)
5. **PMJDY accounts** - Zero-balance savings (govt scheme)

### Product Catalog Size
- **Launch**: 25-30 products (5 banks, 2 insurers, 1 govt scheme)
- **6 months**: 100+ products (expand to microinsurance, pensions)

### Commission/Revenue
- **Affiliate commissions**: 0.5-2% on deposits, 5-10% on insurance
- **Pilot phase**: Commission-free (focus on adoption)
- **Scale phase**: Freemium model (basic free, premium ₹99/year for advanced calculators)

---

## Machine Learning Assumptions

### Training Data
- **Synthetic data**: 100k users, 1M+ events (personas + seasonality modeling)
- **Real pilot data**: Expected 10k users × 30 events/month = 300k events in 8 weeks
- **Cold-start strategy**: Rule-based for first 4 weeks, then ML hybrid
- **Data collection consent**: Opt-in during onboarding (expected 70% consent rate)

### Model Performance Targets
- **Baseline (rule-based)**: 60% acceptance rate, no personalization
- **LightGBM ranker**: 75%+ acceptance, NDCG@10 > 0.75
- **Neural re-ranker**: 80%+ acceptance, NDCG@5 > 0.80
- **Calibration**: Predicted probability within ±5% of observed

### Training Cadence
- **First 4 weeks**: Weekly retraining (bootstrap from synthetic)
- **Weeks 5-12**: Daily retraining (nightly batch)
- **Post-pilot**: Real-time updates with batch re-training every 6 hours

### Compute Resources (Pilot)
- **Training**: 1x A100 GPU (AWS/GCP), 6 hours/day = ~$10-15/day
- **Inference**: 1x T4 GPU (for neural re-ranker), rest on CPU
- **Feature store**: Redis + Parquet files in S3/MinIO

---

## Localization & Content

### Languages (Priority Order)
1. **Wave 1** (Weeks 1-4): Hindi, Bhojpuri, Maithili, Marathi, English (5 langs)
2. **Wave 2** (Weeks 5-8): Bengali, Telugu, Tamil, Gujarati (9 total)
3. **Wave 3** (Weeks 9-12): Kannada, Malayalam, Odia, Punjabi, Assamese, Urdu (15 total)

### Translation Strategy
- **Machine translation**: Google Translate API (initial draft)
- **Human review**: Native speakers (₹2-3/word) for financial terms
- **Community validation**: SHG leaders review for colloquial accuracy
- **Audio recording**: Professional voice-over (₹1000-2000/hour per language)

### Content Volume
- **UI strings**: 1000+ keys per language
- **Learning modules**: 50 modules × 3 min avg (video + text)
- **IVR audio**: 200+ pre-recorded messages × 15 languages = 3000 audio files

---

## Security & Compliance

### KYC Requirements
- **Tier 1** (₹0-10k savings): Phone OTP only
- **Tier 2** (₹10k-50k): Phone + Aadhaar eKYC
- **Tier 3** (₹50k+): Phone + Aadhaar + PAN + video KYC

### Data Retention
- **User profiles**: Indefinite (until deletion request)
- **Transaction logs**: 7 years (RBI compliance)
- **ML training data**: 3 years (pseudonymized)
- **Audit logs**: 10 years (compliance + research)
- **Session data**: 90 days (Redis, then purged)

### Privacy
- **PII encryption**: AES-256 (at rest), TLS 1.3 (in transit)
- **Data minimization**: Collect only essential fields
- **User consent**: Explicit opt-in for ML training data
- **Anonymization**: SHA-256(phone + salt) for analytics
- **Right to deletion**: ≤30 days for GDPR-style requests

---

## Operational Assumptions

### Agent Network
- **Pilot agents**: 50 agents (20 Jaunpur, 15 Sitamarhi, 15 Khandwa)
- **Agent profile**: SHG leaders, bank mitras, local teachers
- **Training**: 2-day workshop + 1 week shadowing
- **Compensation**: ₹50-100 per successful onboarding + ₹20/transaction
- **Equipment**: 7" tablet (₹8-10k), portable printer (optional)

### Support & Helpdesk
- **IVR helpline**: 1800 number, 9 AM - 7 PM
- **WhatsApp support**: Text + voice notes (Hindi/local lang)
- **Agent escalation**: Complex queries routed to regional coordinators
- **Response time SLA**: <24 hours for non-urgent, <2 hours for payment issues

### Pilot Success Criteria
- **Adoption**: 10k registered users in 8 weeks
- **Engagement**: 40% MAU, 3+ sessions/week avg
- **Trust**: NPS > 50, 70%+ recommendation acceptance
- **Impact**: 15%+ increase in savings rate (self-reported)
- **Technical**: 99.5% API uptime, <2s p99 latency

---

## Risks & Mitigation

### High-Risk Assumptions
1. **USSD approval delays** → Mitigation: Fallback to SMS + IVR
2. **Low smartphone penetration** → Mitigation: Prioritize USSD/IVR, agent kiosks
3. **Trust deficit** → Mitigation: Partner with established SHGs, local influencers
4. **Connectivity issues** → Mitigation: Offline-first app, data compression
5. **Mis-selling concerns** → Mitigation: Strict disclaimers, explainable recs, audit trails

### Medium-Risk Assumptions
- **Translation quality**: Spot-check with native speakers monthly
- **Agent attrition**: Maintain 20% buffer, continuous recruitment
- **Model bias**: Monthly fairness audits (gender, district, age)
- **Payment failures**: Integrate 3+ payment gateways (redundancy)

---

## Out of Scope (Pilot Phase)

- **Direct payment execution**: Only recommendations, no in-app purchases (Phase 2)
- **Credit scoring**: No lending, only savings/investment products
- **Stock market advice**: Too risky for pilot; FDs, RDs, insurance only
- **Multi-user accounts**: One phone = one user (family sharing in Phase 2)
- **Advanced ML**: No federated learning, GANs, or LLMs in pilot (future exploration)

---

## Infrastructure Assumptions

### Cloud Provider
- **Primary**: AWS (ap-south-1 Mumbai region for latency)
- **Backup**: GCP/Azure for disaster recovery
- **Cost ceiling**: $2k/month pilot, $10k/month scale

### Service Architecture
- **API**: ECS Fargate (2 replicas, auto-scale to 10)
- **Database**: RDS PostgreSQL (Multi-AZ, 100GB)
- **Cache**: ElastiCache Redis (2GB)
- **Storage**: S3 (500GB models + datasets)
- **ML serving**: SageMaker or custom EC2 (g4dn.xlarge)

### CI/CD
- **Repository**: GitHub (private)
- **CI**: GitHub Actions (test + build on PR)
- **CD**: ArgoCD for k8s, AWS CodeDeploy for ECS
- **Environments**: dev, staging, prod (isolated)

---

## Review & Update Cadence

- **Weekly**: Pilot KPIs, user feedback, technical issues
- **Bi-weekly**: ML model performance, cost burn rate
- **Monthly**: Strategic assumptions (add/remove districts, pivot channels)
- **End-of-pilot**: Comprehensive retrospective, document learnings

---

**Document Owner**: Product + Ops Team
**Approvals Required**: Engineering Lead, ML Lead, Compliance Officer
**Next Review**: Week 4 of pilot (2025-12-01)
