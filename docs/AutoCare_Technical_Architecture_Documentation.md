# AutoCare — Technical Architecture, Dependencies & Deployment Documentation

---

## 1. Document Control

| Field | Value |
|-------|-------|
| **Project Name** | AutoCare — Mizenboshi QA Knowledge Assistant |
| **Document Name** | Technical Architecture, Dependencies & Deployment Documentation |
| **Version** | 1.0 |
| **Date** | 10 August 2026 |
| **Prepared By** | AutoCare Development Team |
| **Organization** | Maruti Suzuki India Limited — QA Division |
| **Document Status** | Submission Ready |

---

## 2. Technical Quick Reference

| Category | Technology / Component | Version | Purpose | Required |
|----------|----------------------|---------|---------|----------|
| Language | Python | 3.11+ | Backend API server | Yes |
| Web Framework | FastAPI | Latest | REST API framework | Yes |
| ASGI Server | Uvicorn | Latest | Production HTTP server | Yes |
| Database | Supabase (PostgreSQL) | Latest | Persistent data storage | Yes |
| AI Embeddings | FastEmbed (ONNX) | Latest | Semantic vector embeddings | Yes |
| AI Language Model | OpenAI API | gpt-5.6-sol | Grounded answer generation | Optional |
| PDF Processing | pypdf | Latest | Text extraction from PDFs | Yes |
| Data Validation | Pydantic | v2 | Request/response validation | Yes |
| Numerical | NumPy | Latest | Cosine similarity computation | Yes |
| Environment | python-dotenv | Latest | Environment variable loading | Yes |
| File Upload | python-multipart | Latest | Multipart form handling | Yes |
| DB Client | supabase-py | 2.31+ | Supabase Python SDK | Yes |
| Frontend | HTML / CSS / JS | N/A | Browser-based UI | Yes |
| Deployment | Vercel | N/A | Serverless hosting (optional) | No |

---

## 3. System Architecture

### 3.1 High-Level Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        UP["User Portal<br/>(index.html — 240KB)"]
        AP["Admin Portal<br/>(admin.html — 108KB)"]
        JS["Shared JS<br/>(script.js — 9KB)"]
        CSS["Shared CSS<br/>(style.css — 10KB)"]
    end

    subgraph "API Layer (FastAPI — main.py)"
        AUTH["Auth Module<br/>HMAC-SHA256 JWT"]
        ROUTES["33 REST Endpoints"]
        AI["AI Pipeline<br/>Query Processing"]
        DOCPROC["Document Processor<br/>pypdf"]
    end

    subgraph "Data Layer"
        SB["Supabase PostgreSQL<br/>8 Tables + RLS"]
        VEC["In-Memory Vectors<br/>FastEmbed ONNX"]
        FS["Local File Storage<br/>backend/uploads/"]
    end

    subgraph "External Services"
        OAI["OpenAI API<br/>gpt-5.6-sol"]
    end

    UP --> ROUTES
    AP --> ROUTES
    ROUTES --> AUTH
    ROUTES --> AI
    ROUTES --> DOCPROC
    ROUTES --> SB
    ROUTES --> FS
    AI --> VEC
    AI -.->|Optional| OAI
    DOCPROC --> FS
```

### 3.2 Component Description

| Component | File(s) | Description |
|-----------|---------|-------------|
| **User Portal** | `frontend/index.html` | Single-page application with 11 dashboard views, inline CSS/JS |
| **Admin Portal** | `frontend/admin.html` | Single-page application with 8 admin modules, inline CSS/JS |
| **Shared Styles** | `frontend/style.css` | Base CSS reset, typography, and reusable component styles |
| **Shared Scripts** | `frontend/script.js` | Common JavaScript utilities and API helper functions |
| **Backend API** | `backend/main.py` | Monolithic FastAPI application (1826 lines) containing all routes, auth, AI pipeline, and data I/O |
| **Supabase Client** | `backend/supabase_client.py` | Modular data-access layer for all Supabase PostgreSQL operations |
| **Schema** | `backend/schema.sql` | PostgreSQL DDL for all 8 tables, indexes, and RLS policies |
| **Migration Script** | `backend/migrate_to_supabase.py` | One-time data seeding script for migrating JSON data to Supabase |
| **Process Knowledge** | `backend/mizenboshi_process.json` | Static Mizen Boushi process reference data (read-only, not migrated) |

### 3.3 Data Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant FastAPI
    participant FastEmbed
    participant OpenAI
    participant Supabase

    User->>Frontend: Types question
    Frontend->>FastAPI: POST /chat/stream
    FastAPI->>FastEmbed: Compute query embedding
    FastAPI->>FastAPI: Cosine similarity search
    FastAPI->>Supabase: Load FAQs + Documents
    FastAPI->>OpenAI: Send evidence for grounding
    OpenAI-->>FastAPI: Streamed answer
    FastAPI-->>Frontend: NDJSON stream
    Frontend-->>User: Answer + citations
    FastAPI->>Supabase: Log to dashboard_activity
```

---

## 4. Technology Stack

### 4.1 Frontend

| Technology | Version | Purpose |
|-----------|---------|---------|
| HTML5 | N/A | Page structure and semantic markup |
| CSS3 | N/A | Styling with glassmorphism, gradients, animations |
| Vanilla JavaScript | ES2020+ | Application logic, API calls, DOM manipulation |
| Google Fonts (Inter) | N/A | Typography |
| Chart.js (CDN) | 4.x | Dashboard trend charts |

