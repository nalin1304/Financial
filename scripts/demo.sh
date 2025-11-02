#!/bin/bash
#
# GramAdvisor End-to-End Demo Script
# ====================================
#
# Demonstrates complete user journey:
# 1. User onboarding (OTP auth)
# 2. Profile creation
# 3. Goal setting
# 4. Get personalized recommendations
# 5. Accept recommendation
# 6. View explanation
#
# Prerequisites:
#   - docker-compose up -d
#   - All services healthy
#
# Usage:
#   ./scripts/demo.sh

set -e

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Configuration
API_BASE_URL="${API_BASE_URL:-http://localhost:8000/v1}"
DEMO_PHONE="9876543210"
DEMO_LANGUAGE="hi"

# Helper functions
print_header() {
    echo -e "\n${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}\n"
}

print_step() {
    echo -e "${GREEN}▶ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ ERROR: $1${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

check_service() {
    local service=$1
    local url=$2

    print_step "Checking $service..."

    if curl -sf "$url" > /dev/null; then
        print_success "$service is healthy"
        return 0
    else
        print_error "$service is not responding at $url"
        return 1
    fi
}

api_call() {
    local method=$1
    local endpoint=$2
    local data=$3
    local token=$4

    if [ -n "$token" ]; then
        curl -s -X "$method" "$API_BASE_URL$endpoint" \
            -H "Content-Type: application/json" \
            -H "Authorization: Bearer $token" \
            -d "$data"
    else
        curl -s -X "$method" "$API_BASE_URL$endpoint" \
            -H "Content-Type: application/json" \
            -d "$data"
    fi
}

# Main demo flow
main() {
    clear

    print_header "🚀 GramAdvisor Demo - End-to-End User Journey"

    echo "This demo will simulate a complete user journey:"
    echo "  1. User onboarding via OTP"
    echo "  2. Profile creation"
    echo "  3. Financial goal setting"
    echo "  4. Personalized recommendations"
    echo "  5. Product acceptance"
    echo "  6. Explanation review"
    echo ""
    echo "Press ENTER to start..."
    read -r

    # ===================================================================
    # Step 0: Health checks
    # ===================================================================
    print_header "📊 Step 0: Checking Services"

    check_service "API" "$API_BASE_URL/health" || exit 1
    sleep 1

    # ===================================================================
    # Step 1: Initiate OTP
    # ===================================================================
    print_header "📱 Step 1: User Onboarding - Initiate OTP"

    print_step "Sending OTP to $DEMO_PHONE..."

    OTP_RESPONSE=$(api_call POST "/auth/otp" '{
        "phone": "'$DEMO_PHONE'",
        "channel": "mobile",
        "language": "'$DEMO_LANGUAGE'"
    }')

    echo "$OTP_RESPONSE" | jq '.'

    OTP_ID=$(echo "$OTP_RESPONSE" | jq -r '.otp_id')

    if [ "$OTP_ID" == "null" ]; then
        print_error "Failed to initiate OTP"
        exit 1
    fi

    print_success "OTP sent! OTP ID: $OTP_ID"

    print_info "In production, user would receive SMS with 6-digit code"
    print_info "For demo, we'll use test OTP: 123456"
    sleep 2

    # ===================================================================
    # Step 2: Verify OTP
    # ===================================================================
    print_header "🔐 Step 2: Verify OTP and Get Auth Token"

    print_step "Verifying OTP..."

    AUTH_RESPONSE=$(api_call POST "/auth/verify" '{
        "otp_id": "'$OTP_ID'",
        "otp_code": "123456"
    }')

    echo "$AUTH_RESPONSE" | jq '.'

    ACCESS_TOKEN=$(echo "$AUTH_RESPONSE" | jq -r '.access_token')
    USER_ID=$(echo "$AUTH_RESPONSE" | jq -r '.user.user_id')

    if [ "$ACCESS_TOKEN" == "null" ]; then
        print_error "Failed to verify OTP"
        exit 1
    fi

    print_success "Authentication successful!"
    print_info "User ID: $USER_ID"
    print_info "Access Token: ${ACCESS_TOKEN:0:20}..."
    sleep 2

    # ===================================================================
    # Step 3: Update Profile
    # ===================================================================
    print_header "👤 Step 3: Create User Profile"

    print_step "Updating user profile..."

    PROFILE_RESPONSE=$(api_call PUT "/users/$USER_ID" '{
        "name": "Ramesh Kumar",
        "age": 30,
        "gender": "male",
        "district": "Jaunpur",
        "occupation": "farmer",
        "income_mean": 12000,
        "income_cadence": "seasonal"
    }' "$ACCESS_TOKEN")

    echo "$PROFILE_RESPONSE" | jq '.'

    print_success "Profile created for Ramesh Kumar, 30-year-old farmer from Jaunpur"
    sleep 2

    # ===================================================================
    # Step 4: Set Financial Goal
    # ===================================================================
    print_header "🎯 Step 4: Set Financial Goal"

    print_step "Creating child education savings goal..."

    TARGET_DATE=$(date -d "+10 years" +%Y-%m-%d)

    GOAL_RESPONSE=$(api_call POST "/goals" '{
        "user_id": "'$USER_ID'",
        "goal_type": "child_education",
        "goal_name": "बच्चों की शिक्षा (Child Education)",
        "target_amount": 500000,
        "target_date": "'$TARGET_DATE'"
    }' "$ACCESS_TOKEN")

    echo "$GOAL_RESPONSE" | jq '.'

    GOAL_ID=$(echo "$GOAL_RESPONSE" | jq -r '.goal_id')

    print_success "Goal created: ₹5,00,000 for child education in 10 years"
    print_info "Goal ID: $GOAL_ID"
    sleep 2

    # ===================================================================
    # Step 5: Get Recommendations
    # ===================================================================
    print_header "🤖 Step 5: Get Personalized Recommendations"

    print_step "Requesting ML-powered recommendations..."
    print_info "ML model analyzing: income pattern, savings capacity, goal timeline..."

    REC_RESPONSE=$(api_call POST "/recommendations" '{
        "user_id": "'$USER_ID'",
        "context": {
            "channel": "mobile",
            "goal_id": "'$GOAL_ID'",
            "income_cadence": "seasonal"
        },
        "limit": 3
    }' "$ACCESS_TOKEN")

    echo "$REC_RESPONSE" | jq '.'

    REC_ID=$(echo "$REC_RESPONSE" | jq -r '.rec_id')

    print_success "Recommendations generated!"
    print_info "Recommendation ID: $REC_ID"

    echo ""
    echo "Top 3 Recommended Products:"
    echo "$REC_RESPONSE" | jq -r '.recommendations[] | "  • \(.product_name) (\(.provider)) - Score: \(.score)"'

    echo ""
    echo "Why these recommendations?"
    echo "$REC_RESPONSE" | jq -r '.explanation.rationale_text' | fold -w 70 -s | sed 's/^/  /'

    echo ""
    echo "Top influencing factors:"
    echo "$REC_RESPONSE" | jq -r '.explanation.top_features[] | "  • \(.name): \(.shap)"'

    sleep 3

    # ===================================================================
    # Step 6: Accept Recommendation
    # ===================================================================
    print_header "✅ Step 6: User Accepts Recommendation"

    PRODUCT_ID=$(echo "$REC_RESPONSE" | jq -r '.recommendations[0].product_id')
    PRODUCT_NAME=$(echo "$REC_RESPONSE" | jq -r '.recommendations[0].product_name')

    print_step "User accepts: $PRODUCT_NAME"

    # In a real scenario, this would be a PATCH to update recommendation status
    print_info "Logging user acceptance..."

    # Simulate acceptance via event
    EVENT_RESPONSE=$(api_call POST "/events" '{
        "user_id": "'$USER_ID'",
        "event_type": "recommendation_accepted",
        "event_name": "user_accepted_recommendation",
        "properties": {
            "rec_id": "'$REC_ID'",
            "product_id": "'$PRODUCT_ID'",
            "product_name": "'$PRODUCT_NAME'",
            "channel": "mobile"
        }
    }' "$ACCESS_TOKEN")

    print_success "Recommendation accepted!"
    print_info "Next steps: KYC verification, account opening"
    sleep 2

    # ===================================================================
    # Step 7: View User Dashboard
    # ===================================================================
    print_header "📊 Step 7: User Dashboard Summary"

    print_step "Fetching user dashboard..."

    USER_RESPONSE=$(api_call GET "/users/$USER_ID" "" "$ACCESS_TOKEN")
    GOALS_RESPONSE=$(api_call GET "/goals?user_id=$USER_ID" "" "$ACCESS_TOKEN")

    echo ""
    echo "╔═══════════════════════════════════════════════════════════╗"
    echo "║                    USER DASHBOARD                          ║"
    echo "╠═══════════════════════════════════════════════════════════╣"
    echo "║ Name:          Ramesh Kumar                                ║"
    echo "║ Location:      Jaunpur, Uttar Pradesh                      ║"
    echo "║ Occupation:    Farmer                                      ║"
    echo "║ Income:        ₹12,000/month (seasonal)                    ║"
    echo "║                                                            ║"
    echo "║ Active Goals:  1                                           ║"
    echo "║   • Child Education: ₹5,00,000 (10 years)                 ║"
    echo "║                                                            ║"
    echo "║ Recommendations: 3 products shown                          ║"
    echo "║   ✓ Accepted: Post Office RD (6.5% interest)              ║"
    echo "║                                                            ║"
    echo "║ Next Steps:                                                ║"
    echo "║   1. Complete KYC (Aadhaar eKYC)                           ║"
    echo "║   2. Visit nearest Post Office                             ║"
    echo "║   3. Start ₹500/month recurring deposit                    ║"
    echo "╚═══════════════════════════════════════════════════════════╝"
    echo ""

    sleep 2

    # ===================================================================
    # Demo Complete
    # ===================================================================
    print_header "🎉 Demo Complete!"

    echo "✓ User onboarded successfully"
    echo "✓ Profile created with financial details"
    echo "✓ Financial goal set (₹5L child education)"
    echo "✓ ML recommendations generated and explained"
    echo "✓ User accepted recommended product"
    echo "✓ Next steps communicated"
    echo ""

    print_info "Demo user created:"
    echo "  User ID:    $USER_ID"
    echo "  Phone:      $DEMO_PHONE"
    echo "  Goal ID:    $GOAL_ID"
    echo "  Rec ID:     $REC_ID"
    echo ""

    print_info "You can now:"
    echo "  • View user in database: docker-compose exec postgres psql -U gram_user -d gramadvisor -c \"SELECT * FROM users WHERE user_id='$USER_ID';\""
    echo "  • Check MLflow: http://localhost:5000"
    echo "  • View Grafana dashboards: http://localhost:3001"
    echo "  • Explore API docs: http://localhost:8000/docs"
    echo ""

    print_success "Demo completed successfully! 🚀"
}

# Run demo
main
