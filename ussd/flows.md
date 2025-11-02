# GramAdvisor USSD Flows Specification

**USSD Code**: `*123*01#`
**Session Timeout**: 300 seconds (5 minutes)
**Max Menu Depth**: 5 levels
**Languages**: 15+ (auto-detect from first interaction)

---

## Architecture

```
User Dials *123*01#
        ↓
  Welcome Screen (L0)
        ↓
  Main Menu (L1)
   ├── 1. Set a Goal
   ├── 2. Get Advice
   ├── 3. Learning
   ├── 4. My Account
   └── 0. Agent
```

---

## L0: Welcome Screen

**Code**: `MENU_000`
**Timeout**: 60s

```
*123*01#

Welcome to GramAdvisor!
आपका स्वागत है!

Select language:
1. हिंदी (Hindi)
2. English
3. বাংলা (Bengali)
4. मराठी (Marathi)
5. తెలుగు (Telugu)
6. தமிழ் (Tamil)
7. ગુજરાતી (Gujarati)
8. ಕನ್ನಡ (Kannada)
9. More languages
0. Help

Reply: [1-9, 0]
```

**Session State**:
```json
{
  "session_id": "sess-uuid",
  "phone": "9876543210",
  "current_menu": "MENU_000",
  "language": null,
  "context": {}
}
```

---

## L1: Main Menu (Hindi Example)

**Code**: `MENU_100`
**Previous**: Language selection
**Timeout**: 180s

```
GramAdvisor - मुख्य मेनू

1. बचत लक्ष्य बनाएं (Set Goal)
2. सलाह पाएं (Get Advice)
3. सीखें (Learning)
4. मेरा खाता (My Account)
9. भाषा बदलें (Change Lang)
0. एजेंट से बात करें (Agent)

Reply: [1-4, 9, 0]
```

**Session State**:
```json
{
  "session_id": "sess-uuid",
  "phone": "9876543210",
  "current_menu": "MENU_100",
  "language": "hi",
  "context": {
    "menu_history": ["MENU_000"]
  }
}
```

---

## L2.1: Set a Goal

**Code**: `MENU_210`
**Previous**: Main Menu → Option 1

```
बचत लक्ष्य चुनें:

1. आपातकालीन निधि
   (Emergency Fund)
2. बच्चों की शिक्षा
   (Child Education)
3. घर खरीदना
   (House Purchase)
4. शादी
   (Marriage)
5. रिटायरमेंट
   (Retirement)
6. अन्य (Other)

0. वापस (Back)

Reply: [1-6, 0]
```

**User selects**: `2` (Child Education)

**Next Screen** (`MENU_211`):
```
बच्चों की शिक्षा

लक्ष्य राशि? (Goal Amount)
उदाहरण: 500000 (₹5 लाख)

₹ _________

0. वापस (Back)

Reply: [amount]
```

**User enters**: `500000`

**Next Screen** (`MENU_212`):
```
लक्ष्य समय?
(How many years?)

उदाहरण: 10 (10 years)

Years: _____

0. वापस (Back)

Reply: [years]
```

**User enters**: `10`

**Next Screen** (`MENU_213`):
```
आपकी मासिक आय?
(Monthly income?)

उदाहरण: 12000

₹ _________

0. Skip
Reply: [amount or 0]
```

**User enters**: `12000`

**Next Screen** (`MENU_214` - Confirmation):
```
लक्ष्य सारांश:

🎯 बच्चों की शिक्षा
💰 ₹5,00,000
📅 10 वर्ष में
💵 मासिक आय: ₹12,000

हम आपके लिए सबसे अच्छे विकल्प खोज रहे हैं...

1. सलाह देखें
0. वापस (Back)

Reply: [1, 0]
```

**API Call**:
```http
POST /v1/goals
{
  "user_id": "uuid",
  "goal_type": "child_education",
  "goal_name": "बच्चों की शिक्षा",
  "target_amount": 500000,
  "target_date": "2035-11-02",
  "context": {
    "channel": "ussd",
    "session_id": "sess-uuid"
  }
}
```

---

## L2.2: Get Advice

**Code**: `MENU_220`
**Previous**: Main Menu → Option 2