> **Note**: No frontend build tool, bundler, or JavaScript framework is used. The frontend is served as static files.

### 4.2 Backend

| Technology | Version | Purpose |
|-----------|---------|---------|
| Python | 3.11+ | Primary backend language |
| FastAPI | Latest | Async web framework for REST APIs |
| Uvicorn | Latest | ASGI server |
| Pydantic | v2 | Data validation and serialization |
| python-dotenv | Latest | Environment variable loading from `.env` |
| python-multipart | Latest | Multipart form data parsing (file uploads) |

### 4.3 Database

| Technology | Version | Purpose |
|-----------|---------|---------|
| Supabase | Latest | Hosted PostgreSQL database platform |
| supabase-py | 2.31+ | Python SDK for Supabase REST API |
| PostgreSQL | 15+ (Supabase-managed) | Relational database engine |

### 4.4 AI / ML

| Technology | Version | Purpose |
|-----------|---------|---------|
| FastEmbed | Latest | ONNX-optimized sentence embeddings |
| sentence-transformers/all-MiniLM-L6-v2 | ONNX | Embedding model (384-dimensional vectors) |
| OpenAI Python SDK | Latest | LLM API client |
| NumPy | Latest | Vector math (cosine similarity) |

### 4.5 Document Processing

| Technology | Version | Purpose |
|-----------|---------|---------|
| pypdf | Latest | PDF text extraction and page indexing |

### 4.6 Deployment

| Technology | Version | Purpose |
|-----------|---------|---------|
| Vercel | N/A | Serverless deployment (optional) |
| `vercel.json` | N/A | Route rewrites for Vercel Functions |

---

## 5. Software Dependencies

### 5.1 Python Dependencies

Source: `backend/requirements.txt` + `requirements.txt` (root)

| Dependency | Version | Layer | Purpose | Required |
|-----------|---------|-------|---------|----------|
| `fastapi` | Latest | Backend | Web framework for REST API | Yes |
| `uvicorn` | Latest | Backend | ASGI HTTP server | Yes |
| `fastembed` | Latest | AI | ONNX sentence embedding engine | Yes |
| `pydantic` | v2 | Backend | Data validation and serialization | Yes |
| `numpy` | Latest | AI | Numerical computation (cosine similarity) | Yes |
| `python-dotenv` | Latest | Config | Load environment variables from `.env` | Yes |
| `pypdf` | Latest | Backend | PDF text extraction | Yes |
| `python-multipart` | Latest | Backend | Multipart form data parsing | Yes |
| `openai` | Latest | AI | OpenAI API client | Optional |
| `supabase` | 2.31+ | Database | Supabase Python SDK | Yes |

### 5.2 Transitive Python Dependencies (installed automatically)

| Dependency | Source | Purpose |
|-----------|--------|---------|
| `postgrest` | supabase | PostgREST client for database queries |
| `realtime` | supabase | WebSocket client (not used) |
| `storage3` | supabase | Storage client (not used) |
| `supabase-auth` | supabase | Auth client (not used — custom auth) |
| `supabase-functions` | supabase | Edge functions client (not used) |
| `httpx` | supabase | HTTP client |
| `pyjwt` | supabase | JWT handling |
| `cryptography` | supabase | Cryptographic operations |
| `websockets` | supabase | WebSocket protocol |
| `yarl` | supabase | URL handling |

### 5.3 JavaScript / Node Dependencies

**None**. The frontend uses vanilla HTML/CSS/JS with no build tooling. Chart.js is loaded via CDN.

### 5.4 System-Level Dependencies

| Dependency | Purpose | Required |
|-----------|---------|----------|
| Python 3.11+ | Runtime | Yes |
| pip | Package installer | Yes |
| Git | Version control | Recommended |

### 5.5 External Services

| Service | Purpose | Required |
|---------|---------|----------|
| Supabase | PostgreSQL database hosting | Yes |
| OpenAI API | Grounded answer generation | Optional |

---

## 6. Supabase / Database Documentation

### 6.1 Supabase Overview

AutoCare uses **Supabase** as a hosted PostgreSQL database platform. All application data — users, FAQs, documents, escalation tickets, audit logs, admin settings, knowledge gaps, and dashboard analytics — is stored in Supabase tables.

The backend communicates with Supabase via the **supabase-py** SDK using the **service_role key**, which bypasses Row Level Security. No direct client-to-database communication occurs; all access is server-side through the FastAPI backend.

### 6.2 Database Technology

| Property | Value |
|----------|-------|
| Platform | Supabase |
| Engine | PostgreSQL 15+ |
| Access Method | REST API via supabase-py SDK |
| Authentication | Service Role Key (server-side only) |
| Security | Row Level Security (RLS) on all tables |
| Region | Configured at project creation |

### 6.3 Database Tables

#### Table 1: `users`

| Column | Data Type | Required | PK | Default | Description |
|--------|----------|----------|-----|---------|-------------|
| `id` | `text` | Yes | Yes | — | Unique user ID (format: `usr_xxxxxxxxxxxx`) |
| `username` | `text` | Yes | No | — | Login username (UNIQUE) |
| `name` | `text` | Yes | No | — | Display name |
| `role` | `text` | Yes | No | — | User role (QA Admin, QA, Engineering, Production, Parts Quality) |
| `department` | `text` | Yes | No | — | Department affiliation |
| `password_hash` | `text` | Yes | No | — | PBKDF2-HMAC-SHA256 hash with salt |
| `active` | `boolean` | No | No | `true` | Account active status |
| `created_at` | `timestamptz` | No | No | `now()` | Account creation timestamp |

