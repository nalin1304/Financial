-- Migration 0001: Create core tables for GramAdvisor
-- Created: 2025-11-02
-- Description: Users, profiles, products, transactions, goals

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ============================================================================
-- USERS TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS users (
    user_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    phone VARCHAR(15) UNIQUE NOT NULL,
    phone_hash VARCHAR(64) NOT NULL, -- SHA-256 for analytics
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    last_activity TIMESTAMPTZ,
    preferred_language VARCHAR(8) DEFAULT 'hi',
    preferred_channel VARCHAR(20) DEFAULT 'mobile',
    digital_literacy VARCHAR(10) DEFAULT 'low',
    status VARCHAR(20) DEFAULT 'active',
    kyc_tier INT DEFAULT 1 CHECK (kyc_tier IN (1, 2, 3)),
    consent_ml_training BOOLEAN DEFAULT FALSE,
    consent_marketing BOOLEAN DEFAULT FALSE,
    metadata JSONB DEFAULT '{}',

    -- Audit fields
    created_by VARCHAR(50),
    updated_at TIMESTAMPTZ DEFAULT now(),
    updated_by VARCHAR(50)
);

CREATE INDEX idx_users_phone ON users(phone);
CREATE INDEX idx_users_phone_hash ON users(phone_hash);
CREATE INDEX idx_users_status ON users(status);
CREATE INDEX idx_users_created_at ON users(created_at DESC);
CREATE INDEX idx_users_last_activity ON users(last_activity DESC);

COMMENT ON TABLE users IS 'Core user authentication and metadata';
COMMENT ON COLUMN users.phone_hash IS 'SHA-256(phone + salt) for privacy-safe analytics';
COMMENT ON COLUMN users.kyc_tier IS '1=phone only, 2=aadhaar, 3=pan+video';

-- ============================================================================
-- PROFILES TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS profiles (
    profile_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,

    -- Demographics
    name TEXT,
    age INT CHECK (age >= 18 AND age <= 100),
    gender VARCHAR(10) CHECK (gender IN ('male', 'female', 'other', 'prefer_not_to_say')),
    district TEXT,
    state TEXT,
    pincode VARCHAR(6),

    -- Financial profile
    occupation VARCHAR(50),
    income_mean NUMERIC(12, 2),
    income_cadence VARCHAR(20) CHECK (income_cadence IN ('daily', 'weekly', 'monthly', 'seasonal')),
    income_seasonality JSONB, -- {a1: 0.45, a2: 0.12, ...}
    household_size INT,
    dependents INT,

    -- Behavioral
    persona_id TEXT,
    trust_network JSONB, -- ["SHG", "local_agent", "bank_mitra"]
    risk_appetite VARCHAR(20) DEFAULT 'moderate' CHECK (risk_appetite IN ('low', 'moderate', 'high')),

    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT now() NOT NULL,

    CONSTRAINT unique_user_profile UNIQUE(user_id)
);

CREATE INDEX idx_profiles_user_id ON profiles(user_id);
CREATE INDEX idx_profiles_district ON profiles(district);
CREATE INDEX idx_profiles_persona_id ON profiles(persona_id);
CREATE INDEX idx_profiles_income_cadence ON profiles(income_cadence);

COMMENT ON TABLE profiles IS 'Extended user profiles for personalization';

-- ============================================================================
-- FINANCIAL PRODUCTS TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS products (
    product_id VARCHAR(50) PRIMARY KEY,
    provider VARCHAR(100) NOT NULL,
    product_type VARCHAR(50) NOT NULL,
    product_name TEXT NOT NULL,

    -- Product details
    tenor_months INT,
    min_amount NUMERIC(12, 2),
    max_amount NUMERIC(12, 2),
    interest_rate NUMERIC(5, 4), -- e.g., 0.0650 for 6.5%

    -- Risk and eligibility
    risks JSONB, -- ["inflation_risk", "liquidity_risk"]
    eligibility JSONB, -- {age_min: 18, age_max: 60, income_min: 5000}
    features JSONB, -- ["tax_benefit", "premature_withdrawal"]

    -- Metadata
    description TEXT,
    terms_url TEXT,
    metadata JSONB DEFAULT '{}',

    -- Status
    is_active BOOLEAN DEFAULT TRUE,
    priority INT DEFAULT 100, -- Lower = higher priority
    last_checked TIMESTAMPTZ,

    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT now() NOT NULL
);

