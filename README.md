# CyberPatrol Intelligence Hub

You are building a locally deployable Agentic AI web application called "CyberPatrol AI" for the Tamil Nadu Police Cyber Crime Wing (Track 2: Agentic AI for Cyber Patrolling & Digital Intelligence).



GOAL FOR PHASE 1:

Set up the complete project architecture, local database, configurable rules/settings engine, access control, and frontend shell.



TECH STACK:

- Backend: Python 3.11+, FastAPI, SQLAlchemy, SQLite (easily switchable to PostgreSQL via .env), Pydantic.

- Frontend: React + Vite (or Next.js) + Tailwind CSS + Lucide icons (clean, high-contrast dark/light SOC analyst dashboard).

- Storage: Local folder `./data/evidence/` (screenshots, QR images, HTML snapshots), `./data/exports/`, `./data/notices/`, `./data/templates/`.



REQUIREMENTS:

1. Folder Structure:

   - `backend/app/{api, models, schemas, services, agents, utils, config}`

   - `frontend/src/{pages, components, api, types}`

   - `config/` JSON/YAML files so Cyber Crime Wing officers can add/edit rules without changing code:

     - `fraud_categories.json` (all 21 website/fraud types: Phishing website, Fake website, Impersonation website, Fake government website, Fake banking/financial website, Fake investment/trading website, Fake loan website, Fake job/recruitment website, Fake e-commerce/shopping website, Fake customer-care/support website, Fake service-provider website, Fake social-media/login page, Malware/malicious download website, Scam/fraud landing page, Gambling/betting-related website, Illegal content website, Fraudulent payment website, Cryptocurrency/virtual-asset scam website, Other cyber-fraud website, Suspicious website – category undetermined, Benign/legitimate website)

     - `risk_scoring_rules.json` (configurable weights & thresholds for Domain, Content, Payment, and Intelligence Correlation red flags + Low/Medium/High/Critical thresholds)

     - `payment_indicators.json` (UPI, QR, bank transfer, IMPS/NEFT/RTGS, gateways, crypto, gift cards, and the 16 payment red flags with individual weights)

     - `blacklist_sources.json` (configurable local/authorized blacklist & threat-intel feeds with reliability/confidence scores)

2. Database Schema (SQLAlchemy models):

   - `users` (id, username, hashed_password using bcrypt, role: analyst/admin, created_at)

   - `audit_logs` (append-only: user_id, action, target_type, target_id, details, timestamp)

   - `ncrp_complaints` (id, complaint_id, source_file, crime_category, additional_info, suspect_details, ingested_at)

   - `cyber_indicators` (id, complaint_id, indicator_type, raw_value, normalized_value, extraction_method: regex/nlp/llm, confidence, status: New/Previously Reported/Blacklisted/Under Monitoring/Previously Actioned/Whitelisted or Benign)

   - `domains` (id, domain_name, registrar, registration_details, creation_date, expiry_date, domain_status, abuse_email, legal_email, dns_records_json, nameservers_json, mx_records_json, resolved_ip, hosting_provider, asn, cdn_proxy, ssl_info_json, historical_dns_json, first_seen, last_checked)

   - `blacklist_entries` (id, domain_or_indicator, source_name, reason_category, reliability_confidence, reported_at, previous_action, related_domains_json, status: Confirmed Blacklisted/Reported/Suspected/Not Found/Unknown)

   - `website_scans` (id, indicator_id, domain_id, input_url, final_url, redirect_chain_json, http_status, page_title, visible_text, html_metadata_json, detected_elements_json, screenshot_path, screenshot_sha256, failure_reason, scanned_at)

   - `payment_intel` (id, scan_id, payment_modes_json, payment_gateway, gateway_domain, beneficiary_visible, upi_ids_json, qr_image_path, anonymous_payment_indicator, suspicious_payment_indicator, illegal_gateway_indicator: Yes/No/Requires Verification, payment_red_flags_json, payment_risk_percentage, ai_explanation)

   - `risk_assessments` (id, domain_id, scan_id, domain_red_flags_json, content_red_flags_json, payment_red_flags_json, intel_red_flags_json, num_red_flags, num_applicable_criteria, weighted_risk_score, red_flag_percentage, risk_level: Low/Medium/High/Critical, ai_website_type, ai_fraud_type, ai_confidence, ai_reasons_json, human_verification: Pending/Confirmed/Rejected/Modified/Requires Further Examination/Benign-False Positive, verified_website_type, verified_fraud_type, verified_red_flags_json, reviewer_remarks, action_recommended: Monitor/Verify/Block/Notice/Other, verified_by, verified_at)

   - `monitoring_snapshots` & `monitoring_alerts` (tracks changes over time for IP, DNS, hosting, registrar, SSL, content, payment gateway, payment IDs, related domains, blacklist status, availability)

   - `notices` (id, risk_assessment_id, notice_type: Section 79(3)(b), template_used, docx_path, pdf_path, file_sha256, generated_by, generated_at)

3. API Endpoints:

   - Auth (`/api/auth/login`, `/api/auth/me`) with JWT + bcrypt password hashing.

   - Rules/Config CRUD (`/api/config/fraud-categories`, `/api/config/risk-rules`, `/api/config/payment-indicators`, `/api/config/blacklist-sources`).

   - Health check (`/api/health`) checking DB status and local Ollama reachability.

4. Seed Data:

   - Script `seed_db.py` creating default admin/analyst accounts, sample local blacklist entries, and previously reported fraudulent domains/UPI IDs for immediate correlation testing.

5. Frontend Shell:

   - Login page, Sidebar navigation: Dashboard, Ingest NCRP, Indicators & Correlation, Live Web/Domain Scan, Risk & Verification Queue, Infrastructure Graph, Notices & Exports, Periodic Monitoring, Config/Rules, Audit Logs.



Ensure local-first privacy, strict access control on evidence routes, and zero hardcoded fraud rules. Provide full working code and setup instructions.

This project was built with [Lovable](https://lovable.dev).

## Build with Lovable

Continue developing this project in the [Lovable editor](https://lovable.dev/projects/140d0619-71f1-4734-91e0-e529f14497ee).

- **Ship faster**: describe what you want to build and Lovable handles the code.
- **Stay in sync**: every change made in Lovable is committed straight to this repository.
- **Full ownership**: this code is yours. Push to `main` on GitHub and your changes sync back into Lovable, ready for your next prompt.

## Development

Prefer working locally? You need Node.js and npm — [install with nvm](https://github.com/nvm-sh/nvm#installing-and-updating).

```sh
git clone <this-repository-url>
cd <repository-name>
npm i
npm run dev
```