---

#### Table 2: `faqs`

| Column | Data Type | Required | PK | Default | Description |
|--------|----------|----------|-----|---------|-------------|
| `id` | `text` | Yes | Yes | Auto-generated UUID | FAQ entry ID |
| `question` | `text` | Yes | No | — | Question text |
| `answer` | `text` | Yes | No | — | Answer text |
| `department` | `text` | No | No | `'QA'` | Department classification |
| `model` | `text` | No | No | `'All Models'` | Vehicle model scope |
| `team` | `text` | No | No | — | Team classification |
| `category` | `text` | No | No | — | Category tag |
| `status` | `text` | No | No | `'published'` | Publication status |
| `helpful` | `integer` | No | No | `0` | Positive feedback count |
| `unhelpful` | `integer` | No | No | `0` | Negative feedback count |
| `supporting_document_id` | `text` | No | No | — | Linked document ID |
| `source` | `text` | No | No | `'manual'` | Entry source (manual, auto-ingested) |
| `created_at` | `timestamptz` | No | No | `now()` | Creation timestamp |
| `reviewed_at` | `timestamptz` | No | No | — | Last review timestamp |

---

#### Table 3: `documents`

| Column | Data Type | Required | PK | Default | Description |
|--------|----------|----------|-----|---------|-------------|
| `id` | `text` | Yes | Yes | — | Document ID |
| `name` | `text` | Yes | No | — | Original filename |
| `model` | `text` | Yes | No | — | Vehicle model classification |
| `team` | `text` | Yes | No | — | Team assignment |
| `category` | `text` | Yes | No | — | Category tag |
| `content` | `text` | No | No | — | Concatenated extracted text |
| `pages` | `jsonb` | No | No | — | Per-page text array |
| `uploaded_at` | `timestamptz` | No | No | `now()` | Upload timestamp |
| `revision` | `text` | No | No | `'R1'` | Document revision |
| `approval_state` | `text` | No | No | `'Approved'` | Approval status |
| `approval_comment` | `text` | No | No | — | Admin comment on approval |
| `approved_by` | `text` | No | No | — | Approver username |
| `owner` | `text` | No | No | — | Document owner |
| `uploaded_by` | `text` | No | No | — | Uploader user ID |
| `uploaded_by_name` | `text` | No | No | — | Uploader display name |
| `last_reviewed` | `timestamptz` | No | No | — | Last review timestamp |
| `size` | `integer` | No | No | — | File size in bytes |
| `stored_name` | `text` | No | No | — | UUID filename in uploads/ |

---

#### Table 4: `escalations`

| Column | Data Type | Required | PK | Default | Description |
|--------|----------|----------|-----|---------|-------------|
| `id` | `text` | Yes | Yes | — | Ticket ID (format: `esc_xxxx`) |
| `name` | `text` | Yes | No | — | Reporter full name |
| `email` | `text` | Yes | No | — | Reporter email address |
| `phone` | `text` | No | No | `''` | Reporter phone (deprecated field) |
| `query` | `text` | Yes | No | — | Escalated query text |
| `department` | `text` | Yes | No | — | Department category |
| `status` | `text` | No | No | `'New'` | Ticket status (New, In Progress, Resolved) |
| `timestamp` | `timestamptz` | No | No | `now()` | Submission timestamp |

---

#### Table 5: `audit_log`

| Column | Data Type | Required | PK | Default | Description |
|--------|----------|----------|-----|---------|-------------|
| `id` | `text` | Yes | Yes | — | Audit entry ID |
| `timestamp` | `timestamptz` | No | No | `now()` | Action timestamp |
| `actor` | `text` | Yes | No | — | Username of actor |
| `role` | `text` | No | No | — | Role of actor |
| `action` | `text` | Yes | No | — | Action description |
| `target` | `text` | No | No | `''` | Target entity |
| `details` | `jsonb` | No | No | `'{}'` | Additional context |

**Index**: `idx_audit_log_timestamp` on `timestamp DESC`

---

#### Table 6: `admin_settings`

| Column | Data Type | Required | PK | Default | Description |
|--------|----------|----------|-----|---------|-------------|
| `id` | `integer` | Yes | Yes | `1` | Singleton constraint (`CHECK id = 1`) |
| `settings` | `jsonb` | Yes | No | — | Full settings JSON object |
| `updated_at` | `timestamptz` | No | No | `now()` | Last update timestamp |

**Singleton Pattern**: Only one row (id=1) is ever created. Contains the full admin settings object (models, teams, categories, policies).

**Settings JSON Structure**:
```json
{
  "models": ["Model 1", "Model 2", "Model 3", "Model 4"],
  "active_mizenboshi_models": ["Model 1", "Model 2", "Model 3"],
  "upcoming_mizenboshi_models": [
    {"model": "Model 4", "planned_start": "Q4 2026", "status": "Preparation"}
  ],
  "teams": ["Engineering Team 1", "Engineering Team 2", "Engineering Team 3", "Engineering Team 4"],
  "categories": ["New Parts Details", "Approval of Part Details", "Design Review of New Parts"],
  "engineering_upload_requires_qa_approval": true,
  "qa_upload_auto_approves": true,
  "retention_days": 730,
  "retain_superseded_revisions": true
}
```