CREATE INDEX idx_products_type ON products(product_type);
CREATE INDEX idx_products_provider ON products(provider);
CREATE INDEX idx_products_active ON products(is_active) WHERE is_active = TRUE;
CREATE INDEX idx_products_priority ON products(priority);
CREATE INDEX idx_products_interest_rate ON products(interest_rate DESC);

COMMENT ON TABLE products IS 'Financial product catalog';

-- ============================================================================
-- RECOMMENDATIONS TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS recommendations (
    rec_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,

    -- Recommendation details
    products JSONB NOT NULL, -- [{product_id: "prod-001", score: 0.87}]
    top_features JSONB, -- [{name: "income_variance", shap: 0.23}]
    rationale_text TEXT,

    -- Provenance
    model_version VARCHAR(50) NOT NULL,
    algorithm VARCHAR(50), -- "rule_based", "lightgbm", "neural_ranker"
    explanation_id VARCHAR(64) NOT NULL, -- SHA-256 hash
    signed_by VARCHAR(100), -- Service key ID

    -- Context
    channel VARCHAR(20), -- "mobile", "ussd", "ivr", "agent"
    session_id VARCHAR(100),

    -- User interaction
    status VARCHAR(20) DEFAULT 'shown',
    user_action VARCHAR(20), -- "accepted", "rejected", "ignored"
    action_timestamp TIMESTAMPTZ,

    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL,

    CONSTRAINT chk_rec_status CHECK (status IN ('shown', 'accepted', 'rejected', 'expired'))
);

CREATE INDEX idx_recommendations_user_id ON recommendations(user_id);
CREATE INDEX idx_recommendations_created_at ON recommendations(created_at DESC);
CREATE INDEX idx_recommendations_status ON recommendations(status);
CREATE INDEX idx_recommendations_model_version ON recommendations(model_version);
CREATE INDEX idx_recommendations_channel ON recommendations(channel);

COMMENT ON TABLE recommendations IS 'ML-generated recommendations with audit trail';
COMMENT ON COLUMN recommendations.explanation_id IS 'Signed SHA-256 for immutability';

-- ============================================================================
-- GOALS TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS goals (
    goal_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,

    -- Goal details
    goal_type VARCHAR(50) NOT NULL, -- "emergency_fund", "child_education", "house", "retirement"
    goal_name TEXT NOT NULL,
    target_amount NUMERIC(12, 2) NOT NULL,
    current_amount NUMERIC(12, 2) DEFAULT 0,
    target_date DATE,

    -- Progress
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'completed', 'abandoned')),
    progress_pct NUMERIC(5, 2) GENERATED ALWAYS AS (
        CASE
            WHEN target_amount > 0 THEN LEAST(100, (current_amount / target_amount) * 100)
            ELSE 0
        END
    ) STORED,

    -- Recommended strategy
    recommended_product_id VARCHAR(50) REFERENCES products(product_id),
    monthly_saving_target NUMERIC(12, 2),

    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    completed_at TIMESTAMPTZ
);

CREATE INDEX idx_goals_user_id ON goals(user_id);
CREATE INDEX idx_goals_status ON goals(status);
CREATE INDEX idx_goals_type ON goals(goal_type);
CREATE INDEX idx_goals_target_date ON goals(target_date);

COMMENT ON TABLE goals IS 'User financial goals and progress tracking';

