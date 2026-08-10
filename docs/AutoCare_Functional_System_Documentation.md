# AutoCare — Functional & System Documentation

---

## Document Control

| Field | Value |
|-------|-------|
| **Project Name** | AutoCare — Mizenboshi QA Knowledge Assistant |
| **Document Name** | Functional & System Documentation |
| **Version** | 1.0 |
| **Date** | 10 August 2026 |
| **Prepared By** | AutoCare Development Team |
| **Organization** | Maruti Suzuki India Limited — QA Division |
| **Document Status** | Submission Ready |

---

## Table of Contents

1. [Introduction](#1-introduction)
   - 1.1 Project Overview
   - 1.2 Purpose
   - 1.3 Scope
   - 1.4 Intended Users
   - 1.5 System Objectives
2. [System Overview](#2-system-overview)
   - 2.1 System Components
   - 2.2 Architecture Diagram
   - 2.3 Data Flow Summary
3. [Portal Overview](#3-portal-overview)
   - 3.1 User Portal (Mizenboshi Portal)
   - 3.2 Admin Portal (QAND Admin Dashboard)
   - 3.3 Access Control Matrix
4. [User Portal — Dashboard Index](#4-user-portal--dashboard-index)
5. [User Portal — Dashboard Documentation](#5-user-portal--dashboard-documentation)
   - 5.1 Dashboard
   - 5.2 My Workspace
   - 5.3 AI Chat
   - 5.4 FAQs
   - 5.5 Search
   - 5.6 Documents
   - 5.7 Departments
   - 5.8 Projects
   - 5.9 Data Entry
   - 5.10 KPI Documentation
   - 5.11 Legal & Policies
6. [Admin Portal — Module Index](#6-admin-portal--module-index)
7. [Admin Portal — Module Documentation](#7-admin-portal--module-documentation)
   - 7.1 Admin Dashboard
   - 7.2 PDF Auto-Ingestion
   - 7.3 Support Tickets
   - 7.4 FAQ Knowledge Base
   - 7.5 Knowledge Gaps
   - 7.6 Admin Controls
   - 7.7 KPI Documentation (Admin Link)
   - 7.8 Legal & Policies (Admin Link)
8. [Cross-Portal Workflows](#8-cross-portal-workflows)
9. [Error Handling](#9-error-handling)
10. [Security & Access Overview](#10-security--access-overview)
11. [Functional Summary](#11-functional-summary)

---

## 1. Introduction

### 1.1 Project Overview

AutoCare, internally designated the **Mizenboshi QA Knowledge Assistant**, is an AI-powered knowledge management and quality assurance platform developed for the **Maruti Suzuki QA Division**. The system supports the Mizen Boushi (preventive quality) methodology used across vehicle development programmes by providing centralized document management, AI-grounded question answering, FAQ knowledge bases, support ticket escalation, and administrative oversight tools.

The platform consists of two web portals — a **User Portal** for QA, Engineering, Production, and Parts Quality teams, and an **Admin Portal** for QA Administrators — backed by a Python FastAPI server, Supabase PostgreSQL database, and an AI retrieval pipeline using semantic embeddings and OpenAI language models.

### 1.2 Purpose

AutoCare addresses the following problems within the Maruti Suzuki QA workflow:

1. **Fragmented knowledge** — QA procedures, part approval checklists, and design review records are scattered across files and departments. AutoCare centralizes approved documents into a single searchable library.
2. **Repetitive queries** — Team members repeatedly ask the same procedural questions. AutoCare provides instant AI-grounded answers with source citations.
3. **Lack of feedback visibility** — When AI answers are unhelpful, there is no mechanism to identify knowledge gaps. AutoCare captures negative feedback and surfaces unanswered queries for admin resolution.
4. **Manual document routing** — Engineering document uploads require QA approval before publication. AutoCare automates this workflow with configurable approval policies.

### 1.3 Scope

The current implementation covers:

- User authentication and role-based access control (5 roles)
- AI chat with semantic search, document grounding, and OpenAI integration
- Centralized PDF document library with upload, classification, approval, preview, and download
- FAQ knowledge base with CRUD management
- Support ticket escalation from AI chat
- Knowledge gap analysis from negative feedback logs
- Administrative controls for publication policies and user management
- Dashboard analytics with live metrics and trend visualization
- KPI documentation handbook
- Legal and policy reference pages

### 1.4 Intended Users

| User Type | Role | Portal Access |
|-----------|------|---------------|
| QA Administrator | `QA Admin` | User Portal + Admin Portal |
| QA Team Member | `QA` | User Portal |
| Engineering Contributor | `Engineering` | User Portal |
| Production Reviewer | `Production` | User Portal |
| Parts Quality Reviewer | `Parts Quality` | User Portal |

### 1.5 System Objectives

1. Provide instant, AI-grounded answers to QA procedural queries
2. Centralize approved QA documents into a searchable, categorized library
3. Enable configurable document approval workflows between Engineering and QA
4. Capture and surface knowledge gaps from user feedback
5. Provide administrative oversight of system usage, support tickets, and content quality
6. Support the Mizen Boushi preventive quality methodology across vehicle models

---

## 2. System Overview

### 2.1 System Components

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **User Portal** | HTML / CSS / JavaScript | Public-facing portal for QA, Engineering, Production, and Parts Quality teams |
| **Admin Portal** | HTML / CSS / JavaScript | Administrative dashboard for QA Administrators |
| **Backend API** | Python / FastAPI | REST API server handling authentication, data access, AI retrieval, and document processing |
| **Database** | Supabase (PostgreSQL) | Persistent storage for users, FAQs, documents, tickets, audit logs, settings, and analytics |
| **AI Embedding Engine** | FastEmbed (all-MiniLM-L6-v2 ONNX) | Semantic vector embeddings for FAQ and document search |
| **AI Language Model** | OpenAI (gpt-5.6-sol) | Grounded answer generation from retrieved evidence |
| **PDF Processor** | pypdf | Text extraction and page-level indexing from uploaded PDFs |
| **File Storage** | Local filesystem (`backend/uploads/`) | Binary storage for uploaded PDF files |

### 2.2 Architecture Diagram

```mermaid
graph TB
    subgraph "Frontend"
        UP["User Portal<br/>(index.html)"]
        AP["Admin Portal<br/>(admin.html)"]
    end

    subgraph "Backend (FastAPI)"
        AUTH["Authentication<br/>JWT + PBKDF2"]
        API["REST API<br/>28 Endpoints"]
        AI["AI Pipeline<br/>Embeddings + OpenAI"]
        PDF["PDF Processor<br/>pypdf"]
    end

    subgraph "Data Layer"
        SB["Supabase<br/>PostgreSQL<br/>8 Tables"]
        FS["Local File Storage<br/>uploads/"]
        VEC["In-Memory Vectors<br/>FastEmbed"]
    end

    UP -->|HTTP/REST| API
    AP -->|HTTP/REST| API
    API --> AUTH
    API --> AI
    API --> PDF
    API --> SB
    API --> FS
    AI --> VEC
    AI -->|Optional| OAI["OpenAI API"]
    PDF --> FS
```

### 2.3 Data Flow Summary

1. **User authenticates** — Backend validates credentials against `users` table — Issues signed JWT token
2. **User asks question** — Backend retrieves evidence via vector similarity search — OpenAI generates grounded answer — Response with citations returned
3. **User provides negative feedback** — Entry logged to `knowledge_gaps` table — Visible in Admin Knowledge Gap Analyzer
4. **Engineering uploads document** — pypdf extracts text — Document classified — Pending QA approval if policy requires — Published to library after approval
5. **Admin adds FAQ** — Inserted into `faqs` table — Vector embeddings recomputed — Immediately searchable in AI Chat

---

## 3. Portal Overview

### 3.1 User Portal (Mizenboshi Portal)

The User Portal is the primary interface for all authenticated users. It provides access to the AI chat, document library, FAQ search, workspace management, and reference documentation. All 5 roles can access the User Portal with varying permissions.

**URL**: `http://[host]:3000/frontend/index.html`

### 3.2 Admin Portal (QAND Admin Dashboard)

The Admin Portal is restricted to users with the `QA Admin` role. It provides document ingestion, support ticket management, FAQ CRUD, knowledge gap analysis, user management, and publication policy configuration.

**URL**: `http://[host]:3000/frontend/admin.html`

### 3.3 Access Control Matrix

| Capability | QA Admin | QA | Engineering | Production | Parts Quality |
|-----------|----------|-----|-------------|------------|---------------|
| View documents | Yes | Yes | Yes | Yes | Yes |
| AI Chat | Yes | Yes | Yes | Yes | Yes |
| FAQ search | Yes | Yes | Yes | Yes | Yes |
| Upload documents | Yes | Yes | Yes | No | No |
| Admin portal | Yes | No | No | No | No |
| Approve documents | Yes | No | No | No | No |
| Manage users | Yes | No | No | No | No |
| Manage FAQs | Yes | No | No | No | No |
| Configure policies | Yes | No | No | No | No |

---

## 4. User Portal — Dashboard Index

| S. No. | Dashboard / Page | Purpose | Access |
|--------|-----------------|---------|--------|
| 1 | Dashboard | Live QA metrics, pending approvals, recent documents, and trend charts | All authenticated users |
| 2 | My Workspace | Personal collections, saved documents, saved QA answers, and viewing history | All authenticated users |
| 3 | AI Chat | AI-powered Q&A with document grounding, citations, streaming responses, and feedback | All authenticated users |
| 4 | FAQs | Searchable accordion FAQ list grouped by department | All authenticated users |
| 5 | Search | Full-text and semantic keyword search across all approved documents | All authenticated users |
| 6 | Documents | Master document library with filtering, preview, and download | All authenticated users |
| 7 | Departments | Department overview cards with document contribution counts | All authenticated users |
| 8 | Projects | Vehicle model project cards with change status and document counts | All authenticated users |
| 9 | Data Entry | PDF document upload with model/team/category classification | QA Admin, QA, Engineering |
| 10 | KPI Documentation | KPI Handbook with metric definitions and calculation guidelines | All authenticated users |
| 11 | Legal & Policies | Terms of Service, Privacy Policy, AI Notice, and Cookie/Storage policies | All authenticated users |

---

## 5. User Portal — Dashboard Documentation

### 5.1 Dashboard

#### Feature Index

| Feature No. | Feature Name | Purpose |
|-------------|-------------|---------|
| 5.1.1 | QA Work Queue | Shows pending approvals and overdue action counts |
| 5.1.2 | Continue Working | Shows recently viewed documents for quick return |
| 5.1.3 | Recently Added Files | Displays 4 latest documents with overflow navigation |
| 5.1.4 | Mizenboshi Pipeline Status | Shows active model progress and documents under QA review |
| 5.1.5 | Query Trend Chart | 7-day trend of queries and document-grounded answers |

---

#### 5.1.1 — QA Work Queue

**Purpose**: Provides an at-a-glance summary of items requiring attention.

**User Access**: All authenticated users.

**Input**: None — automatically populated on page load.

**Processing**: Backend API `/api/dashboard` aggregates pending FAQ approvals and support tickets older than 48 hours.

**Output**: Two metric cards — `Pending approvals` (count) and `Overdue actions` (count).

**User Workflow**: Navigate to Dashboard — view counts — click to see details.

**Effect on Other Pages**: Clicking pending approvals navigates to the relevant approval interface.

**Data Involved**: `faqs` table (pending status), `escalations` table (open tickets).

**Error Handling**: If the API fails, a toast notification appears with a retry option.

> **Figure 5.1.1 — QA Work Queue Widget**

---

#### 5.1.2 — Continue Working

**Purpose**: Allows users to quickly return to recently previewed documents.

**User Access**: All authenticated users.

**Input**: None — populated from browser `localStorage` recently-viewed document IDs.

**Processing**: Reads document preview history stored client-side and renders document cards.

**Output**: List of recently viewed document cards with preview buttons.

**User Workflow**: View any document — it appears in Continue Working — click to re-open preview.

**Effect on Other Pages**: No direct impact on other pages/modules.

**Data Involved**: Client-side `localStorage` only.

**Error Handling**: If no documents have been previewed, displays placeholder message.

> **Figure 5.1.2 — Continue Working Widget**

---

#### 5.1.3 — Recently Added Files

**Purpose**: Shows the 4 most recently uploaded documents with a link to view all remaining documents.

**User Access**: All authenticated users.

**Input**: None — automatically populated.

**Processing**: Backend returns full document list; frontend sorts by `uploaded_at` descending, displays top 4, and calculates remaining count.

**Output**: 4 document cards with name, size, upload date, and "Preview document" link. Below the cards, a `+ X more documents available in the library` banner with `View all documents` link. The widget header contains a `+ More Documents` button.

**User Workflow**: Dashboard — view recent files — click `+ More Documents` or `View all documents` to navigate to full Documents page.

**Effect on Other Pages**: Clicking the overflow banner or header button navigates to the Documents page.

**Data Involved**: `documents` table (approved documents).

**Error Handling**: If no documents exist, displays "No files are available yet."

> **Figure 5.1.3 — Recently Added Files with Overflow Banner**

---

#### 5.1.4 — Mizenboshi Pipeline Status

**Purpose**: Displays active vehicle model development progress and documents under QA review.

**User Access**: All authenticated users (document-under-QA details visible only to roles with upload permission).

**Input**: None — automatically populated.

**Processing**: Backend calculates per-model document counts, approval ratios, and progress percentages.

**Output**: Progress bars for each active model (Model 1, Model 2, Model 3), documents under QA review list, and upcoming model cards.

**User Workflow**: Dashboard — scroll to Pipeline Status — review model progress.

**Effect on Other Pages**: No direct impact on other pages/modules.

**Data Involved**: `documents` table, `admin_settings` table (active/upcoming models).

> **Figure 5.1.4 — Mizenboshi Pipeline Status**

---

#### 5.1.5 — Query Trend Chart

**Purpose**: Visualizes the 7-day trend of AI Chat queries and document-grounded answer ratios.

**User Access**: All authenticated users.

**Input**: None — automatically populated.

**Processing**: Backend aggregates `dashboard_activity` entries by day for the past 7 days.

**Output**: Bar/line chart showing daily query count and document-grounded query count.

**User Workflow**: Dashboard — scroll to trend chart — review query patterns.

**Effect on Other Pages**: No direct impact on other pages/modules.

**Data Involved**: `dashboard_activity` table.

> **Figure 5.1.5 — 7-Day Query Trend Chart**

---

### 5.2 My Workspace

#### Feature Index

| Feature No. | Feature Name | Purpose |
|-------------|-------------|---------|
| 5.2.1 | Collections | User-created document groupings |
| 5.2.2 | Saved QA Answers | Bookmarked AI Chat answers |
| 5.2.3 | Followed Scopes | Subscribed model/team/category filters |

---

#### 5.2.1 — Collections

**Purpose**: Allows users to create personal document collections for organizing related files.

**User Access**: All authenticated users.

**Input**: Collection name via "New Collection" modal.

**Processing**: Collection metadata stored in browser `localStorage`. Documents can be added to collections from document cards.

**Output**: List of named collections with document counts and "Remove" action button.

**User Workflow**: My Workspace — click "New" — enter collection name — click "Create" — collection appears in list.

**Effect on Other Pages**: Collections persist across sessions via `localStorage`. Document cards across the portal show "Add to collection" options.

**Data Involved**: Client-side `localStorage` (`mizenboshi_collections`).

**Error Handling**: Duplicate collection names are prevented.

> **Figure 5.2.1 — Workspace Collections**

---

#### 5.2.2 — Saved QA Answers

**Purpose**: Allows users to bookmark helpful AI Chat answers for later reference.

**User Access**: All authenticated users.

**Input**: "Save" action from AI Chat response.

**Processing**: Saves the question-answer pair to browser `localStorage`.

**Output**: List of saved Q&A pairs with copy buttons.

**Effect on Other Pages**: No direct impact on other pages/modules.

---

#### 5.2.3 — Followed Scopes

**Purpose**: Allows users to follow specific model/team/category combinations for quick filtering.

**User Access**: All authenticated users.

**Input**: Follow/unfollow scope pill toggles.

**Processing**: Scope preferences stored in browser `localStorage`.

**Output**: Active scope pills with toggle state.

**Effect on Other Pages**: Followed scopes can pre-filter document views and AI Chat scope selectors.

---

### 5.3 AI Chat

#### Feature Index

| Feature No. | Feature Name | Purpose |
|-------------|-------------|---------|
| 5.3.1 | Quick-Start Prompt Cards | Pre-built topic cards for instant query submission |
| 5.3.2 | Scope Selector | Model and document filtering for chat context |
| 5.3.3 | Streaming AI Response | Real-time grounded answer generation |
| 5.3.4 | Source Citations | Document and FAQ source references |
| 5.3.5 | Feedback Buttons | Helpful / Not Helpful rating with auto-retry |
| 5.3.6 | Support Ticket Escalation | In-chat ticket submission for unresolved queries |

---

#### 5.3.1 — Quick-Start Prompt Cards

**Purpose**: Provides interactive topic starter cards for users who are unsure what to ask.

**User Access**: All authenticated users.

**Input**: Click on any prompt card.

**Processing**: Card text is populated into the chat input and automatically submitted as a query.

**Output**: 5 pre-defined topic cards displayed at the start of a fresh chat session:
1. "What is the current project timeline?"
2. "Check QA approval status updates"
3. "Which documents are pending review?"
4. "What are the KPI targets this quarter?"
5. "Department contacts & roles"

**User Workflow**: Open AI Chat — select department — click any prompt card — answer streams in.

**Effect on Other Pages**: Query is logged to `dashboard_activity` table, affecting Dashboard trend charts.

> **Figure 5.3.1 — Quick-Start Prompt Cards**

---

#### 5.3.2 — Scope Selector

**Purpose**: Allows users to narrow AI search to specific models or documents.

**User Access**: All authenticated users.

**Input**: Model dropdown (All models, Model 1-4) and Document dropdown (All approved documents, or specific document).

**Processing**: Selected scope is passed to the backend retrieval API, which filters evidence accordingly.

**Output**: Filtered AI answers grounded only in the selected scope.

**User Workflow**: AI Chat — select Model — select Document — type question — receive scoped answer.

**Effect on Other Pages**: No direct impact on other pages/modules.

---

#### 5.3.3 — Streaming AI Response

**Purpose**: Delivers AI answers in real-time as they are generated, providing a responsive chat experience.

**User Access**: All authenticated users.

**Input**: User query text.

**Processing**:
1. Backend receives query via `POST /chat/stream`
2. Query is expanded with conversation context if short
3. Evidence is retrieved via cosine similarity against FAQ, document, and process knowledge embeddings
4. If OpenAI API key is configured, evidence is sent to GPT for grounded answer generation with streaming
5. If OpenAI is unavailable, the highest-scoring evidence content is returned directly
6. Response is streamed as NDJSON events (`context`, `delta`, `done`)

**Output**: Streamed text appearing word-by-word in the chat bubble, followed by confidence score and source citations.

**User Workflow**: Type question — press Enter or click Send — answer streams in real-time.

**Effect on Other Pages**: Query is recorded in `dashboard_activity` table. Low-confidence queries are logged in `knowledge_gaps` table.

**Data Involved**: `faqs` table, `documents` table, `dashboard_activity` table, `knowledge_gaps` table.

**Error Handling**: If OpenAI fails, system falls back to local retrieval. If confidence is below 0.45, a fallback message is displayed asking the user to rephrase or escalate.

> **Figure 5.3.3 — AI Chat Streaming Response**

---

#### 5.3.4 — Source Citations

**Purpose**: Shows the documents and FAQ sources used to generate the AI answer, enabling verification.

**User Access**: All authenticated users.

**Input**: None — automatically generated with each AI response.

**Processing**: Backend extracts up to 3 citations from the top-scoring evidence items, including document name, page number, model, team, category, and relevance score.

**Output**: Citation cards below the AI answer showing document name, page reference, and excerpt.

**Effect on Other Pages**: Clicking a document citation can open the document preview.

---

#### 5.3.5 — Feedback Buttons (Helpful / Not Helpful)

**Purpose**: Captures user satisfaction with AI answers and triggers auto-retry for unhelpful responses.

**User Access**: All authenticated users.

**Input**: Click "Helpful" (thumbs up) or "Not helpful" (thumbs down) on any AI response.

**Processing**:
- **1st "Not helpful" click**: The system automatically retries the query with a "Let me try a different answer..." prefix, generating an alternative response.
- **2nd "Not helpful" click** (on the retry): The system displays a "Raise a ticket" button for human escalation.
- **"Helpful" click**: Positive feedback is logged to the server.

**Output**: Retry answer on first negative click; escalation option on second negative click.

**User Workflow**: Read answer — click "Not helpful" — system auto-retries — still not helpful — click "Not helpful" again — click "Raise a ticket" — fill support form.

**Effect on Other Pages**: Negative feedback is logged to the `knowledge_gaps` table, appearing in the Admin Knowledge Gap Analyzer with downvote counts.

**Data Involved**: `knowledge_gaps` table (via `POST /api/feedback`).

> **Figure 5.3.5 — Feedback Flow with Auto-Retry**

---

#### 5.3.6 — Support Ticket Escalation

**Purpose**: Allows users to escalate unresolved queries to the QA team by submitting a support ticket directly from the AI Chat.

**User Access**: All authenticated users (appears after 2nd "Not helpful" click).

**Input**: Department (pre-selected), Full Name, Email Address.

**Processing**: Submits ticket via `POST /api/escalation`. Phone number field has been removed for streamlined submission.

**Output**: Confirmation message in chat. Ticket appears in Admin Support Tickets module.

**User Workflow**: 2nd "Not helpful" — click "Raise a ticket" — fill form (Department, Name, Email) — click "Submit Support Request".

**Effect on Other Pages**: Creates record in `escalations` table. Ticket visible in Admin Portal — Support Tickets. Updates Dashboard open ticket count.

**Error Handling**: Displays error toast if submission fails.

> **Figure 5.3.6 — In-Chat Support Ticket Form**

---

### 5.4 FAQs

#### Feature Index

| Feature No. | Feature Name | Purpose |
|-------------|-------------|---------|
| 5.4.1 | FAQ Search | Filter FAQs by keyword |
| 5.4.2 | FAQ Accordion List | Expandable Q&A cards grouped by department |

---

#### 5.4.1 — FAQ Search

**Purpose**: Enables users to quickly find relevant FAQ entries by typing keywords.

**User Access**: All authenticated users.

**Input**: Search text input.

**Processing**: Client-side filtering of FAQ list by question text match.

**Output**: Filtered FAQ accordion cards matching the search query.

**Effect on Other Pages**: No direct impact on other pages/modules.

---

#### 5.4.2 — FAQ Accordion List

**Purpose**: Displays all published FAQ pairs in an expandable accordion format with department badges.

**User Access**: All authenticated users.

**Input**: Click to expand/collapse individual FAQ entries.

**Processing**: FAQs loaded from `GET /api/qa` endpoint.

**Output**: List of expandable cards showing question (collapsed) and answer (expanded) with department label.

**Data Involved**: `faqs` table.

> **Figure 5.4.2 — FAQ Accordion List**

---

### 5.5 Search

**Purpose**: Provides full-text and semantic keyword searching across all approved documents.

**User Access**: All authenticated users.

**Input**: Query string, optional department/model dropdown filters.

**Processing**: Client-side filtering of documents by name, model, team, and category fields.

**Output**: Grid of matching document cards with preview buttons.

**Effect on Other Pages**: Opening a preview from search updates the user's recent viewing history on the Dashboard.

**Data Involved**: `documents` table.

> **Figure 5.5 — Document Search Page**

---

### 5.6 Documents

#### Feature Index

| Feature No. | Feature Name | Purpose |
|-------------|-------------|---------|
| 5.6.1 | Document Library Grid | Browsable grid of all approved documents |
| 5.6.2 | Category Filters | Filter by model, team, or category |
| 5.6.3 | Document Preview | In-browser PDF page previewer |
| 5.6.4 | Document Download | Download source PDF file |

---

#### 5.6.1 — Document Library Grid

**Purpose**: Serves as the master library for browsing all approved QA documents.

**User Access**: All authenticated users. Users with `upload` permission also see pending documents.

**Input**: None — automatically populated.

**Processing**: Backend returns all documents via `GET /api/documents`, filtered by approval state and user role.

**Output**: Card grid showing document name, model, team, category, size, upload date, and "Preview document" link.

**Data Involved**: `documents` table.

> **Figure 5.6.1 — Document Library Grid**

---

#### 5.6.3 — Document Preview

**Purpose**: Displays an uploaded PDF inline for viewing without downloading.

**User Access**: All authenticated users (pending documents visible only to upload-capable roles).

**Input**: Click "Preview document" on any document card.

**Processing**: Backend serves the PDF file via `GET /api/documents/{id}/preview` with `Content-Disposition: inline`.

**Output**: Full-screen modal with embedded PDF viewer, page-by-page text, and page navigation.

**Effect on Other Pages**: Updates the "Continue Working" widget on Dashboard with the previewed document.

**Error Handling**: If no source PDF is attached (sample library records), displays "No source PDF is attached to this indexed record."

> **Figure 5.6.3 — Document Preview Modal**

---

#### 5.6.4 — Document Download

**Purpose**: Downloads the source PDF file to the user's device.

**User Access**: All authenticated users.

**Input**: Click "Download" button on document card or preview modal.

**Processing**: Backend serves the file via `GET /api/documents/{id}/download` with `Content-Disposition: attachment`.

**Output**: PDF file downloaded to user's device.

**Error Handling**: Returns 404 if the physical file is not available.

---

### 5.7 Departments

**Purpose**: Displays organizational department overview and document contributions per department.

**User Access**: All authenticated users.

**Input**: Department card selection.

**Processing**: Aggregates document counts by department from the documents list.

**Output**: Department cards (Engineering, Production, Parts Quality, QA) with activity counts and filtered document views.

**Effect on Other Pages**: Can filter AI Chat context scope when selecting a specific department.

> **Figure 5.7 — Departments Overview**

---

### 5.8 Projects

**Purpose**: Tracks active vehicle development models and associated document packages.

**User Access**: All authenticated users.

**Input**: Project card click.

**Processing**: Aggregates documents by model from the document library.

**Output**: Project cards (Model 1, Model 2, Model 3, Model 4) with document counts and status indicators.

**Effect on Other Pages**: Cross-links with model scope filters in AI Chat and Search.

> **Figure 5.8 — Projects Overview**

---

### 5.9 Data Entry

**Purpose**: Allows authorized roles to upload new PDF documents for classification and QA review.

**User Access**: QA Admin, QA, Engineering only (requires `upload` permission).

**Input**: PDF file (drag-and-drop or file picker), Model selection, Team selection, Category tag.

**Processing**:
1. File validated (PDF only, max 15MB)
2. pypdf extracts text page-by-page
3. Document metadata inferred from filename and content
4. If Engineering uploader and policy requires QA approval — `Pending QA Approval` state
5. If QA uploader and auto-approve enabled — `Approved` state immediately
6. Document indexed and vector embeddings recomputed

**Output**: Upload success confirmation with classification details and approval state.

**User Workflow**: Data Entry — drag PDF — select Model/Team/Category — click Upload — confirmation displayed.

**Effect on Other Pages**:
- Document appears in Documents library (immediately if approved, after admin approval if pending)
- Dashboard metrics updated
- AI Chat can retrieve from newly indexed document
- Admin Dashboard shows pending approval if applicable

**Data Involved**: `documents` table, `audit_log` table.

**Error Handling**: Rejects non-PDF files, files over 15MB, files with no readable text, and invalid model/team/category selections.

> **Figure 5.9 — Data Entry Upload Page**

---

### 5.10 KPI Documentation

**Purpose**: Provides the complete Mizenboshi KPI Handbook with metric definitions and calculation guidelines.

**User Access**: All authenticated users.

**Input**: Navigation anchor clicks within the handbook.

**Processing**: Static content rendered client-side with sticky sub-navigation.

**Output**: Detailed business logic definitions for every KPI metric.

**Effect on Other Pages**: No direct impact on other pages/modules.

> **Figure 5.10 — KPI Documentation Handbook**

---

### 5.11 Legal & Policies

**Purpose**: Provides required governance, privacy, acceptable use, and AI transparency disclosures.

**User Access**: All authenticated users. Also linked from login screen footer.

**Input**: Policy tab selection.

**Processing**: Static content rendered client-side.

**Output**: Legal sections — Terms of Service, Privacy Policy, AI Notice, Acceptable Use, Cookies & Storage.

**Effect on Other Pages**: No direct impact on other pages/modules.

> **Figure 5.11 — Legal & Policies Page**

---

## 6. Admin Portal — Module Index

| S. No. | Module / Dashboard | Purpose | Access |
|--------|-------------------|---------|--------|
| 1 | Dashboard | Administrative metrics, pending approvals, audit logs | QA Admin |
| 2 | PDF Auto-Ingestion | Ingest PDFs into the FAQ knowledge base | QA Admin |
| 3 | Support Tickets | Manage user-escalated support requests | QA Admin |
| 4 | FAQ Knowledge Base | CRUD management of FAQ question-answer pairs | QA Admin |
| 5 | Knowledge Gaps | Analyze grouped negative feedback and unanswered queries | QA Admin |
| 6 | Admin Controls | User management and publication policy configuration | QA Admin |
| 7 | KPI Documentation | Link to KPI Handbook (opens User Portal) | QA Admin |
| 8 | Legal & Policies | Link to Legal pages (opens User Portal) | QA Admin |

---

## 7. Admin Portal — Module Documentation

### 7.1 Admin Dashboard

#### Feature Index

| Feature No. | Feature Name | Purpose |
|-------------|-------------|---------|
| 7.1.1 | System Metrics | Total documents, pending approvals, open tickets |
| 7.1.2 | Pending Approval Queue | Quick approve/reject document cards |
| 7.1.3 | Audit Log Viewer | Recent administrative action history |

---

#### 7.1.1 — System Metrics

**Purpose**: Provides administrative health monitoring at a glance.

**Admin Access**: QA Admin only.

**Processing**: Backend `/api/dashboard` aggregates counts across documents, FAQs, escalations, and activity tables.

**Output**: Metric counters — total documents, pending approvals, open tickets, queries today, document-grounded percentage.

**Effect on User Portal**: Reflects the same data visible to users but with additional admin-only details.

---

#### 7.1.2 — Pending Approval Queue

**Purpose**: Displays documents awaiting QA approval with quick action buttons.

**Admin Access**: QA Admin only.

**Input**: "Approve" or "Request Changes" button on each pending document card.

**Processing**: Updates document `approval_state` via `PUT /api/admin/documents/{id}/approval`.

**Output**: Document state changes to "Approved" or "Changes Requested". Card removed from queue.

**Effect on User Portal**: Approved documents immediately appear in the user Documents library and become searchable in AI Chat. Vector embeddings are recomputed.

**Data Involved**: `documents` table, `audit_log` table.

> **Figure 7.1.2 — Pending Approval Queue**

---

#### 7.1.3 — Audit Log Viewer

**Purpose**: Provides a chronological record of all administrative actions for compliance and traceability.

**Admin Access**: QA Admin only.

**Processing**: Backend returns audit entries from `audit_log` table via `GET /api/admin/audit`.

**Output**: Scrollable list of audit entries showing timestamp, actor, role, action, target, and details.

**Data Involved**: `audit_log` table.

> **Figure 7.1.3 — Audit Log Viewer**

---

### 7.2 PDF Auto-Ingestion

**Purpose**: Extracts Q&A pairs from uploaded PDF files and adds them to the FAQ knowledge base.

**Admin Access**: QA Admin only.

**Input**: PDF file upload.

**Processing**:
1. PDF text extracted page-by-page via pypdf
2. Q&A pairs extracted using regex patterns (Question:/Answer: tags, question-mark heuristics)
3. Non-duplicate pairs appended to `faqs` table
4. Vector embeddings recomputed for immediate searchability

**Output**: Extraction report showing filename, pairs extracted, pairs added (excluding duplicates), and the extracted Q&A content.

**Effect on User Portal**: New FAQ pairs become immediately searchable in AI Chat and visible on the FAQs page.

**Data Involved**: `faqs` table.

**Error Handling**: Rejects non-PDF files, files with no readable text, and reports extraction failures.

> **Figure 7.2 — PDF Auto-Ingestion**

---

### 7.3 Support Tickets

**Purpose**: Manages support tickets escalated by users from the AI Chat interface.

**Admin Access**: QA Admin only.

**Input**: Status dropdown changes ("New Case", "In Progress", "Resolved"), delete action.

**Processing**: Updates ticket status via `PUT /api/escalation`. Deletes ticket via `DELETE /api/escalation/{id}`.

**Output**: List of user support tickets showing Name, Email, Department, Query, Timestamp, and Status with action controls.

**Effect on User Portal**: Resolving tickets updates the Dashboard open ticket count and overdue action indicators.

**Data Involved**: `escalations` table, `audit_log` table.

> **Figure 7.3 — Support Ticket Management**

---

### 7.4 FAQ Knowledge Base

#### Feature Index

| Feature No. | Feature Name | Purpose |
|-------------|-------------|---------|
| 7.4.1 | Add FAQ Pair | Create new question-answer entry |
| 7.4.2 | FAQ List | View all existing FAQ pairs |
| 7.4.3 | Delete FAQ Pair | Remove an FAQ entry |

---

#### 7.4.1 — Add FAQ Pair

**Purpose**: Allows administrators to manually add new FAQ entries to the knowledge base.

**Admin Access**: QA Admin only.

**Input**: Question text, Answer text, Department classification (optional — auto-classified if omitted).

**Processing**: Validates uniqueness, inserts into `faqs` table, recomputes vector embeddings.

**Output**: Success confirmation. New FAQ immediately searchable in AI Chat and visible on FAQs page.

**Effect on User Portal**: New FAQ pair appears in the user FAQ list and improves AI Chat answer quality for related queries.

**Data Involved**: `faqs` table, `audit_log` table.

**Error Handling**: Rejects empty fields, duplicate questions.

---

#### 7.4.3 — Delete FAQ Pair

**Purpose**: Removes an FAQ entry from the knowledge base.

**Admin Access**: QA Admin only.

**Input**: Delete action on FAQ row.

**Processing**: Removes from `faqs` table, recomputes vector embeddings.

**Effect on User Portal**: Removed FAQ no longer appears in user FAQ list or AI Chat search results.

---

### 7.5 Knowledge Gaps

**Purpose**: Analyzes unanswered queries and negative user feedback to identify knowledge base deficiencies.

**Admin Access**: QA Admin only.

**Input**: "Resolve" button to convert a gap into an FAQ pair.

**Processing**: Backend loads entries from `knowledge_gaps` table. Frontend groups identical/similar queries into single cards, displays total downvote count badges, lists individual review entries, and sorts most-downvoted queries to the top.

**Output**: Grouped card list with:
- Query text as card heading
- Downvote count badge (e.g., "18 downvotes")
- Individual review entries showing matched question, confidence, answer given, and timestamp
- "Resolve" button

**User Workflow**: Knowledge Gaps — review top-downvoted queries — click "Resolve" — add FAQ pair — gap resolved.

**Effect on User Portal**: Resolving a gap creates a new FAQ pair, improving AI Chat accuracy for that query pattern.

**Data Involved**: `knowledge_gaps` table, `faqs` table.

> **Figure 7.5 — Knowledge Gap Analyzer with Grouped Downvotes**

---

### 7.6 Admin Controls

#### Feature Index

| Feature No. | Feature Name | Purpose |
|-------------|-------------|---------|
| 7.6.1 | Publication Policy | Configure document approval rules |
| 7.6.2 | User Management | Create, update, deactivate user accounts |

---

#### 7.6.1 — Publication Policy

**Purpose**: Configures whether Engineering uploads require QA approval and whether QA uploads auto-approve.

**Admin Access**: QA Admin only (requires `configure` permission).

**Input**: Toggle checkboxes — "Engineering upload requires QA approval", "QA upload auto-approves". Retention days number field.

**Processing**: Saves settings to `admin_settings` table via `PUT /api/admin/settings`.

**Output**: Policy update toast notification.

**Effect on User Portal**: Changes whether newly uploaded documents require manual QA approval before appearing in the user portal.

**Data Involved**: `admin_settings` table, `audit_log` table.

---

#### 7.6.2 — User Management

**Purpose**: Create new user accounts, update roles/departments, change passwords, and deactivate users.

**Admin Access**: QA Admin only.

**Input**: Username, name, role, department, password.

**Processing**: CRUD operations via `POST /api/admin/users`, `PUT /api/admin/users/{id}`.

**Output**: User list table with role, department, status, and action buttons.

**Data Involved**: `users` table, `audit_log` table.

**Error Handling**: Rejects duplicate usernames, unknown roles, passwords shorter than 8 characters.

---

### 7.7 KPI Documentation (Admin Link)

**Purpose**: Navigates to the KPI Documentation handbook in the User Portal.

**Processing**: Opens `index.html` with KPI page navigation.

**Effect on Other Modules**: None (read-only reference).

---

### 7.8 Legal & Policies (Admin Link)

**Purpose**: Navigates to the Legal & Policies page in the User Portal.

**Processing**: Opens `index.html` with Legal page navigation.

**Effect on Other Modules**: None (read-only reference).

---

## 8. Cross-Portal Workflows

### 8.1 AI Query — Knowledge Retrieval — Response

**Trigger**: User submits a question in AI Chat.

**Processing**:
1. Query text received by `POST /chat/stream`
2. Query expanded with conversation context if short (less than 8 words)
3. Vector embedding computed via FastEmbed
4. Cosine similarity search across FAQ embeddings, document embeddings, and process knowledge embeddings
5. Top evidence items retrieved (up to 5)
6. Evidence sent to OpenAI for grounded answer generation (if configured)
7. Response streamed back with citations

**Data Flow**: `User Portal — Backend API — FastEmbed (in-memory) — OpenAI API (optional) — User Portal`

**Result**: User receives streamed AI answer with source citations and confidence score.

**Affected Modules**: Dashboard (query count), Knowledge Gaps (if low confidence).

---

### 8.2 User Feedback — Knowledge Gap Logging

**Trigger**: User clicks "Not helpful" on an AI answer.

**Processing**:
1. 1st click: System auto-retries the query for a different answer
2. 2nd click: "Raise a ticket" option displayed
3. Negative feedback logged to `knowledge_gaps` table via `POST /api/feedback`

**Data Flow**: `User Portal — Backend API — knowledge_gaps table — Admin Portal (Knowledge Gaps)`

**Result**: Admin sees grouped negative feedback with downvote counts in Knowledge Gap Analyzer.

**Affected Modules**: Admin Knowledge Gaps, Admin Dashboard (gap metrics).

---

### 8.3 Document Upload — Approval — Publication

**Trigger**: User with `upload` permission uploads a PDF via Data Entry.

**Processing**:
1. PDF validated and text extracted
2. Document classified (model, team, category)
3. If Engineering uploader + policy requires approval — `Pending QA Approval` state
4. If QA uploader + auto-approve enabled — `Approved` state
5. Admin reviews pending documents in Admin Dashboard
6. Admin approves or requests changes
7. Approved documents' vector embeddings recomputed

**Data Flow**: `User Portal (Data Entry) — Backend API — documents table — Admin Portal (Approval Queue) — Backend API — documents table (approved) — User Portal (Documents Library)`

**Result**: Document appears in user library and becomes searchable in AI Chat.

**Affected Modules**: Dashboard (document counts), Documents library, AI Chat (search index), Pipeline Status.

---

### 8.4 FAQ Management — User-Facing Knowledge

**Trigger**: Admin adds, edits, or deletes an FAQ pair.

**Processing**:
1. FAQ operation persisted to `faqs` table
2. In-memory FAQ embeddings recomputed immediately
3. FAQ becomes searchable in AI Chat and visible in user FAQ list

**Data Flow**: `Admin Portal — Backend API — faqs table — In-memory embeddings — User Portal (FAQs, AI Chat)`

**Result**: Updated knowledge immediately available to all users.

**Affected Modules**: User FAQs page, AI Chat search results.

---

### 8.5 Support Ticket Escalation — Admin Resolution

**Trigger**: User clicks "Raise a ticket" in AI Chat after 2 negative feedback clicks.

**Processing**:
1. User fills support form (Department, Name, Email)
2. Ticket created in `escalations` table via `POST /api/escalation`
3. Admin views ticket in Support Tickets module
4. Admin updates status (New — In Progress — Resolved)

**Data Flow**: `User Portal (AI Chat) — Backend API — escalations table — Admin Portal (Support Tickets)`

**Result**: User query is routed to human QA team for resolution.

**Affected Modules**: Dashboard (open ticket count, overdue actions).

---

## 9. Error Handling

| Scenario | Cause | System Behaviour | User/Admin Action |
|----------|-------|-----------------|-------------------|
| Invalid login credentials | Wrong username/password | HTTP 401, "Invalid username or password" | Re-enter correct credentials |
| Expired session token | Token older than 8 hours | HTTP 401, redirected to login | Re-authenticate |
| Insufficient permissions | Role lacks required permission | HTTP 403 with role-specific message | Contact QA Admin for access |
| Document not found | Invalid document ID | HTTP 404, "Document not found" | Navigate to Documents library |
| PDF upload too large | File exceeds 15MB | HTTP 400, "PDF files must be 15MB or smaller" | Compress or split file |
| Non-PDF upload | Wrong file type | HTTP 400, "Only PDF files are supported" | Upload PDF file |
| No readable text in PDF | Scanned/image-only PDF | HTTP 400, "No readable text was found" | Upload text-based PDF |
| Duplicate FAQ | Question already exists | HTTP 400, "This question already exists" | Modify question text |
| OpenAI API failure | API key invalid or service down | Falls back to local retrieval | No action needed |
| Low confidence answer | Query does not match knowledge base | Fallback message displayed | Rephrase or raise ticket |
| Database connection error | Supabase unavailable | HTTP 500 with error details | Contact system administrator |

---

## 10. Security & Access Overview

### Authentication
- **Mechanism**: Custom HMAC-SHA256 signed JWT-like tokens
- **Password storage**: PBKDF2-HMAC-SHA256 with random 128-bit salt and 180,000 iterations
- **Token expiry**: 8 hours
- **API key fallback**: Environment variable `API_KEY` accepted as admin bearer token

### Authorization
- **5 roles**: QA Admin, QA, Engineering, Production, Parts Quality
- **5 permissions**: `view`, `upload`, `admin`, `approve`, `configure`
- **Role-permission mapping** enforced at every API endpoint via FastAPI dependency injection

### Data Protection
- **Supabase RLS**: Row Level Security enabled on all 8 tables, denying anon/authenticated client access
- **Service key**: Used only server-side, never exposed to frontend
- **CORS**: Configured in FastAPI middleware
- **Credentials**: Stored in `.env` file, excluded from version control via `.gitignore`

### Access Restrictions
- Admin Portal login validates role — non-admin users cannot access admin functionality
- Document approval state controls visibility — pending documents hidden from view-only roles
- File download path-traversal protection via `resolve()` and parent-directory validation

---

## 11. Functional Summary

AutoCare (Mizenboshi QA Knowledge Assistant) is a complete knowledge management platform for the Maruti Suzuki QA Division. It provides:

- **11 User Portal pages** covering AI chat, document management, FAQ search, workspace personalization, analytics, and reference documentation
- **8 Admin Portal modules** covering document ingestion, support ticket management, FAQ CRUD, knowledge gap analysis, user management, and publication policy configuration
- **AI-powered Q&A** with semantic search, document grounding, OpenAI integration, streaming responses, and source citations
- **Configurable document approval workflows** between Engineering and QA departments
- **Knowledge gap detection** from negative user feedback, with grouped display and admin resolution tools
- **Role-based access control** with 5 roles and 5 permission levels
- **Supabase PostgreSQL database** with 8 tables and Row Level Security
- **28 REST API endpoints** handling authentication, data operations, AI retrieval, and file management

The system is designed for the Mizen Boushi (preventive quality) methodology and supports vehicle development programmes across multiple models and engineering teams.

---

*End of Document 1 — AutoCare Functional & System Documentation*