---

#### Table 7: `knowledge_gaps`

| Column | Data Type | Required | PK | Default | Description |
|--------|----------|----------|-----|---------|-------------|
| `id` | `serial` | Yes | Yes | Auto-increment | Entry ID |
| `type` | `text` | Yes | No | — | Entry type (`unanswered` or `negative_feedback`) |
| `query` | `text` | Yes | No | — | User query text |
| `closest_match` | `text` | No | No | — | Best matching document/FAQ |
| `confidence` | `real` | No | No | — | Similarity confidence score |
| `matched_question` | `text` | No | No | — | Matched FAQ question text |
| `answer` | `text` | No | No | — | Answer given to user |
| `created_at` | `timestamptz` | No | No | `now()` | Entry timestamp |

**Index**: `idx_knowledge_gaps_created` on `created_at DESC`

---

#### Table 8: `dashboard_activity`

| Column | Data Type | Required | PK | Default | Description |
|--------|----------|----------|-----|---------|-------------|
| `id` | `serial` | Yes | Yes | Auto-increment | Activity ID |
| `query` | `text` | Yes | No | — | User query text |
| `document_grounded` | `boolean` | No | No | `false` | Whether answer was grounded in documents |
| `timestamp` | `timestamptz` | No | No | `now()` | Activity timestamp |

**Index**: `idx_dashboard_activity_ts` on `timestamp DESC`

---

### 6.4 Relationships

AutoCare uses a flat table design with no foreign key constraints. Relationships are maintained at the application level:

| Relationship | Type | Description |
|-------------|------|-------------|
| `faqs.supporting_document_id` → `documents.id` | Logical (not enforced) | Links FAQ to source document |
| `documents.uploaded_by` → `users.id` | Logical (not enforced) | Links document to uploader |
| `documents.approved_by` → `users.username` | Logical (not enforced) | Links document to approver |
| `audit_log.actor` → `users.username` | Logical (not enforced) | Links audit entry to actor |

### 6.5 Indexes

| Index Name | Table | Column(s) | Type |
|-----------|-------|-----------|------|
| `idx_audit_log_timestamp` | `audit_log` | `timestamp DESC` | B-tree |
| `idx_knowledge_gaps_created` | `knowledge_gaps` | `created_at DESC` | B-tree |
| `idx_dashboard_activity_ts` | `dashboard_activity` | `timestamp DESC` | B-tree |

### 6.6 Row Level Security (RLS)

RLS is enabled on **all 8 tables**. Since all database access is server-side via the service_role key (which bypasses RLS), these policies serve as a defense-in-depth measure against accidental direct client access.

| Table | Policy | Effect |
|-------|--------|--------|
| `users` | Deny anon + Deny authenticated | No client access |
| `faqs` | Deny anon | No anon access |
| `documents` | Deny anon | No anon access |
| `escalations` | Deny anon | No anon access |
| `audit_log` | Deny anon + Deny authenticated | No client access |
| `admin_settings` | Deny anon + Deny authenticated | No client access |
| `knowledge_gaps` | Deny anon | No anon access |
| `dashboard_activity` | Deny anon | No anon access |

### 6.7 Supabase Authentication

**Not used**. AutoCare implements custom authentication with HMAC-SHA256 signed tokens and PBKDF2 password hashing. Supabase Auth is not integrated.

### 6.8 Supabase Storage

**Not used**. PDF files are stored on the local filesystem in `backend/uploads/`. Supabase Storage buckets are not configured.

---

## 7. API Documentation

### 7.1 API Endpoint Summary

| # | Endpoint | Method | Auth | Purpose |
|---|----------|--------|------|---------|
| 1 | `/` | GET | None | Health check |
| 2 | `/api/auth/login` | POST | None | User login |
| 3 | `/api/auth/me` | GET | Bearer | Get current user info |
| 4 | `/api/config` | GET | view | Portal configuration |
| 5 | `/api/dashboard` | GET | view | Dashboard metrics |
| 6 | `/api/admin/users` | GET | admin | List all users |
| 7 | `/api/admin/users` | POST | admin | Create new user |
| 8 | `/api/admin/users/{id}` | PUT | admin | Update user |
| 9 | `/api/admin/settings` | GET | admin | Get admin settings |
| 10 | `/api/admin/settings` | PUT | configure | Update admin settings |
| 11 | `/api/admin/audit` | GET | admin | Get audit log |
| 12 | `/api/admin/documents/{id}/approval` | PUT | approve | Approve/reject document |
| 13 | `/faqs` | GET | view | Get FAQ list (legacy) |
| 14 | `/chat` | POST | view | Chat (non-streaming) |
| 15 | `/chat/stream` | POST | view | Chat (streaming) |
| 16 | `/api/qa` | POST | admin | Add FAQ pair |
| 17 | `/api/qa` | GET | view | List all FAQ pairs |
| 18 | `/api/qa` | DELETE | admin | Delete FAQ pair |
| 19 | `/api/documents` | GET | view | List documents |
| 20 | `/api/documents/{id}` | GET | view | Get document details |
| 21 | `/api/documents/{id}/download` | GET | view | Download PDF |
| 22 | `/api/documents/{id}/preview` | GET | view | Preview PDF |
| 23 | `/api/documents/upload` | POST | upload | Upload PDF document |
| 24 | `/api/documents/{id}` | DELETE | admin | Delete document |
| 25 | `/api/unanswered` | GET | admin | Get knowledge gaps |
| 26 | `/api/unanswered/remove` | POST | admin | Remove a gap entry |
| 27 | `/api/escalation` | POST | None | Submit escalation ticket |
| 28 | `/api/escalation` | GET | admin | List tickets |
| 29 | `/api/escalation` | PUT | admin | Update ticket status |
| 30 | `/api/escalation/{id}` | DELETE | admin | Delete ticket |
| 31 | `/api/verify` | GET | admin | Verify API key |
| 32 | `/api/upload-pdf` | POST | admin | PDF auto-ingestion |
| 33 | `/api/feedback` | POST | None | Submit feedback |

