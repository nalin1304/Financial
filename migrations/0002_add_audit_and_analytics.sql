-- Migration 0002: Enhanced audit trails and analytics tables
-- Created: 2025-11-02
-- Dependencies: 0001_create_core_tables.sql

-- ============================================================================
-- MODEL_REGISTRY TABLE (for ML model versioning)
-- ============================================================================
CREATE TABLE IF NOT EXISTS model_registry (
    model_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    model_name VARCHAR(100) NOT NULL,
    model_version VARCHAR(50) NOT NULL,

    -- Model metadata
    algorithm VARCHAR(50),
    framework VARCHAR(50), -- "lightgbm", "pytorch", "tensorflow"
    hyperparameters JSONB,

    -- Artifacts
    artifact_uri TEXT NOT NULL,
    model_size_mb NUMERIC(10, 2),

    -- Performance metrics
    metrics JSONB, -- {ndcg_10: 0.78, auc: 0.85, calibration_error: 0.03}
    training_dataset_hash VARCHAR(64),
    training_duration_seconds INT,

    -- Status
    status VARCHAR(20) DEFAULT 'training' CHECK (status IN ('training', 'validation', 'staging', 'production', 'archived')),
    deployed_at TIMESTAMPTZ,

    -- Governance
    trained_by VARCHAR(100),
    approved_by VARCHAR(100),
    model_card_url TEXT,

    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT now() NOT NULL,

    CONSTRAINT unique_model_version UNIQUE(model_name, model_version)
);

CREATE INDEX idx_model_registry_name ON model_registry(model_name);
CREATE INDEX idx_model_registry_status ON model_registry(status);
CREATE INDEX idx_model_registry_deployed_at ON model_registry(deployed_at DESC);

COMMENT ON TABLE model_registry IS 'ML model versioning and deployment tracking';

-- ============================================================================
-- FEATURE_STORE TABLE (cached features for inference)
-- ============================================================================
CREATE TABLE IF NOT EXISTS feature_store (
    feature_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,

    -- User features
    income_variance NUMERIC(10, 4),
    savings_ratio NUMERIC(5, 4),
    transaction_frequency NUMERIC(8, 4),
    avg_transaction_amount NUMERIC(12, 2),
    goal_completion_rate NUMERIC(5, 4),

    -- Behavioral features
    session_count_30d INT,
    days_since_onboard INT,
    preferred_product_types JSONB, -- ["fd", "rd"]
    channel_usage JSONB, -- {mobile: 0.7, ussd: 0.3}

    -- Contextual features
    district_tier INT, -- 1=urban, 2=semi-urban, 3=rural
    seasonality_index NUMERIC(5, 4),
    local_shg_density NUMERIC(8, 4),

    -- Embedding features (optional)
    user_embedding VECTOR(64), -- Requires pgvector extension

    -- Timestamps
    computed_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    expires_at TIMESTAMPTZ DEFAULT now() + INTERVAL '1 day' NOT NULL,

    CONSTRAINT unique_user_features UNIQUE(user_id)
);

CREATE INDEX idx_feature_store_user_id ON feature_store(user_id);
CREATE INDEX idx_feature_store_expires_at ON feature_store(expires_at);

COMMENT ON TABLE feature_store IS 'Precomputed features for real-time inference';
COMMENT ON COLUMN feature_store.user_embedding IS 'Optional: requires pgvector extension';

-- ============================================================================
-- AB_EXPERIMENTS TABLE (for A/B testing)
-- ============================================================================
CREATE TABLE IF NOT EXISTS ab_experiments (
    experiment_id VARCHAR(50) PRIMARY KEY,
    experiment_name TEXT NOT NULL,
    description TEXT,

    -- Experiment design
    variants JSONB NOT NULL, -- [{id: "control", weight: 0.5}, {id: "treatment", weight: 0.5}]
    targeting_criteria JSONB, -- {districts: ["Jaunpur"], languages: ["hi"]}

    -- Status
    status VARCHAR(20) DEFAULT 'draft' CHECK (status IN ('draft', 'running', 'paused', 'completed')),

    -- Timestamps
    start_date TIMESTAMPTZ,
    end_date TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT now() NOT NULL
);

CREATE INDEX idx_ab_experiments_status ON ab_experiments(status);

-- ============================================================================
-- AB_ASSIGNMENTS TABLE (user assignments to experiments)
-- ============================================================================
CREATE TABLE IF NOT EXISTS ab_assignments (
    assignment_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    experiment_id VARCHAR(50) NOT NULL REFERENCES ab_experiments(experiment_id),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,

    -- Assignment
    variant_id VARCHAR(50) NOT NULL,
    assigned_at TIMESTAMPTZ DEFAULT now() NOT NULL,

    CONSTRAINT unique_user_experiment UNIQUE(user_id, experiment_id)
);

