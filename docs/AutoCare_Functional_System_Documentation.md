# MIZENBOSHI — QA KNOWLEDGE ASSISTANT
## Official Functional & System Documentation

**Project Name**: Mizenboshi — QA Knowledge Assistant  
**Document Version**: 2.0 (Submission Ready)  
**Release Date**: August 2026  
**Prepared For**: Maruti Suzuki India Limited — QA Division  
**Document Status**: Final Specification  

---

## 1. SYSTEM OVERVIEW & ARCHITECTURE

Mizenboshi is a specialized Quality Assurance (QA) knowledge assistant designed for Maruti Suzuki India Limited. The system provides real-time document search, AI-grounded retrieval-augmented generation (RAG), personal workspace management, support ticket escalation, and administrative governance.

### 1.1 Technical Stack
* **Frontend**: HTML5, Vanilla JavaScript (ES6+), Vanilla CSS3 (Custom CSS design system supporting Light, Tinted/Dark, and System theme modes).
* **Backend**: FastAPI (Python 3.10+), PBKDF2 password security, custom JWT authorization.
* **Storage & Database**: Local JSON persistence (`backend/data/`) with full Supabase PostgreSQL adapter migration support (`documents`, `qa_pairs`, `tickets`, `unanswered_queries`, `audit_logs`, `users`, `admin_settings`). Client storage relies on browser `localStorage` and `sessionStorage`.
* **AI & Search Engine**: FastEmbed vector embeddings (`BAAI/bge-small-en-v1.5`) with cosine similarity search and OpenAI `gpt-4o` grounding fallback. Minimum confidence threshold: **0.45**.

---

## 2. COMPREHENSIVE FUNCTIONAL SPECIFICATIONS

### MODULE 1: GLOBAL SYSTEM SHELL & THEME CONTROL
* **Sidebar Label**: System Layout (`.shell`)
* **Purpose**: Core application navigation frame, global theme management, and user role identification.
* **UI Controls & Inputs**:
  * **Theme Choice Radio Group**: `Light`, `Tinted` (Dark), `System`.
  * **Sidebar Collapse Handler**: Clickable menu toggle.
  * **Admin Portal Link**: Opens `admin.html` in a new tab.
  * **Breadcrumbs**: Quick-jump navigation links (`data-crumb-page`).
* **Outputs**: Dynamic CSS theme application, responsive layout adjustments.
* **Storage**: `localStorage.getItem("mizenboshi_theme")`

---

### MODULE 2: DASHBOARD & LIVE ACTIVITY MONITORING
* **Sidebar Label**: **Dashboard** (`data-page="dashboard"`)
* **Purpose**: Real-time operational overview of QA knowledge assets, pending approvals, overdue items, and pipeline processing status.
* **Widgets & Interactive Elements**:
  1. **Live Activity**: Metrics grid showing document count, FAQ items, unanswered queries, and overdue actions.
  2. **Mizenboshi Pipeline**: 3-stage status tracker across active vehicle models.
  3. **QA Work Queue**: Two columns listing **Pending Approvals** and **Overdue Actions**.
  4. **Continue Working**: Direct access to re-open recently viewed PDF documents.
  5. **Recently Added Files**: List of 4 latest approved documents with a header button `+ More Documents →` navigating to the Documents tab.
  6. **Drag-and-Drop Rearranger**: All widgets support `draggable="true"` with a drag handle `⠿` and a `Reset layout` button.
* **API Call**: `GET /api/dashboard`
* **Storage**: `localStorage.getItem("mizenboshi_dashboard_order")`

---

### MODULE 3: MY WORKSPACE (PERSONALIZATION PORTAL)
* **Sidebar Label**: **My Workspace** (`data-page="workspace"`)
* **Purpose**: Personal hub for saved documents, customized collections, followed scopes, and unfinished chat conversations.
* **The 6 Personalization Sections**:
  1. **Resume QA Work**: Restores draft chat questions stored in `mizenboshi_chat_draft`.
  2. **Followed Scopes**: Subscribed vehicle models, engineering teams, or categories (`mizenboshi_followed_scopes`).
  3. **Collections**: User-defined document folders (`mizenboshi_collections`).
  4. **Saved Documents**: Bookmarked PDF references (`mizenboshi_saved_documents`).
  5. **Recently Viewed**: History of last 6 viewed PDFs (`mizenboshi_recent_documents`).
  6. **Saved Answers**: Useful AI chat responses saved by the user (`saved_qa_answers`).

---

### MODULE 4: AI CHAT ASSISTANT & RAG ENGINE
* **Sidebar Label**: **AI Chat** (`data-page="chat"`)
* **Purpose**: Grounded conversational AI assistant trained on Maruti Suzuki QA standards and documentation.
* **UI Controls & Filtering**:
  * **Scope Bar**: Model Select (`#chatModelScope`), Document Select (`#chatDocumentScope`), Clear Scope (`#clearChatScope`), and Scope Status indicator.
  * **Quick-Start Cards**: 5 starter cards for timeline, QA approvals, review docs, KPI targets, and department contacts.
  * **Quick-Chips**: Pre-set question chips below chat window for fast department suggestions.
  * **New Chat Modal**: Confirmation modal to clear current conversation history.