```
सलाह प्रकार:

1. बचत योजनाएं
   (Savings Plans)
2. निवेश विकल्प
   (Investment Options)
3. बीमा
   (Insurance)
4. ऋण सलाह
   (Loan Advice)

0. वापस (Back)

Reply: [1-4, 0]
```

**User selects**: `1` (Savings Plans)

**Next Screen** (`MENU_221`):
```
आपकी आय कैसी है?

1. दैनिक (Daily)
2. साप्ताहिक (Weekly)
3. मासिक (Monthly)
4. मौसमी (Seasonal)

0. वापस (Back)

Reply: [1-4, 0]
```

**User selects**: `4` (Seasonal)

**Next Screen** (`MENU_222` - Loading):
```
⏳ कृपया प्रतीक्षा करें...
   (Please wait...)

आपके लिए सबसे अच्छे 3 विकल्प खोज रहे हैं...

(Auto-advance in 2s)
```

**API Call**:
```http
POST /v1/recommendations
{
  "user_id": "uuid",
  "context": {
    "channel": "ussd",
    "session_id": "sess-uuid",
    "income_cadence": "seasonal"
  },
  "limit": 3
}
```

**Next Screen** (`MENU_223` - Recommendations):
```
✅ आपके लिए 3 विकल्प:

1. ग्रामीण बैंक RD
   ब्याज: 6.5% | ₹100 से

2. SHG बचत योजना
   ब्याज: 7.0% | ₹50 से

3. पोस्ट ऑफिस TD
   ब्याज: 7.5% | ₹1000 से

Reply 1/2/3 for details
0. वापस (Back)

Reply: [1-3, 0]
```

**User selects**: `1`

**Next Screen** (`MENU_224` - Product Details):
```
ग्रामीण बैंक RD
─────────────────
✓ नियमित जमा (Recurring)
✓ 6.5% ब्याज
✓ न्यूनतम: ₹100/माह
✓ अवधि: 12-60 महीने
✓ कोई दंड नहीं

क्यों सिफारिश की?
→ मौसमी आय के लिए उपयुक्त
→ कम न्यूनतम राशि
→ सुरक्षित बैंक जमा

1. स्वीकार करें (Accept)
2. अन्य देखें (See Others)
0. वापस (Back)

Reply: [1-2, 0]
```

**User selects**: `1` (Accept)

**Next Screen** (`MENU_225` - Acceptance):
```
✅ बढ़िया चुनाव!

ग्रामीण बैंक RD स्वीकृत।

अगले कदम:
→ हमारे एजेंट आपसे संपर्क करेंगे
→ SMS में विवरण भेजा गया
→ +91-9876543210

1. मुख्य मेनू (Main Menu)
0. समाप्त (End)

Reply: [1, 0]
```

**API Call**:
```http
PATCH /v1/recommendations/{rec_id}
{
  "user_action": "accepted",
  "action_timestamp": "2025-11-02T10:30:00Z"
}
```

---

## L2.3: Learning Modules

**Code**: `MENU_230`
**Previous**: Main Menu → Option 3

```
सीखें (Learning):

1. बचत की मूल बातें
   (Basics of Saving)
2. निवेश क्या है?
   (What is Investment?)
3. बीमा की ज़रूरत
   (Need for Insurance)
4. क़र्ज़ से बचें
   (Avoid Debt Traps)

0. वापस (Back)

Reply: [1-4, 0]
```

**User selects**: `1`

**Next Screen** (`MENU_231` - Module Content):
```
बचत की मूल बातें
─────────────────
📚 Part 1/3

बचत क्यों ज़रूरी है?
• आपातकाल के लिए
• बच्चों की पढ़ाई
• भविष्य सुरक्षित

50% रुपये बचाएं...

1. अगला (Next)
2. Audio सुनें (Listen)
0. वापस (Back)

Reply: [1-2, 0]
```

**IVR Integration**: If user presses `2`, initiate IVR callback with pre-recorded audio.

---

## L2.4: My Account

**Code**: `MENU_240`
**Previous**: Main Menu → Option 4

```
मेरा खाता:

1. मेरे लक्ष्य (My Goals)
   Active: 2
2. लेन-देन (Transactions)
   Last: ₹5,000 (2 days ago)
3. सिफारिशें (Recommendations)
   Pending: 1
4. प्रोफ़ाइल (Profile)

0. वापस (Back)

Reply: [1-4, 0]
```