CREATE INDEX idx_ab_assignments_experiment_id ON ab_assignments(experiment_id);
CREATE INDEX idx_ab_assignments_user_id ON ab_assignments(user_id);
CREATE INDEX idx_ab_assignments_variant ON ab_assignments(variant_id);

-- ============================================================================
-- EVENTS TABLE (generic event tracking)
-- ============================================================================
CREATE TABLE IF NOT EXISTS events (
    event_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(user_id) ON DELETE CASCADE,

    -- Event details
    event_type VARCHAR(100) NOT NULL, -- "screen_view", "button_click", "recommendation_shown"
    event_name VARCHAR(200) NOT NULL,
    properties JSONB DEFAULT '{}',

    -- Context
    session_id VARCHAR(100),
    channel VARCHAR(20),
    screen_name VARCHAR(100),

    -- Device/browser info
    device_type VARCHAR(50),
    os_name VARCHAR(50),
    os_version VARCHAR(50),
    app_version VARCHAR(50),

    -- Geo
    ip_address INET,
    country_code VARCHAR(2),
    state VARCHAR(50),
    district VARCHAR(100),

    -- Timestamp
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL
);

CREATE INDEX idx_events_user_id ON events(user_id);
CREATE INDEX idx_events_type ON events(event_type);
CREATE INDEX idx_events_created_at ON events(created_at DESC);
CREATE INDEX idx_events_session_id ON events(session_id);

-- Partitioning by month for scalability (example)
-- ALTER TABLE events PARTITION BY RANGE (created_at);

COMMENT ON TABLE events IS 'Generic event tracking for product analytics';

-- ============================================================================
-- USER_FEEDBACK TABLE (NPS, ratings, comments)
-- ============================================================================
CREATE TABLE IF NOT EXISTS user_feedback (
    feedback_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,

    -- Feedback type
    feedback_type VARCHAR(50) NOT NULL CHECK (feedback_type IN ('nps', 'rating', 'comment', 'bug_report')),

    -- NPS
    nps_score INT CHECK (nps_score IS NULL OR (nps_score >= 0 AND nps_score <= 10)),

    -- Rating
    rating_score INT CHECK (rating_score IS NULL OR (rating_score >= 1 AND rating_score <= 5)),
    rating_category VARCHAR(50), -- "recommendation_quality", "app_usability"

    -- Comment
    comment TEXT,

    -- Context
    channel VARCHAR(20),
    context JSONB, -- {recommendation_id: "...", module_id: "..."}

    -- Status
    status VARCHAR(20) DEFAULT 'new' CHECK (status IN ('new', 'reviewed', 'resolved', 'closed')),
    response TEXT,
    responded_at TIMESTAMPTZ,
    responded_by VARCHAR(100),

    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT now() NOT NULL
);

CREATE INDEX idx_feedback_user_id ON user_feedback(user_id);
CREATE INDEX idx_feedback_type ON user_feedback(feedback_type);
CREATE INDEX idx_feedback_status ON user_feedback(status);
CREATE INDEX idx_feedback_created_at ON user_feedback(created_at DESC);

COMMENT ON TABLE user_feedback IS 'User feedback: NPS, ratings, comments';

-- ============================================================================
-- AGENT_ACTIVITY TABLE (for agent kiosk tracking)
-- ============================================================================
CREATE TABLE IF NOT EXISTS agent_activity (
    activity_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_id VARCHAR(50) NOT NULL,

    -- Agent details
    agent_name TEXT NOT NULL,
    agent_phone VARCHAR(15) NOT NULL,
    district TEXT NOT NULL,
    agent_type VARCHAR(50), -- "shg_leader", "bank_mitra", "teacher"

    -- Activity
    activity_type VARCHAR(50) NOT NULL, -- "onboarding", "kyc_assist", "transaction_assist"
    user_id UUID REFERENCES users(user_id),

    -- Compensation
    compensation_amount NUMERIC(8, 2),
    compensation_status VARCHAR(20) DEFAULT 'pending',

    -- Details
    notes TEXT,
    metadata JSONB DEFAULT '{}',

    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL
);