### 7.2 Key API Details

#### POST `/api/auth/login`

**Authentication**: None

**Request Body**:
```json
{
  "username": "qa_admin",
  "password": "QAAdmin123!"
}
```

**Response (200)**:
```json
{
  "token": "eyJzdWIiOiJ1c3JfYzFjOW...",
  "user": {
    "id": "usr_c1c9ccc985e6",
    "username": "qa_admin",
    "name": "QA Administrator",
    "role": "QA Admin",
    "department": "QA"
  }
}
```

**Error (401)**:
```json
{ "detail": "Invalid username or password." }
```

---

#### POST `/chat/stream`

**Authentication**: Bearer token (view permission)

**Request Body**:
```json
{
  "query": "What must QA verify before approving a new part?",
  "model": "All",
  "doc_id": null,
  "history": []
}
```

**Response**: NDJSON stream
```
{"type": "context", "sources": [...]}
{"type": "delta", "content": "QA must verify..."}
{"type": "delta", "content": " the latest drawing..."}
{"type": "done", "confidence": 0.87, "citations": [...]}
```

---

#### POST `/api/documents/upload`

**Authentication**: Bearer token (upload permission)

**Request**: Multipart form data
- `file`: PDF file (max 15MB)
- `model`: Vehicle model string
- `team`: Team string
- `category`: Category string

**Response (201)**:
```json
{
  "id": "doc_a1b2c3d4e5f6",
  "name": "NewPart_Spec.pdf",
  "pages_extracted": 12,
  "approval_state": "Pending QA Approval",
  "message": "Document uploaded successfully."
}
```

---

## 8. AI / ML / Knowledge Architecture

### 8.1 Overview

AutoCare implements a **Retrieval-Augmented Generation (RAG)** pipeline combining:
1. **Local semantic search** using FastEmbed vector embeddings
2. **Optional LLM grounding** using OpenAI for natural-language answer synthesis

### 8.2 Embedding Model

| Property | Value |
|----------|-------|
| Model | `sentence-transformers/all-MiniLM-L6-v2` |
| Runtime | ONNX (via FastEmbed) |
| Dimensions | 384 |
| Storage | In-memory (rebuilt on startup) |
| Max Batch | All FAQs + documents + process knowledge |

### 8.3 Knowledge Sources (3 pools)

| Pool | Source | Embedding Key | Size |
|------|--------|--------------|------|
| FAQ Knowledge | `faqs` table | `question + answer` | ~20 entries |
| Document Knowledge | `documents` table | `name + content` (per-page) | ~13 documents |
| Process Knowledge | `mizenboshi_process.json` | `topic + content` | ~15 entries |

### 8.4 Retrieval Pipeline

```mermaid
graph LR
    Q["User Query"] --> EXP["Query Expansion<br/>(if < 8 words)"]
    EXP --> EMB["FastEmbed<br/>Encode Query"]
    EMB --> COS["Cosine Similarity<br/>vs. All Pools"]
    COS --> RANK["Rank & Filter<br/>(threshold: 0.45)"]
    RANK --> TOP["Top 5 Evidence<br/>Items"]
    TOP --> LLM{"OpenAI<br/>Available?"}
    LLM -->|Yes| GEN["Grounded Answer<br/>Generation"]
    LLM -->|No| RAW["Return Best<br/>Evidence Directly"]
    GEN --> STREAM["NDJSON Stream"]
    RAW --> STREAM
```

### 8.5 Query Expansion

Short queries (fewer than 8 words) are expanded using recent conversation history to improve retrieval precision. The expansion prefixes the conversation context to the current query.

### 8.6 Confidence Scoring

- **Above 0.45**: Answer returned with citations
- **Below 0.45**: Fallback response — "I couldn't find a confident answer in the Mizenboshi QA knowledge base."
- **Below 0.45 (also logged)**: Entry created in `knowledge_gaps` table

### 8.7 OpenAI Grounding

| Property | Value |
|----------|-------|
| Model | `gpt-5.6-sol` (configurable via `OPENAI_MODEL` env var) |
| Reasoning Effort | `low` (configurable via `OPENAI_REASONING_EFFORT`) |
| Streaming | Yes (NDJSON) |
| System Prompt | Instructs model to answer only from provided evidence, cite sources, and decline if evidence is insufficient |
| Fallback | If OpenAI unavailable, returns raw evidence content |

### 8.8 Citation Format

Each response includes up to 3 citations with:
- Document name
- Page number (if per-page match)
- Model / Team / Category
- Relevance score
- Matching excerpt

---

## 9. Document Processing

### 9.1 Supported Formats

