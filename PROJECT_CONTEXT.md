# 🎯 PROJECT CONTEXT & CONTINUATION GUIDE

**Last Updated**: 2026-08-31  
**Project**: mutaxasis_kerak_bot - Telegram Bot for Uzbekistan Service Marketplace  
**Status**: In Development (NOT launched)  
**Purpose**: Complete context for resuming work in a fresh conversation

---

## 📌 QUICK START - READ THIS FIRST

### What This Bot Does
Connects service specialists (electricians, plumbers, etc.) with customers in Uzbekistan via Telegram. Specialists register with profiles/portfolios, customers search by profession/region/district, leave reviews.

### Current Situation
- ✅ **Core features working**: Registration, search, reviews, portfolios
- ⚠️ **CRITICAL SECURITY ISSUE**: Bot token exposed in `.env` file
- 🚧 **Two features need integration**: ID verification + Payment system
- 📋 **Tasks created but not started**: 9 implementation tasks waiting
- 📝 **Plans ready**: Detailed implementation plan + legal compliance guide

### What's NOT Been Done Yet
- ❌ Bot token NOT rotated (still exposed)
- ❌ Security fixes NOT applied (only planned)
- ❌ InProgress features NOT integrated (only planned)
- ❌ NO code changes made - all planning/analysis phase

---

## 🗺️ PROJECT STRUCTURE

```
C:\Users\Hojiakbar\Documents\mutaxasis_kerak_bot\
├── app/
│   ├── main.py                 # Entry point, registers routers
│   ├── config/settings.py      # Loads BOT_TOKEN from .env
│   ├── database/
│   │   ├── models.py           # 5 tables: specialists, reviews, profile_views, 
│   │   │                       #   rating_snapshots, portfolio_items
│   │   └── db.py               # async_session_factory pattern
│   ├── handlers/               # Message/callback handlers (6 files)
│   ├── keyboards/              # UI components (reply.py, inline.py, callbacks.py)
│   ├── states/                 # FSM state machines
│   ├── services/
│   │   └── matching_service.py # Database CRUD operations
│   ├── utils/validators.py     # Phone/name validation
│   └── data/                   # categories.py, regions.py (Uzbekistan data)
│
├── InProgress/                 # ⚠️ FEATURES TO INTEGRATE
│   ├── id_verification.py      # Dataclass skeleton (not connected)
│   ├── payment.py              # Dataclass skeleton (not connected)
│   └── README.md
│
├── .env                        # ⚠️ EXPOSED TOKEN: 8810045423:AAFV900MLHyQbDmgRKAS8RDNGTk2plIJZX0
├── mutaxasis.db                # SQLite database
├── requirements.txt            # aiogram 3.7.0, SQLAlchemy 2.0.36, etc.
├── updated/                    # Backup directory (for security fixes)
│
├── SECURITY_AUDIT_REPORT_20260829.md  # ✅ Completed audit (13 vulnerabilities)
├── PROJECT_CONTEXT.md          # 👈 THIS FILE
│
└── .claude/
    ├── agents/
    │   ├── des.md              # Security audit agent (custom)
    │   └── fix.md              # Remediation agent (custom)
    └── plans/
        └── humming-honking-waterfall.md  # Full implementation plan
```

**Tech Stack**: Python 3.12, aiogram 3.7.0, SQLAlchemy 2.0 (async), SQLite

---

## 🚨 CRITICAL: SECURITY ISSUES

### Status
- **Audit**: ✅ Complete (report: `SECURITY_AUDIT_REPORT_20260829.md`)
- **Fixes**: ❌ NOT applied (remediation plan created but not executed)

### Vulnerabilities Found (13 total)
| Severity | Count | Examples |
|----------|-------|----------|
| CRITICAL | 1 | Exposed bot token in `.env` |
| HIGH | 3 | SQL injection risk, path traversal, no rate limiting |
| MEDIUM | 4 | Input validation, error handling, session timeout, DB config |
| LOW | 5 | Logging, webhooks, dependency scanning, length limits, DB errors |

### IMMEDIATE ACTION REQUIRED
1. **Revoke bot token** via @BotFather on Telegram
2. **Generate new token**, update `.env`
3. **Check git history**: `git log --all --full-history -- .env`
4. If token was committed, treat repo as compromised

**Current exposed token**: `8810045423:AAFV900MLHyQbDmgRKAS8RDNGTk2plIJZX0`

---

## 🔨 MAIN TASK: INTEGRATE InProgress FEATURES

### What Needs Integration
Two skeleton features exist in `InProgress/` but are NOT connected to database/handlers/UI:

#### 1. ID Verification System
**What it does**: Specialists upload passport/ID (front, back) + selfie → Admin approves/rejects → Verified specialists get ✅ badge