-- ============================================================================
-- TRANSACTIONS TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    product_id VARCHAR(50) REFERENCES products(product_id),
    goal_id UUID REFERENCES goals(goal_id),

    -- Transaction details
    transaction_type VARCHAR(50) NOT NULL, -- "deposit", "withdrawal", "product_purchase"
    amount NUMERIC(12, 2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'INR',

    -- Payment details
    payment_method VARCHAR(50), -- "upi", "netbanking", "cash_deposit"
    payment_reference TEXT,
    payment_status VARCHAR(20) DEFAULT 'pending',

    -- Metadata
    notes TEXT,
    metadata JSONB DEFAULT '{}',

    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    completed_at TIMESTAMPTZ,

    CONSTRAINT chk_tx_status CHECK (payment_status IN ('pending', 'processing', 'completed', 'failed', 'refunded'))
);

CREATE INDEX idx_transactions_user_id ON transactions(user_id);
CREATE INDEX idx_transactions_created_at ON transactions(created_at DESC);
CREATE INDEX idx_transactions_payment_status ON transactions(payment_status);
CREATE INDEX idx_transactions_product_id ON transactions(product_id);

COMMENT ON TABLE transactions IS 'User financial transactions';

-- ============================================================================
-- LEARNING_MODULES TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS learning_modules (
    module_id VARCHAR(50) PRIMARY KEY,
    title JSONB NOT NULL, -- {hi: "बचत की मूल बातें", en: "Basics of Saving"}
    content JSONB NOT NULL, -- {hi: "...", en: "..."}

    -- Module metadata
    category VARCHAR(50), -- "savings", "investing", "insurance", "debt"
    difficulty VARCHAR(20) DEFAULT 'beginner',
    duration_minutes INT,

    -- Media
    video_url TEXT,
    thumbnail_url TEXT,
    audio_urls JSONB, -- {hi: "url", bn: "url"}

    -- Ordering
    sequence_order INT,
    prerequisites JSONB, -- ["module_001", "module_002"]

    -- Status
    is_active BOOLEAN DEFAULT TRUE,

    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT now() NOT NULL
);

CREATE INDEX idx_learning_category ON learning_modules(category);
CREATE INDEX idx_learning_difficulty ON learning_modules(difficulty);
CREATE INDEX idx_learning_sequence ON learning_modules(sequence_order);

COMMENT ON TABLE learning_modules IS 'Financial literacy microlearning content';

-- ============================================================================
-- USER_PROGRESS TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS user_progress (
    progress_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    module_id VARCHAR(50) NOT NULL REFERENCES learning_modules(module_id),

    -- Progress
    status VARCHAR(20) DEFAULT 'started' CHECK (status IN ('started', 'in_progress', 'completed')),
    progress_pct INT DEFAULT 0 CHECK (progress_pct >= 0 AND progress_pct <= 100),
    quiz_score INT,

    -- Timestamps
    started_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    last_accessed_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    completed_at TIMESTAMPTZ,

    CONSTRAINT unique_user_module UNIQUE(user_id, module_id)
);

CREATE INDEX idx_progress_user_id ON user_progress(user_id);
CREATE INDEX idx_progress_module_id ON user_progress(module_id);
CREATE INDEX idx_progress_status ON user_progress(status);

-- ============================================================================
-- SESSIONS TABLE (for USSD/IVR state)
-- ============================================================================
CREATE TABLE IF NOT EXISTS sessions (
    session_id VARCHAR(100) PRIMARY KEY,
    user_id UUID REFERENCES users(user_id),

    -- Session metadata
    channel VARCHAR(20) NOT NULL,
    phone VARCHAR(15),
    state JSONB DEFAULT '{}', -- Current conversation state
    context JSONB DEFAULT '{}', -- Accumulated context

    -- Timestamps
    started_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    last_activity_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    expires_at TIMESTAMPTZ DEFAULT now() + INTERVAL '5 minutes' NOT NULL,

    CONSTRAINT chk_session_channel CHECK (channel IN ('ussd', 'ivr', 'mobile', 'web', 'agent'))
);