| Format | Support | Notes |
|--------|---------|-------|
| PDF | Yes | Primary supported format |
| DOCX, XLSX, etc. | No | Not currently supported |

### 9.2 Processing Pipeline

```mermaid
graph LR
    UP["PDF Upload"] --> VAL["Validation<br/>Type + Size"]
    VAL --> EXT["pypdf<br/>Page-by-Page<br/>Text Extraction"]
    EXT --> META["Metadata<br/>Model/Team/Category"]
    META --> STORE["Store to<br/>Supabase + uploads/"]
    STORE --> EMB["Recompute<br/>Vector Embeddings"]
    EMB --> IDX["Added to<br/>Search Index"]
```

### 9.3 Validation Rules

| Rule | Value |
|------|-------|
| File type | PDF only (`application/pdf`) |
| Max size | 15 MB |
| Text requirement | At least 1 page must contain readable text |
| Duplicate check | Filename + model + team checked |

### 9.4 Auto-Ingestion Pipeline (Admin)

The admin PDF auto-ingestion feature (`POST /api/upload-pdf`) extracts Q&A pairs from PDFs using:

1. **Pattern matching**: Lines containing `Question:` / `Answer:` tags
2. **Question-mark heuristics**: Sentences ending with `?` followed by non-question content
3. **Deduplication**: Skips Q&A pairs where the question already exists in the `faqs` table
4. **Immediate indexing**: New FAQ embeddings computed after ingestion

---

## 10. Authentication & Authorization

### 10.1 Authentication Mechanism

| Property | Value |
|----------|-------|
| Type | Custom HMAC-SHA256 signed tokens |
| Token Format | Base64-encoded JSON payload with HMAC signature |
| Signing Secret | `AUTH_SECRET` environment variable |
| Payload Fields | `sub` (user ID), `exp` (expiry), `role`, `department` |
| Token Expiry | 8 hours |
| Password Hash | PBKDF2-HMAC-SHA256, 180,000 iterations, random 128-bit salt |
| API Key Fallback | `API_KEY` env var accepted as admin bearer token |

### 10.2 User Roles

| Role | Description | Count |
|------|-------------|-------|
| `QA Admin` | Full system access, admin portal, user management | 1 (default) |
| `QA` | Document view + upload | 1 (default) |
| `Engineering` | Document view + upload | 1 (default) |
| `Production` | View only | 1 (default) |
| `Parts Quality` | View only | 1 (default) |

### 10.3 Permission Matrix

| Permission | QA Admin | QA | Engineering | Production | Parts Quality |
|-----------|----------|-----|-------------|------------|---------------|
| `view` | Yes | Yes | Yes | Yes | Yes |
| `upload` | Yes | Yes | Yes | No | No |
| `admin` | Yes | No | No | No | No |
| `approve` | Yes | No | No | No | No |
| `configure` | Yes | No | No | No | No |

### 10.4 Protected Routes

Every API endpoint except `/`, `/api/auth/login`, `/api/escalation` (POST), and `/api/feedback` (POST) requires a valid bearer token. Permission checks are enforced via FastAPI dependency injection (`require_permission()`).

---

## 11. Environment Variables & Configuration

| Variable | Purpose | Required | Example Format |
|----------|---------|----------|----------------|
| `SUPABASE_URL` | Supabase project URL | Yes | `https://xxxxx.supabase.co` |
| `SUPABASE_KEY` | Supabase service_role key | Yes | `sb_secret_xxxxx` |
| `API_KEY` | Admin API key fallback | No | `admin-secret-key` |
| `AUTH_SECRET` | Token signing secret | No | Defaults to `API_KEY` |
| `OPENAI_API_KEY` | OpenAI API key | No | `sk-xxxxx` |
| `OPENAI_MODEL` | OpenAI model name | No | `gpt-5.6-sol` |
| `OPENAI_REASONING_EFFORT` | Reasoning effort level | No | `low` |
| `PORT` | Backend server port | No | `8000` |
| `VERCEL` | Vercel deployment flag | No | Set automatically |
| `DEFAULT_QA_ADMIN_PASSWORD` | Initial admin password | No | `QAAdmin123!` |
| `DEFAULT_QA_PASSWORD` | Initial QA user password | No | `QAUpload123!` |
| `DEFAULT_ENGINEERING_PASSWORD` | Initial Engineering password | No | `Engineering123!` |
| `DEFAULT_PRODUCTION_PASSWORD` | Initial Production password | No | `Production123!` |
| `DEFAULT_PARTS_QUALITY_PASSWORD` | Initial Parts Quality password | No | `PartsQuality123!` |

### `.env.example`

```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=sb_secret_your-service-role-key-here
API_KEY=admin-secret-key
AUTH_SECRET=admin-secret-key
OPENAI_API_KEY=
OPENAI_MODEL=gpt-5.6-sol
OPENAI_REASONING_EFFORT=low
```

---

## 12. External Services & Integrations

| Service | Purpose | Authentication | Required | Data Exchanged |
|---------|---------|---------------|----------|----------------|
| Supabase | PostgreSQL database hosting | Service Role Key | Yes | All application data (CRUD) |
| OpenAI API | Grounded answer generation | API Key (Bearer) | No | Query text + evidence context → answer text |
| Hugging Face (via FastEmbed) | Model download (first-run only) | None | Yes (first run) | Downloads all-MiniLM-L6-v2 ONNX model |

---

## 13. Runtime Requirements