CREATE INDEX idx_agent_activity_agent_id ON agent_activity(agent_id);
CREATE INDEX idx_agent_activity_user_id ON agent_activity(user_id);
CREATE INDEX idx_agent_activity_type ON agent_activity(activity_type);
CREATE INDEX idx_agent_activity_created_at ON agent_activity(created_at DESC);
CREATE INDEX idx_agent_activity_compensation ON agent_activity(compensation_status);

COMMENT ON TABLE agent_activity IS 'Track agent kiosk activities and compensation';

-- ============================================================================
-- MODEL_PREDICTIONS TABLE (for monitoring)
-- ============================================================================
CREATE TABLE IF NOT EXISTS model_predictions (
    prediction_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    model_version VARCHAR(50) NOT NULL,
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,

    -- Input features (snapshot)
    input_features JSONB NOT NULL,

    -- Predictions
    predictions JSONB NOT NULL, -- [{product_id: "prod-001", score: 0.87}]
    prediction_metadata JSONB, -- {latency_ms: 45, fallback_used: false}

    -- Ground truth (if available)
    ground_truth VARCHAR(50), -- "accepted", "rejected"
    feedback_timestamp TIMESTAMPTZ,

    -- Timestamp
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL
);

CREATE INDEX idx_predictions_model_version ON model_predictions(model_version);
CREATE INDEX idx_predictions_user_id ON model_predictions(user_id);
CREATE INDEX idx_predictions_created_at ON model_predictions(created_at DESC);

COMMENT ON TABLE model_predictions IS 'Log predictions for model monitoring and drift detection';

-- ============================================================================
-- DAILY_METRICS TABLE (aggregated KPIs)
-- ============================================================================
CREATE TABLE IF NOT EXISTS daily_metrics (
    metric_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    metric_date DATE NOT NULL,

    -- Dimensions
    district TEXT,
    channel VARCHAR(20),
    model_version VARCHAR(50),

    -- User metrics
    dau INT DEFAULT 0,
    new_users INT DEFAULT 0,
    active_users_30d INT DEFAULT 0,

    -- Engagement metrics
    sessions_count INT DEFAULT 0,
    avg_session_duration_seconds NUMERIC(10, 2),
    recommendations_shown INT DEFAULT 0,
    recommendations_accepted INT DEFAULT 0,

    -- Transaction metrics
    transactions_count INT DEFAULT 0,
    total_transacted NUMERIC(15, 2) DEFAULT 0,

    -- ML metrics
    model_latency_p50_ms NUMERIC(10, 2),
    model_latency_p99_ms NUMERIC(10, 2),
    model_error_rate NUMERIC(5, 4),
    model_calibration_error NUMERIC(5, 4),

    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL,

    CONSTRAINT unique_daily_metric UNIQUE(metric_date, district, channel, model_version)
);

CREATE INDEX idx_daily_metrics_date ON daily_metrics(metric_date DESC);
CREATE INDEX idx_daily_metrics_district ON daily_metrics(district);

COMMENT ON TABLE daily_metrics IS 'Pre-aggregated daily KPIs for dashboards';

-- ============================================================================
-- ALERTS TABLE (automated alerting)
-- ============================================================================
CREATE TABLE IF NOT EXISTS alerts (
    alert_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    -- Alert details
    alert_type VARCHAR(50) NOT NULL, -- "model_drift", "api_latency", "error_rate"
    severity VARCHAR(20) NOT NULL CHECK (severity IN ('P0', 'P1', 'P2', 'P3')),
    title TEXT NOT NULL,
    description TEXT,

    -- Context
    metric_name VARCHAR(100),
    threshold_value NUMERIC(15, 4),
    actual_value NUMERIC(15, 4),
    metadata JSONB DEFAULT '{}',

    -- Status
    status VARCHAR(20) DEFAULT 'open' CHECK (status IN ('open', 'acknowledged', 'resolved', 'closed')),
    acknowledged_by VARCHAR(100),
    acknowledged_at TIMESTAMPTZ,
    resolved_at TIMESTAMPTZ,

    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL
);

CREATE INDEX idx_alerts_type ON alerts(alert_type);
CREATE INDEX idx_alerts_severity ON alerts(severity);
CREATE INDEX idx_alerts_status ON alerts(status);
CREATE INDEX idx_alerts_created_at ON alerts(created_at DESC);