* **Workflow & Fallback Logic**:
  * Calls `POST /chat` with query, history, model, and document ID.
  * If confidence score is $< 0.45$, returns official fallback notice and logs query to `unanswered_queries`.
  * **Auto-Retry**: First `Thumbs Down` downvote automatically re-sends the question (`_pendingRetryFlag = true`).
  * **Support Escalation**: Second `Thumbs Down` downvote on a retry answer reveals the `Raise a ticket` button.
* **In-Chat Escalation Form**:
  * Fields: Department selector (`Service & Maintenance`, `Insurance & Claims`, `Spare Parts`, `Roadside Assistance`, `General Inquiry`), Full Name, Email Address.
  * Submit Action: Calls `POST /api/escalation`.

---

### MODULE 5: FAQS & KNOWLEDGE EXPLORER
* **Sidebar Label**: **FAQs** (`data-page="faqs"`)
* **Purpose**: Searchable repository of verified QA standards, operational rules, and common questions.
* **Interactive Elements**: Search filter input (`#faqSearchInput`), category filter chips, expandable accordion items, `Helpful` rating button, and `Ask AI about this` action button.
* **API Call**: `GET /faqs` or `GET /api/qa`.

---

### MODULE 6: GLOBAL DOCUMENT SEARCH
* **Sidebar Label**: **Search** (`data-page="search"`)
* **Purpose**: Full-text and keyword search engine across all approved QA documents and FAQ items.
* **UI Features**: Search query input, real-time keyword highlighting, scope metadata tags, and direct document preview links.

---

### MODULE 7: APPROVED DOCUMENTS LIBRARY
* **Sidebar Label**: **Documents** (`data-page="documents"`)
* **Purpose**: Centralized library for browsing, previewing, bookmarking, and downloading approved QA documentation.
* **UI Features**: Model selector (`#modelSelect`), Team selector, Category selector, Grid/List view toggle (`mizenboshi_document_view`), document cards, PDF preview modal (`#docPreviewModal`), and PDF file download action.
* **API Calls**: `GET /api/documents`, `GET /api/documents/{id}/preview`, `GET /api/documents/{id}/download`.

---

### MODULE 8: ESCALATION DEPARTMENTS DIRECTORY
* **Sidebar Label**: **Departments** (`data-page="departments"`)
* **Purpose**: Directory of internal support departments responsible for handling escalated user tickets.
* **The 5 Support Escalation Departments**:
  1. **Service & Maintenance** (Bookings, warranty, periodic service)
  2. **Insurance & Claims** (Claim documentation, disputes)
  3. **Spare Parts** (Order tracking, availability)
  4. **Roadside Assistance** (Breakdown, emergency support)
  5. **General Inquiry** (Showrooms, Suzuki Connect, hybrid tech)
* **Click Trigger**: Clicking a department row toggles an expandable panel displaying active open tickets assigned to that department.

---

### MODULE 9: CHATBOT DEPLOYMENT PROJECTS MATRIX
* **Sidebar Label**: **Projects** (`data-page="projects"`)
* **Purpose**: Information portal tracking ongoing chatbot deployment integrations across organization touchpoints.
* **The 3 Deployment Projects**:
  1. **Website Widget** (80% complete)
  2. **WhatsApp Integration** (35% complete)
  3. **Manual Ingestion** (Active PDF ingestion pipeline)

---

### MODULE 10: DATA ENTRY & DOCUMENT UPLOAD
* **Sidebar Label**: **Data Entry** (`data-page="data-entry"`)
* **Access Control**: Role-restricted (`admin` or `upload_only`).
* **Upload Form**: Accepts Document Title, Vehicle Model, Engineering Team, Category, and binary `.pdf` file.
* **API Call**: `POST /api/documents/upload` or `POST /api/upload-pdf`.

---

### MODULE 11: KPI DOCUMENTATION HANDBOOK
* **Sidebar Label**: **KPI Documentation** (`data-page="kpi"`)
* **Purpose**: Official reference handbook detailing determination rules, calculation formulas, and SLA thresholds for all dashboard KPIs.

---

### MODULE 12: LEGAL & POLICIES FRAMEWORK
* **Sidebar Label**: **Legal & Policies** (`data-page="legal"`)
* **Purpose**: Organizational policies governing data security, confidentiality classifications, AI usage guidelines, and data retention rules.

---

### MODULE 13: ADMIN PORTAL (`admin.html`)
* **Access Control**: Secured by login overlay calling `POST /api/auth/login`. Token stored in `sessionStorage("mizenboshi_portal_token")`.
* **Management Tabs**:
  1. **Dashboard**: System status, server health, active metrics.
  2. **PDF Auto-Ingestion**: Admin PDF upload and vector index re-building.
  3. **Support Tickets**: Ticket management desk (`GET /api/escalation`, `PUT /api/escalation`, `DELETE /api/escalation/{id}`).
  4. **FAQ Knowledge Base**: Add/Delete QA pairs (`POST /api/qa`, `DELETE /api/qa`).
  5. **Knowledge Gaps**: View unanswered user queries ($< 0.45$ score), turn query into FAQ (`POST /api/qa`), and resolve gap (`POST /api/unanswered/remove`).
  6. **Admin Controls & Audit Logs**: System configuration settings and security audit logs (`GET /api/admin/audit`).