| Requirement | Value |
|------------|-------|
| Operating System | Windows, macOS, or Linux |
| Python | 3.11 or higher |
| Node.js | Not required |
| Package Manager | pip |
| Browser | Chrome 90+, Firefox 88+, Edge 90+, Safari 14+ |
| RAM | 2GB minimum (FastEmbed model loads into memory) |
| Disk | 500MB for dependencies + FastEmbed model cache |
| Network | HTTPS access to Supabase project URL |
| Ports | 8000 (backend API), 3000 (frontend static server) |

---

## 14. Deployment Guide

### 14.1 Prerequisites

- Python 3.11+ installed
- pip package manager
- Git (recommended)
- Supabase project created at [supabase.com](https://supabase.com)

### 14.2 Step-by-Step Setup

#### Step 1: Clone the Project
```bash
git clone <repository-url>
cd AutoCare
```

#### Step 2: Create Python Virtual Environment
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
```

#### Step 3: Install Dependencies
```bash
pip install -r backend/requirements.txt
pip install supabase
```

#### Step 4: Configure Environment Variables
```bash
cp .env.example .env
# Edit .env with your Supabase credentials and OpenAI key
```

#### Step 5: Create Supabase Tables
1. Open your Supabase project dashboard
2. Navigate to **SQL Editor**
3. Paste the contents of `backend/schema.sql`
4. Click **Run**

#### Step 6: Migrate Existing Data (Optional)
```bash
cd backend
python migrate_to_supabase.py
```

#### Step 7: Start the Backend
```bash
cd backend
python main.py
```
Backend starts on `http://localhost:8000`

#### Step 8: Start the Frontend
```bash
# From project root
python -m http.server 3000
```
Frontend available at `http://localhost:3000/frontend/index.html`

#### Step 9: Verify Health
```bash
curl http://localhost:8000/
# Expected: {"status": "ok", ...}
```

#### Step 10: Test Login
1. Open `http://localhost:3000/frontend/index.html`
2. Login with `qa_admin` / `QAAdmin123!`
3. Verify Dashboard loads with live metrics

---

## 15. Database Setup / Migration

### 15.1 Schema Creation

Run `backend/schema.sql` in the Supabase SQL Editor. This creates:
- 8 tables with all columns and constraints
- 3 performance indexes
- RLS policies on all tables

### 15.2 Data Seeding

Run `backend/migrate_to_supabase.py` to migrate existing JSON data:
- Reads all `*.json` files in `backend/`
- Parses `unanswered_queries.log` into `knowledge_gaps` table
- Uses `upsert` to prevent duplicates on re-run

### 15.3 Default Users

The system creates 5 default users on first startup if no users exist:

| Username | Role | Default Password |
|----------|------|-----------------|
| `qa_admin` | QA Admin | `QAAdmin123!` |
| `qa_user` | QA | `QAUpload123!` |
| `engineering_user` | Engineering | `Engineering123!` |
| `production_user` | Production | `Production123!` |
| `parts_quality_user` | Parts Quality | `PartsQuality123!` |

> [!WARNING]
> Change all default passwords immediately after deployment.

---

## 16. Security Requirements

| Category | Implementation |
|----------|---------------|
| **Secret Management** | `.env` file, excluded from version control via `.gitignore` |
| **API Key Protection** | Service role key used server-side only, never sent to frontend |
| **Authentication** | Custom HMAC-SHA256 signed tokens with 8-hour expiry |
| **Authorization** | 5-level permission system enforced at every endpoint |
| **RLS** | Row Level Security on all 8 Supabase tables |
| **Input Validation** | Pydantic models for all request bodies |
| **File Upload Security** | PDF-only validation, 15MB size limit, text content required |
| **Path Traversal** | `resolve()` + parent directory validation for file downloads |
| **CORS** | Configured in FastAPI middleware |
| **Logging** | All admin actions recorded in audit_log table |

---

## 17. Logging & Monitoring

### 17.1 Implemented Logging

| Log Type | Destination | Content |
|----------|------------|---------|
| Application logs | Console (stdout) | FastAPI request/response logs |
| Knowledge gap logs | `knowledge_gaps` table | Unanswered queries and negative feedback |
| Audit trail | `audit_log` table | All admin CRUD actions |
| Dashboard analytics | `dashboard_activity` table | Query counts and grounding ratios |

### 17.2 Recommended Future Monitoring

> Planned / Future Enhancement

- Centralized log aggregation (e.g., CloudWatch, Datadog)
- API response time monitoring
- Database query performance metrics
- Uptime health checks
- Alert thresholds for error rates

---

## 18. Backup & Recovery

### 18.1 Current Implementation

Supabase provides automatic daily backups on Pro plans and above. On the Free plan:

> Backups are not automatically configured. Manual export is required.

### 18.2 Recommended Production Configuration

> Planned / Future Enhancement

- Enable Supabase Point-in-Time Recovery (PITR)
- Schedule weekly database exports via `pg_dump`
- Backup `backend/uploads/` directory separately
- Store backups in S3-compatible storage
- Test recovery procedures quarterly

---

## 19. Project File Structure

```
AutoCare/
├── .env                          # Environment variables (gitignored)
├── .env.example                  # Environment variable template
├── .gitignore                    # Git exclusion rules
├── README.md                     # Project readme
├── requirements.txt              # Root Python dependencies
├── vercel.json                   # Vercel deployment configuration
│
├── backend/
│   ├── main.py                   # FastAPI backend (1826 lines, 33 endpoints)
│   ├── supabase_client.py        # Supabase data-access layer
│   ├── schema.sql                # PostgreSQL DDL (8 tables + RLS)
│   ├── migrate_to_supabase.py    # One-time JSON→Supabase migration
│   ├── requirements.txt          # Backend Python dependencies
│   ├── users.json                # User data (seed/fallback)
│   ├── faqs.json                 # FAQ data (seed/fallback)
│   ├── documents.json            # Document metadata (seed/fallback)
│   ├── escalations.json          # Escalation tickets (seed/fallback)
│   ├── audit_log.json            # Audit log (seed/fallback)
│   ├── admin_settings.json       # Admin settings (seed/fallback)
│   ├── dashboard_activity.json   # Dashboard analytics (seed/fallback)
│   ├── mizenboshi_process.json   # Static process knowledge (read-only)
│   ├── unanswered_queries.log    # Legacy knowledge gap log
│   └── uploads/                  # Uploaded PDF file storage
│
├── frontend/
│   ├── index.html                # User Portal (240KB, 11 pages)
│   ├── admin.html                # Admin Portal (108KB, 8 modules)
│   ├── script.js                 # Shared JavaScript utilities
│   └── style.css                 # Shared CSS styles
│
├── api/
│   └── index.py                  # Vercel serverless function entry point
│
├── kpi-docs/                     # KPI reference documentation
│
└── docs/                         # Project documentation
```

---

## 20. Testing & Validation

### 20.1 Verified

| Test | Status |
|------|--------|
| User login with all 5 roles | Verified |
| Dashboard loads with live metrics | Verified |
| AI Chat returns grounded answers | Verified |
| AI Chat streaming response | Verified |
| Source citations displayed | Verified |
| Feedback auto-retry flow | Verified |
| Support ticket escalation | Verified |
| FAQ accordion display | Verified |
| Document library grid | Verified |
| Document preview modal | Verified |
| Data Entry upload flow | Verified |
| Admin login and sidebar | Verified |
| Admin Knowledge Gap Analyzer | Verified |
| Admin FAQ CRUD | Verified |
| Admin Support Tickets | Verified |
| Admin PDF Auto-Ingestion | Verified |
| Admin Controls / Settings | Verified |

### 20.2 Not Yet Verified

| Test | Reason |
|------|--------|
| Supabase full integration end-to-end | Supabase client module created; full migration pending |
| Vercel production deployment | Local development environment only |
| Load testing | Not performed |
| Cross-browser compatibility | Tested in Chrome only |
| Mobile responsiveness | Desktop-first design |

---

## 21. Known Limitations

| # | Limitation | Impact | Mitigation |
|---|-----------|--------|------------|
| 1 | Monolithic backend | Single `main.py` file (1826 lines) | Modular refactoring recommended for maintainability |
| 2 | No automated tests | No unit/integration test suite | Manual testing performed; test suite recommended |
| 3 | In-memory embeddings | Lost on server restart, rebuilt from DB | Acceptable for current dataset size (~50 items) |
| 4 | PDF-only uploads | DOCX, XLSX not supported | Add python-docx / openpyxl if needed |
| 5 | No real-time updates | Polling-based data refresh | WebSocket integration available via Supabase Realtime |
| 6 | Local file storage | PDFs stored on server filesystem | Migrate to Supabase Storage for cloud deployments |
| 7 | Client-side workspace | Collections/saved answers in localStorage | Data lost if browser cleared; persist to DB if critical |
| 8 | Single admin role | Only QA Admin has admin access | Add role hierarchy if needed |
| 9 | No email notifications | Ticket escalation has no email alerts | Integrate SMTP or notification service |

---

## 22. Deployment / Onboarding Checklist

### Environment
- [ ] Python 3.11+ installed
- [ ] Virtual environment created
- [ ] All pip dependencies installed (`requirements.txt` + `supabase`)
- [ ] `.env` configured with all required variables

### Database
- [ ] Supabase project created
- [ ] `schema.sql` executed in SQL Editor (8 tables created)
- [ ] RLS policies verified (all tables secured)
- [ ] Seed data loaded via `migrate_to_supabase.py`
- [ ] Default user passwords changed

### Application
- [ ] Backend starts without errors (`python main.py`)
- [ ] Frontend accessible (`http://localhost:3000/frontend/index.html`)
- [ ] Admin portal accessible (`http://localhost:3000/frontend/admin.html`)
- [ ] All API endpoints responding (test: `GET /`)

### AI / External Services
- [ ] FastEmbed model downloads on first run (~100MB)
- [ ] OpenAI API key configured (optional — fallback to local retrieval)
- [ ] AI Chat returns answers with citations

### Security
- [ ] `.env` not committed to version control
- [ ] Default passwords changed for all 5 users
- [ ] Service role key not exposed in frontend
- [ ] HTTPS configured for production

### Final Validation
- [ ] Login as each role (QA Admin, QA, Engineering, Production, Parts Quality)
- [ ] Dashboard metrics display correctly
- [ ] AI Chat returns grounded answers
- [ ] Document upload and approval flow works
- [ ] Knowledge Gap Analyzer shows grouped feedback
- [ ] Support ticket creation and resolution works
- [ ] Admin settings persist after server restart

---

*End of Document 2 — AutoCare Technical Architecture, Dependencies & Deployment Documentation*