---

## L3: Agent Connect

**Code**: `MENU_000_AGENT`
**Previous**: Main Menu → Option 0

```
एजेंट से संपर्क:

आपके नज़दीक के एजेंट:
📍 रामू कुमार (SHG Leader)
   जौनपुर, गोपालपुर
   📞 98765-XXXXX

आप क्या करना चाहेंगे?

1. कॉल शेड्यूल करें
2. SMS भेजें
3. अन्य एजेंट देखें

0. वापस (Back)

Reply: [1-3, 0]
```

---

## Session Management

### Session State Schema
```json
{
  "session_id": "sess-uuid",
  "phone": "9876543210",
  "user_id": "user-uuid",
  "language": "hi",
  "current_menu": "MENU_223",
  "menu_history": ["MENU_000", "MENU_100", "MENU_220", "MENU_221", "MENU_222"],
  "context": {
    "income_cadence": "seasonal",
    "goal_type": "child_education",
    "selected_product_id": "prod-0001",
    "last_interaction": "2025-11-02T10:30:00Z"
  },
  "expires_at": "2025-11-02T10:35:00Z"
}
```

### Session Persistence
- **Storage**: Redis with TTL 300s
- **Key**: `ussd:session:{session_id}`
- **Renewal**: Every user input extends TTL by 180s

---

## Error Handling

### Invalid Input
```
❌ गलत इनपुट!
   (Invalid Input!)

कृपया मेनू से विकल्प चुनें।
(Please select from menu)

Reply: [valid options]
```

### Session Timeout
```
⏱️ सत्र समाप्त!
   (Session Expired!)

पुनः डायल करें: *123*01#

या हमें कॉल करें:
📞 1800-XXX-XXXX
```

### API Error
```
⚠️ तकनीकी समस्या!
   (Technical Issue!)

कृपया बाद में पुनः प्रयास करें।

या एजेंट से संपर्क करें:
📞 1800-XXX-XXXX

1. पुनः प्रयास (Retry)
0. समाप्त (End)

Reply: [1, 0]
```

---

## Analytics Events

Log every USSD interaction:
```json
{
  "event_type": "ussd_interaction",
  "session_id": "sess-uuid",
  "user_id": "user-uuid",
  "menu_code": "MENU_223",
  "user_input": "1",
  "timestamp": "2025-11-02T10:30:00Z",
  "response_time_ms": 456,
  "language": "hi"
}
```

---

## Load Testing Scenarios

1. **Peak Load**: 1000 concurrent sessions
2. **Session Duration**: 2-4 minutes avg
3. **API Latency**: <500ms p99
4. **Session Persistence**: 99.9% accuracy

---

## Telco Integration

### Supported Providers
- **Jio**: USSD Gateway API
- **Airtel**: USSD-GW REST API
- **BSNL**: Legacy USSD protocol

### Callback URL
```
POST https://api.gramadvisor.in/v1/ussd/callback
```

### Request Format (Jio Example)
```json
{
  "sessionId": "jio-sess-12345",
  "msisdn": "919876543210",
  "ussdString": "*123*01#",
  "userInput": "1",
  "language": "en"
}
```

### Response Format
```json
{
  "sessionId": "sess-uuid",
  "message": "Welcome to GramAdvisor!\n1. Hindi\n2. English...",
  "continueSession": true,
  "timeout": 180
}
```

---

## Localization

Each menu has translations in all 15+ languages:

**Example** (`MENU_100` translations):
- `hi`: "GramAdvisor - मुख्य मेनू"
- `bn`: "GramAdvisor - প্রধান মেনু"
- `mr`: "GramAdvisor - मुख्य मेनू"
- `te`: "GramAdvisor - ప్రధాన మెను"
- ...and 11 more

**Storage**: `i18n/ussd/{lang}/menus.json`

---

## Future Enhancements

1. **USSD Push**: Proactive notifications (e.g., "Your goal is 50% complete!")
2. **Voice Integration**: Seamless IVR handoff for complex queries
3. **Image Support**: For feature phones with USSD 2.0
4. **Gamification**: Achievement badges via USSD

---

**Specification Version**: 1.0
**Last Updated**: 2025-11-02
**Owner**: Product Team