CREATE INDEX idx_sessions_user_id ON sessions(user_id);
CREATE INDEX idx_sessions_phone ON sessions(phone);
CREATE INDEX idx_sessions_expires_at ON sessions(expires_at);
CREATE INDEX idx_sessions_channel ON sessions(channel);

COMMENT ON TABLE sessions IS 'Ephemeral session state for USSD/IVR flows';

-- ============================================================================
-- AUDIT_LOGS TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS audit_logs (
    log_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    -- Actor
    user_id UUID REFERENCES users(user_id),
    actor_type VARCHAR(20), -- "user", "system", "agent", "admin"
    actor_id VARCHAR(100),

    -- Action
    action VARCHAR(100) NOT NULL, -- "user.created", "recommendation.shown", "product.purchased"
    resource_type VARCHAR(50),
    resource_id TEXT,

    -- Details
    before_state JSONB,
    after_state JSONB,
    metadata JSONB DEFAULT '{}',

    -- Request context
    ip_address INET,
    user_agent TEXT,
    channel VARCHAR(20),

    -- Timestamp
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL
);

CREATE INDEX idx_audit_user_id ON audit_logs(user_id);
CREATE INDEX idx_audit_action ON audit_logs(action);
CREATE INDEX idx_audit_created_at ON audit_logs(created_at DESC);
CREATE INDEX idx_audit_resource ON audit_logs(resource_type, resource_id);

COMMENT ON TABLE audit_logs IS 'Immutable audit trail for compliance';

-- ============================================================================
-- TRIGGERS FOR UPDATED_AT
-- ============================================================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_profiles_updated_at BEFORE UPDATE ON profiles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_products_updated_at BEFORE UPDATE ON products
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_goals_updated_at BEFORE UPDATE ON goals
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_transactions_updated_at BEFORE UPDATE ON transactions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- SEED DATA FUNCTIONS
-- ============================================================================
CREATE OR REPLACE FUNCTION generate_phone_hash(phone_number TEXT)
RETURNS TEXT AS $$
BEGIN
    -- SHA-256(phone + salt) for privacy-safe analytics
    RETURN encode(digest(phone_number || 'gram_advisor_salt_2025', 'sha256'), 'hex');
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- ============================================================================
-- VIEWS FOR ANALYTICS
-- ============================================================================
CREATE OR REPLACE VIEW user_engagement_summary AS
SELECT
    u.user_id,
    u.phone_hash,
    u.preferred_language,
    u.preferred_channel,
    p.district,
    p.persona_id,
    COUNT(DISTINCT r.rec_id) as recommendations_shown,
    COUNT(DISTINCT CASE WHEN r.user_action = 'accepted' THEN r.rec_id END) as recommendations_accepted,
    COUNT(DISTINCT t.transaction_id) as transactions_count,
    COALESCE(SUM(t.amount), 0) as total_transacted,
    COUNT(DISTINCT g.goal_id) as goals_count,
    MAX(u.last_activity) as last_active_at,
    DATE_PART('day', now() - MAX(u.last_activity)) as days_since_active
FROM users u
LEFT JOIN profiles p ON u.user_id = p.user_id
LEFT JOIN recommendations r ON u.user_id = r.user_id
LEFT JOIN transactions t ON u.user_id = t.user_id AND t.payment_status = 'completed'
LEFT JOIN goals g ON u.user_id = g.user_id AND g.status = 'active'
WHERE u.status = 'active'
GROUP BY u.user_id, u.phone_hash, u.preferred_language, u.preferred_channel, p.district, p.persona_id;

COMMENT ON VIEW user_engagement_summary IS 'KPI dashboard: user engagement metrics';

-- ============================================================================
-- GRANTS (adjust based on your role setup)
-- ============================================================================
-- Example: GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA public TO gramadvisor_app;
-- Example: GRANT SELECT ON ALL TABLES IN SCHEMA public TO gramadvisor_readonly;

-- ============================================================================
-- MIGRATION COMPLETE
-- ============================================================================