-- ============================================================================
-- TRIGGERS
-- ============================================================================
CREATE TRIGGER update_model_registry_updated_at BEFORE UPDATE ON model_registry
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_ab_experiments_updated_at BEFORE UPDATE ON ab_experiments
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_user_feedback_updated_at BEFORE UPDATE ON user_feedback
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- MATERIALIZED VIEWS FOR ANALYTICS
-- ============================================================================
CREATE MATERIALIZED VIEW IF NOT EXISTS cohort_retention AS
SELECT
    DATE_TRUNC('week', u.created_at) as cohort_week,
    p.district,
    COUNT(DISTINCT u.user_id) as cohort_size,
    COUNT(DISTINCT CASE WHEN u.last_activity >= u.created_at + INTERVAL '1 week' THEN u.user_id END) as week_1_retained,
    COUNT(DISTINCT CASE WHEN u.last_activity >= u.created_at + INTERVAL '4 weeks' THEN u.user_id END) as week_4_retained,
    COUNT(DISTINCT CASE WHEN u.last_activity >= u.created_at + INTERVAL '8 weeks' THEN u.user_id END) as week_8_retained
FROM users u
LEFT JOIN profiles p ON u.user_id = p.user_id
WHERE u.status = 'active'
GROUP BY DATE_TRUNC('week', u.created_at), p.district;

CREATE INDEX idx_cohort_retention_week ON cohort_retention(cohort_week DESC);

COMMENT ON MATERIALIZED VIEW cohort_retention IS 'Weekly cohort retention analysis';

-- Refresh schedule (example with pg_cron extension)
-- SELECT cron.schedule('refresh_cohort_retention', '0 1 * * *', 'REFRESH MATERIALIZED VIEW cohort_retention');

-- ============================================================================
-- UTILITY FUNCTIONS
-- ============================================================================

-- Function to compute NPS score
CREATE OR REPLACE FUNCTION compute_nps(start_date DATE, end_date DATE)
RETURNS TABLE(nps_score NUMERIC, promoters_pct NUMERIC, passives_pct NUMERIC, detractors_pct NUMERIC) AS $$
BEGIN
    RETURN QUERY
    SELECT
        (COUNT(*) FILTER (WHERE nps_score >= 9) - COUNT(*) FILTER (WHERE nps_score <= 6))::NUMERIC / NULLIF(COUNT(*), 0) * 100 as nps_score,
        COUNT(*) FILTER (WHERE nps_score >= 9)::NUMERIC / NULLIF(COUNT(*), 0) * 100 as promoters_pct,
        COUNT(*) FILTER (WHERE nps_score >= 7 AND nps_score <= 8)::NUMERIC / NULLIF(COUNT(*), 0) * 100 as passives_pct,
        COUNT(*) FILTER (WHERE nps_score <= 6)::NUMERIC / NULLIF(COUNT(*), 0) * 100 as detractors_pct
    FROM user_feedback
    WHERE feedback_type = 'nps'
      AND created_at >= start_date
      AND created_at < end_date + INTERVAL '1 day';
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION compute_nps IS 'Calculate NPS score for a date range';

-- Function to detect model drift
CREATE OR REPLACE FUNCTION detect_model_drift(
    p_model_version VARCHAR,
    p_days_back INT DEFAULT 7,
    p_threshold NUMERIC DEFAULT 0.10
)
RETURNS TABLE(has_drift BOOLEAN, drift_score NUMERIC, recommendation TEXT) AS $$
DECLARE
    v_recent_acceptance_rate NUMERIC;
    v_baseline_acceptance_rate NUMERIC;
    v_drift_score NUMERIC;
BEGIN
    -- Calculate recent acceptance rate
    SELECT
        COUNT(*) FILTER (WHERE user_action = 'accepted')::NUMERIC / NULLIF(COUNT(*), 0)
    INTO v_recent_acceptance_rate
    FROM recommendations
    WHERE model_version = p_model_version
      AND created_at >= now() - (p_days_back || ' days')::INTERVAL;

    -- Calculate baseline acceptance rate (e.g., first 30 days of model)
    SELECT
        COUNT(*) FILTER (WHERE user_action = 'accepted')::NUMERIC / NULLIF(COUNT(*), 0)
    INTO v_baseline_acceptance_rate
    FROM (
        SELECT user_action
        FROM recommendations
        WHERE model_version = p_model_version
        ORDER BY created_at
        LIMIT 1000
    ) baseline;

    v_drift_score := ABS(v_recent_acceptance_rate - v_baseline_acceptance_rate);

    RETURN QUERY SELECT
        v_drift_score > p_threshold as has_drift,
        v_drift_score,
        CASE
            WHEN v_drift_score > p_threshold THEN 'Model drift detected! Consider retraining.'
            ELSE 'Model performance stable.'
        END;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION detect_model_drift IS 'Detect model drift by comparing acceptance rates';

-- ============================================================================
-- MIGRATION COMPLETE
-- ============================================================================