**Legal requirements (Uzbekistan)**:
- User consent before collecting ID photos
- Privacy policy explaining data use
- Encrypt stored photos
- Auto-delete after 90 days
- Accept both passport AND national ID card

**Current state**: Just a dataclass in `InProgress/id_verification.py`

#### 2. Payment/Subscription System
**What it does**: 3 tiers (Basic=free, Premium=50k UZS/mo, Pro=100k UZS/mo), payment via Click/Payme/Uzum Bank

**Legal requirements (Uzbekistan)**:
- ⚠️ CANNOT process real payments without:
  - Business registration (IE or LLC) ~$17
  - TIN (STIR) tax ID
  - Merchant agreement with payment provider
  - Bank account for settlements
- Tax implications for subscription revenue
- Must issue receipts (faktura)

**Implementation strategy**: Build with TEST MODE flags, enable real payments only after legal setup

**Current state**: Just a dataclass in `InProgress/payment.py`

### Implementation Plan
**Full details**: `.claude/plans/humming-honking-waterfall.md`

**9 Tasks Created** (#2-#10, all pending):
1. **#2**: Add database models (IDVerification, Payment tables + Specialist extensions)
2. **#3**: Create service layer (`verification_service.py`, `payment_service.py`)
3. **#4**: Create FSM states (`verification_states.py`, `payment_states.py`)
4. **#5**: Add callback classes (4 new CallbackData classes)
5. **#6**: Create keyboards (5 new inline keyboards, update main menu)
6. **#7**: Create verification handlers (`handlers/verification.py`)
7. **#8**: Create payment handlers (`handlers/payment.py`)
8. **#9**: Integrate into `main.py` (register routers)
9. **#10**: Testing (database migration, end-to-end flows)

**Estimated time**: 7-10 hours total

---

## 📋 TASK STATUS & NEXT STEPS

### Immediate (Do First - 5 minutes)
```bash
# CRITICAL: Rotate bot token
# 1. Message @BotFather on Telegram
# 2. Use /revoke command for current bot
# 3. Generate new token
# 4. Update .env file
# 5. Check: git log --all --full-history -- .env
```

### Short Term (This Week)
Choose ONE path:

**Path A: Security Fixes First**
```bash
cd "C:\Users\Hojiakbar\Documents\mutaxasis_kerak_bot"
cat SECURITY_AUDIT_REPORT_20260829.md  # Read audit
# Start with HIGH priority fixes after token rotation
```

**Path B: Feature Integration First**
```bash
cd "C:\Users\Hojiakbar\Documents\mutaxasis_kerak_bot"
cat .claude/plans/humming-honking-waterfall.md  # Read plan
# Start with Task #2 (database models)
```

**Recommended**: Token rotation → Feature integration → Security fixes

### Before Production Launch
- [ ] All security fixes applied
- [ ] InProgress features fully tested
- [ ] Business registered (IE or LLC)
- [ ] Payment provider merchant account
- [ ] Terms of Service drafted (Uzbek/Russian)
- [ ] Privacy Policy drafted
- [ ] Test mode disabled
- [ ] Legal consultation (optional but recommended ~$130)

---

## 🎓 LEGAL COMPLIANCE (UZBEKISTAN)

### Platform Classification
**Current framing**: "Advertising service" / "Directory" (safer than "transaction facilitator")
- Specialists share phone numbers directly with customers
- No transaction processing through platform
- Subscription = "premium listing" not "transaction facilitation"

### Data Protection Law
**Uzbekistan "Law on Personal Data" (2019)**:
- User consent required before collecting ID photos
- Privacy policy required
- Technical safeguards (encryption)
- Data retention limits (recommend 90 days max)
- User right to deletion

### Payment Processing
**Requirements to process payments**:
1. Business registration (Yakka tartibdagi tadbirkor - IE, or LLC)
2. TIN (STIR) - tax identification number
3. Merchant agreement with provider
4. Bank account

**Payment providers confirmed**:
- **Click (Uzcard)**: https://click.uz/business (~2-3% commission)
- **Payme**: https://payme.uz/business (~1-2% commission)
- **Uzum Bank**: https://uzum.uz/business (newer, competitive rates)

### Costs Before Launch
| Item | Cost (UZS) | Cost (USD) | Required? |
|------|-----------|-----------|-----------|
| Business registration | ~200,000 | ~$17 | Yes (for payments) |
| Lawyer consultation | ~1,500,000 | ~$130 | Recommended |
| Accountant (monthly) | ~500,000 | ~$43 | Yes (after revenue) |
| **Total startup** | ~1,800,000 | ~$155 | One-time |

**Note**: Can build/test everything WITHOUT these costs. Pay only when ready for real payments.

### Free Legal Resources
- **davlat.uz** - E-government portal
- **soliq.uz** - Tax Committee
- **Business Ombudsman** - Free consultations
- **University legal clinics** - TSUL, Westminster (free/cheap)

---

## 💻 TECHNICAL PATTERNS TO FOLLOW

### Database Operations
```python
# Always use async session factory
async with async_session_factory() as session:
    result = await some_service_function(session, param1, param2)
```

### Handlers
```python
from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

router = Router()

@router.message(F.text == "Button Text")
async def handler_name(message: Message, state: FSMContext) -> None:
    await state.set_state(SomeState.waiting_input)
    await message.answer("Response", reply_markup=some_keyboard())
```

### Service Layer
```python
async def create_something(
    session: AsyncSession,
    param1: type,
    param2: type,
) -> ModelType:
    obj = Model(param1=param1, param2=param2)
    session.add(obj)
    await session.commit()
    await session.refresh(obj)
    return obj
```

### File to Reference
- **Multi-step FSM flow**: `app/handlers/specialist.py`
- **Callback handling**: `app/handlers/rating.py`
- **Service patterns**: `app/services/matching_service.py`

---

## 📊 DATABASE SCHEMA

### Existing Tables
1. **specialists**: id, telegram_id (unique), full_name, profession, region, district, phone_number, created_at
2. **reviews**: id, specialist_id (FK), customer_telegram_id, rating (1-5), comment, created_at
3. **profile_views**: id, specialist_id (FK), viewer_telegram_id, viewed_at
4. **rating_snapshots**: id, specialist_id (FK), week_start, avg_rating, review_count, created_at
5. **portfolio_items**: id, specialist_id (FK), file_id, file_path, media_type, caption, created_at

### Tables to Add (Task #2)
6. **id_verifications**: id, specialist_id (FK), telegram_id, id_front_file_id, id_back_file_id, selfie_file_id, status, admin_notes, verified_at, created_at
7. **payments**: id, specialist_id (FK), telegram_id, amount, currency, payment_method, plan, transaction_id, provider_order_id, status, description, paid_at, created_at

### Fields to Add to Specialists (Task #2)
- `is_verified` (bool, default False)
- `verification_badge` (string, optional)
- `subscription_plan` (string, optional)
- `subscription_active` (bool, default False)
- `subscription_expires_at` (datetime, optional)

---

## 🤖 CUSTOM AGENTS CREATED

### 1. Security Audit Agent ("des")
**Location**: `.claude/agents/des.md`  
**Purpose**: Performs comprehensive vulnerability analysis  
**Usage**: Searches for hardcoded secrets, SQL injection, input validation issues

### 2. Remediation Agent ("fix")
**Location**: `.claude/agents/fix.md`  
**Purpose**: Reads audit reports and fixes vulnerabilities  
**Features**: Creates backups, applies fixes by priority, generates remediation reports

**Note**: These agents are now available globally in `~/.claude/agents/`

---

## 📝 RECENT SESSION SUMMARY

### What Was Accomplished
1. ✅ Created custom security agents (des, fix)
2. ✅ Ran complete security audit → 13 vulnerabilities identified
3. ✅ Fix agent created remediation plan (not executed)
4. ✅ Explored InProgress directory
5. ✅ Created detailed implementation plan with legal compliance
6. ✅ Created 9 implementation tasks (#2-#10)
7. ✅ Researched Uzbekistan legal requirements
8. ✅ Confirmed payment providers (Click, Payme, Uzum)

### What Was NOT Done
- ❌ Bot token NOT rotated
- ❌ Security fixes NOT applied
- ❌ InProgress features NOT integrated
- ❌ No database changes
- ❌ No handler/service code written

**Phase**: 100% planning/analysis, 0% implementation

---

## 🎬 HOW TO RESUME IN NEW CONVERSATION

### Step 1: Load Context
```
I'm resuming work on mutaxasis_kerak_bot. Please read PROJECT_CONTEXT.md 
to understand where we are, then let me know what you need clarification on.
```

### Step 2: Choose Priority
**Option A**: "Let's apply security fixes first - start with the CRITICAL token issue"  
**Option B**: "Let's integrate InProgress features - start with Task #2 (database models)"  
**Option C**: "Let me know what you recommend prioritizing"

### Step 3: Provide Updates
Tell the AI about any changes since last session:
- "I rotated the bot token, new token is in .env"
- "I registered the business, here's my TIN: ..."
- "I want to skip payments for now, just do verification"

### Key Files to Reference
- **This file**: `PROJECT_CONTEXT.md`
- **Implementation plan**: `.claude/plans/humming-honking-waterfall.md`
- **Security audit**: `SECURITY_AUDIT_REPORT_20260829.md`
- **InProgress code**: `InProgress/id_verification.py`, `InProgress/payment.py`

---

## ⚠️ IMPORTANT CONTEXT

### User Profile (Hojiakbar)
- Based in Uzbekistan
- Building bot for local market
- Budget conscious (lawyers cost money)
- Bot still in development (no users yet)
- No legal consultation yet
- Wants to build first, handle compliance before launch

### Design Decisions Made
- **Language**: Uzbek (Latin script) for all UI
- **Payment approach**: Start with ONE provider (Click recommended)
- **Subscription pricing**: 50k-100k UZS/month
- **Platform type**: Directory/advertising service (not transaction facilitator)
- **Data retention**: 90 days for ID verification photos
- **Test mode**: Build with test flags, enable real payments after legal setup

### Known Blockers
- Real payment processing requires business registration (~$155 total startup cost)
- Cannot legally launch payments without merchant agreement
- Lawyer consultation recommended but not affordable yet

---

## 🔍 HELPFUL COMMANDS

### Check Project Status
```bash
cd "C:\Users\Hojiakbar\Documents\mutaxasis_kerak_bot"
ls -la
python app/main.py  # Run bot
```

### Database
```bash
sqlite3 mutaxasis.db
.tables                    # List tables
.schema specialists        # View schema
SELECT * FROM specialists LIMIT 5;
```

### View Documentation
```bash
cat PROJECT_CONTEXT.md     # This file
cat SECURITY_AUDIT_REPORT_20260829.md
cat .claude/plans/humming-honking-waterfall.md
cat InProgress/README.md
```

---

## ✅ AI ASSISTANT CHECKLIST

Before starting work in a new conversation, verify:

- [ ] Read PROJECT_CONTEXT.md completely
- [ ] Understand this is an IN-DEVELOPMENT bot (not launched)
- [ ] Aware of CRITICAL security issue (exposed token)
- [ ] Know 2 features need integration (ID verification + payment)
- [ ] Understand legal compliance requirements for Uzbekistan
- [ ] Can access implementation plan (`.claude/plans/humming-honking-waterfall.md`)
- [ ] Know task list exists (Tasks #2-#10, all pending)
- [ ] Understand architectural patterns to follow
- [ ] Ready to ask user what to prioritize

**If all checked**: Ask user:
- "Have you rotated the bot token yet?"
- "What would you like to prioritize - security fixes or InProgress features?"
- "Any changes since last session?"

---

## 📚 ADDITIONAL RESOURCES

### Telegram Bot Development
- **aiogram docs**: https://docs.aiogram.dev/
- **Telegram Bot API**: https://core.telegram.org/bots/api

### Uzbekistan Legal
- **E-gov portal**: https://davlat.uz
- **Tax Committee**: https://soliq.uz
- **Business regulations**: https://regulation.gov.uz

### Payment Provider Docs
- **Click**: https://click.uz/business
- **Payme**: https://payme.uz/business
- **Uzum**: https://uzum.uz/business

---

## 🎯 SUCCESS CRITERIA

### Phase 1 Complete (Database)
- [ ] New tables created (id_verifications, payments)
- [ ] Specialist model extended with verification/subscription fields
- [ ] Bot starts without errors
- [ ] `sqlite3 mutaxasis.db .tables` shows new tables

### Phase 2-8 Complete (Implementation)
- [ ] All 9 tasks marked complete
- [ ] Verification flow works end-to-end
- [ ] Payment flow works end-to-end (test mode)
- [ ] No regressions in existing features

### Production Ready
- [ ] All security fixes applied
- [ ] Bot token rotated
- [ ] Business registered
- [ ] Payment provider merchant account active
- [ ] Legal documents (ToS, Privacy Policy)
- [ ] Test mode disabled
- [ ] Beta testing with 10-20 users

---

## 💬 QUICK REFERENCE

**Working Directory**: `C:\Users\Hojiakbar\Documents\mutaxasis_kerak_bot`  
**Bot Token File**: `.env` (⚠️ EXPOSED, needs rotation)  
**Database**: `mutaxasis.db` (SQLite)  
**Main Entry Point**: `app/main.py`  
**Task List**: 9 tasks (#2-#10), all pending  
**Implementation Plan**: `.claude/plans/humming-honking-waterfall.md`  
**Security Audit**: `SECURITY_AUDIT_REPORT_20260829.md`  

---

**END OF CONTEXT DOCUMENT**

_This file is your complete guide to resuming work. Read it fully before starting._

_Last updated: 2026-08-31_  
_Next session: Read this file → Ask user about token rotation → Choose priority → Start work_
