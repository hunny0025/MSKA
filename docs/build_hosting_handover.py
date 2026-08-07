from pathlib import Path
from datetime import date

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


OUT = Path(__file__).with_name("Mizenboshi_Technical_Hosting_Handover.docx")

NAVY = "0B2545"
BLUE = "2166E8"
BLUE_DARK = "1F4D78"
BLUE_GRAY = "E8EEF5"
LIGHT = "F4F6F9"
GRAY = "667085"
DARK = "172B4D"
WHITE = "FFFFFF"
GOLD = "7A5A00"
GOLD_FILL = "FFF7D6"
RED = "9B1C1C"
RED_FILL = "FDECEC"
GREEN = "176B45"
GREEN_FILL = "EAF7F0"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for tag, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{tag}"))
        if node is None:
            node = OxmlElement(f"w:{tag}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    tr_pr.append(header)


def set_table_geometry(table, widths):
    total = sum(widths)
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(total))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_ind = tbl_pr.find(qn("w:tblInd"))
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), "120")
    tbl_ind.set(qn("w:type"), "dxa")
    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)
    for row in table.rows:
        for index, cell in enumerate(row.cells):
            width = widths[index]
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.find(qn("w:tcW"))
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(width))
            tc_w.set(qn("w:type"), "dxa")
            cell.width = Inches(width / 1440)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell)


def set_font(run, size=11, color=DARK, bold=False, italic=False, name="Calibri"):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), name)
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor.from_string(color)
    run.bold = bold
    run.italic = italic


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run("Page ")
    set_font(run, 9, GRAY)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = "1"
    r.append(t)
    fld.append(r)
    paragraph._p.append(fld)


def add_para(doc, text="", *, bold=False, italic=False, color=DARK, size=11,
             align=None, before=0, after=6, style=None, keep=False):
    p = doc.add_paragraph(style=style)
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.keep_with_next = keep
    if align is not None:
        p.alignment = align
    r = p.add_run(text)
    set_font(r, size, color, bold, italic)
    return p


def add_bullet(doc, text, level=0):
    p = doc.add_paragraph(style="List Bullet" if level == 0 else "List Bullet 2")
    p.paragraph_format.left_indent = Inches(0.375 + level * 0.25)
    p.paragraph_format.first_line_indent = Inches(-0.188)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.25
    set_font(p.add_run(text), 10.5, DARK)
    return p


def add_number(doc, text):
    p = doc.add_paragraph(style="List Number")
    p.paragraph_format.left_indent = Inches(0.375)
    p.paragraph_format.first_line_indent = Inches(-0.188)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.25
    set_font(p.add_run(text), 10.5, DARK)
    return p


def add_callout(doc, label, text, kind="info"):
    fills = {"info": BLUE_GRAY, "warning": GOLD_FILL, "risk": RED_FILL, "ready": GREEN_FILL}
    colors = {"info": BLUE_DARK, "warning": GOLD, "risk": RED, "ready": GREEN}
    table = doc.add_table(rows=1, cols=1)
    set_table_geometry(table, [9360])
    cell = table.cell(0, 0)
    set_cell_shading(cell, fills[kind])
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.2
    set_font(p.add_run(f"{label}: "), 10.5, colors[kind], True)
    set_font(p.add_run(text), 10.5, DARK)
    add_para(doc, "", after=2)


def add_table(doc, headers, rows, widths, font_size=9.2):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    hdr = table.rows[0]
    set_repeat_table_header(hdr)
    for i, header in enumerate(headers):
        set_cell_shading(hdr.cells[i], BLUE_GRAY)
        p = hdr.cells[i].paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        set_font(p.add_run(header), 9, NAVY, True)
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            set_font(p.add_run(str(value)), font_size, DARK)
    set_table_geometry(table, widths)
    add_para(doc, "", after=2)
    return table


def page_break(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


doc = Document()
section = doc.sections[0]
section.page_width = Inches(8.5)
section.page_height = Inches(11)
section.top_margin = Inches(1)
section.bottom_margin = Inches(1)
section.left_margin = Inches(1)
section.right_margin = Inches(1)
section.header_distance = Inches(0.492)
section.footer_distance = Inches(0.492)

# Compact reference guide token map.
normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
normal.font.size = Pt(11)
normal.font.color.rgb = RGBColor.from_string(DARK)
normal.paragraph_format.space_before = Pt(0)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.25

for name, size, color, before, after in (
    ("Heading 1", 16, BLUE, 18, 10),
    ("Heading 2", 13, BLUE, 14, 7),
    ("Heading 3", 12, BLUE_DARK, 10, 5),
):
    style = doc.styles[name]
    style.font.name = "Calibri"
    style._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    style._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    style.font.size = Pt(size)
    style.font.bold = True
    style.font.color.rgb = RGBColor.from_string(color)
    style.paragraph_format.space_before = Pt(before)
    style.paragraph_format.space_after = Pt(after)
    style.paragraph_format.keep_with_next = True

header = section.header
hp = header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
set_font(hp.add_run("Mizenboshi Portal | Technical Hosting Handover"), 8.5, GRAY, True)
footer = section.footer
add_page_number(footer.paragraphs[0])

# Cover / memo masthead.
add_para(doc, "TECHNICAL HANDOVER", size=10, color=BLUE, bold=True, after=10)
add_para(doc, "Mizenboshi Knowledge Portal", size=28, color=NAVY, bold=True, after=5)
add_para(doc, "Application Architecture, Hosting Requirements and Production Readiness", size=15, color=GRAY, after=22)
add_table(doc, ["Document field", "Value"], [
    ["Audience", "Digital Enterprise, Infrastructure, Cybersecurity, Platform Engineering and Application Support"],
    ["Prepared from", "Current source repository and locally running application"],
    ["Repository", "github.com/shivanshi-git/AutoCare"],
    ["Current branch / revision", "agent/mizenboshi-portal-upgrade / f9ae2c2 (working tree contains local changes)"],
    ["Vercel project", "mizenboshi-knowledge-portal"],
    ["Document date", "5 August 2026"],
    ["Classification", "Internal technical handover - review confidentiality before external distribution"],
], [2200, 7160], 9.8)
add_callout(doc, "Purpose", "Provide the information required to assess, secure, host, operate and support the current portal. This document describes both the working prototype and the changes required before enterprise production hosting.", "info")
add_callout(doc, "Important", "The current Vercel-compatible implementation writes operational data to temporary local storage. It must not be treated as durable production persistence. A database and managed object store are required before production use.", "risk")
page_break(doc)

doc.add_heading("Document contents", level=1)
for item in [
    "1. Executive technical summary", "2. Solution scope and user journeys", "3. Current architecture",
    "4. Technology stack and runtime", "5. Application components and repository structure",
    "6. Authentication, authorization and session model", "7. Data and storage model",
    "8. AI, semantic retrieval and citations", "9. Document ingestion and QA workflow",
    "10. API surface", "11. Configuration and secrets", "12. Network, routing and external dependencies",
    "13. Local build and startup", "14. Recommended enterprise hosting architecture",
    "15. Security and privacy controls", "16. Observability, backup and disaster recovery",
    "17. Deployment and release procedure", "18. Testing and acceptance criteria",
    "19. Known limitations and remediation backlog", "20. Hosting handover checklist",
]:
    add_bullet(doc, item)

doc.add_heading("1. Executive technical summary", level=1)
add_para(doc, "The Mizenboshi Knowledge Portal is a role-based internal knowledge and QA workflow application. It combines a static browser interface with a Python FastAPI service. Users can browse controlled documents, search by model/team/category, ask document-grounded questions, submit QA tickets, and review Mizenboshi dashboard indicators. Engineering and QA can upload files; QA administrators manage users, approvals, configuration, FAQs, gaps, tickets and audit records.")
add_table(doc, ["Area", "Current implementation", "Enterprise hosting implication"], [
    ["Frontend", "Two large static HTML/CSS/JavaScript applications", "Can be served from CDN/static hosting; implement CSP and cache policy"],
    ["Backend", "Python FastAPI application exposed through Uvicorn or Vercel Function", "Host as a container/service or validated serverless function"],
    ["Persistence", "JSON files and uploaded files on local filesystem; /tmp on Vercel", "Replace with transactional database and durable object storage"],
    ["AI", "OpenAI Responses API when configured; semantic/local fallback", "Provision approved model access, egress, budget and data-processing controls"],
    ["Search", "FastEmbed MiniLM embeddings held in process memory", "Confirm model-download access and memory/cold-start budget"],
    ["Identity", "Application-managed users and signed bearer sessions", "Integrate enterprise SSO or harden the current identity store"],
], [1500, 3500, 4360], 8.8)
add_callout(doc, "Hosting recommendation", "Use an enterprise-managed web tier plus containerized API, PostgreSQL (or equivalent), managed object storage, centralized secrets, enterprise SSO, WAF, application logs and backups. Do not rely on Vercel /tmp or repository JSON files for production records.", "ready")

doc.add_heading("2. Solution scope and user journeys", level=1)
add_bullet(doc, "Public/knowledge portal: dashboard, KPI documentation, legal policies, AI chat, departments, documents, data upload for permitted roles, FAQs, search, personal workspace and projects placeholder.")
add_bullet(doc, "QAND administration: dashboard, KPI/legal documentation, FAQ knowledge base, knowledge gaps, support tickets, document ingestion, user/role management, configuration, approval rules, retention settings and audit logs.")
add_bullet(doc, "Document lifecycle: select mode and classification, upload PDF/XLSX, parse and calculate readiness checkpoints, save draft or send to QA, approve/request changes, preview/download, replace revision or delete when authorized.")
add_bullet(doc, "AI lifecycle: retrieve relevant FAQ, process guidance and approved document excerpts; optionally call OpenAI; stream response; show confidence, sources and page citations; accept feedback or escalation.")

doc.add_heading("3. Current architecture", level=1)
add_callout(doc, "Runtime flow", "Browser -> static frontend -> same-origin /api and /chat routes -> FastAPI -> authentication/authorization -> JSON/file repositories -> in-memory embeddings -> optional OpenAI API. Uploaded PDFs/XLSX files are parsed by the API and stored on the backend filesystem.", "info")
add_table(doc, ["Component", "Responsibility", "Current entry point"], [
    ["Knowledge portal", "End-user dashboard, search, documents, uploads and AI chat", "frontend/index.html"],
    ["QAND admin portal", "Administration, approvals, knowledge operations and controls", "frontend/admin.html"],
    ["Shared legal content", "Legal policy data/render support", "frontend/legal-policies.js"],
    ["Backend API", "Business logic, auth, search, upload, AI, dashboards and persistence", "backend/main.py"],
    ["Serverless adapter", "Exports the FastAPI ASGI application for Vercel", "api/index.py"],
    ["Routing", "Maps public URLs to static pages and API function", "vercel.json"],
], [2000, 4800, 2560], 9)
add_para(doc, "The backend preloads FAQs, process knowledge, documents and embeddings when the process starts. Changes to knowledge records rebuild the in-memory document index. Multiple independent instances therefore need shared persistent records and an index-refresh strategy.")

doc.add_heading("4. Technology stack and runtime", level=1)
add_table(doc, ["Layer", "Technology", "Observed/local version or use"], [
    ["Language", "Python", "Local environment 3.9.6; hosting baseline should be pinned and tested"],
    ["API framework", "FastAPI / Starlette / Uvicorn", "FastAPI 0.128.8; Starlette 0.49.3; Uvicorn 0.39.0"],
    ["Validation", "Pydantic", "2.13.4"],
    ["Semantic retrieval", "FastEmbed + ONNX Runtime", "FastEmbed 0.7.4; ONNX Runtime 1.19.2; all-MiniLM-L6-v2"],
    ["Numerical operations", "NumPy", "2.0.2; cosine similarity"],
    ["AI provider SDK", "OpenAI Python SDK", "2.48.0; optional at runtime"],
    ["PDF parsing", "pypdf", "6.14.2"],
    ["Excel parsing", "openpyxl", "3.1.5; .xlsx only"],
    ["Uploads", "python-multipart", "0.0.20; multipart form processing"],
    ["Frontend", "Vanilla HTML, CSS and JavaScript", "No Node build step; served as static assets"],
], [1700, 2600, 5060], 8.8)
add_callout(doc, "Version control", "The requirements files currently contain unpinned package names. Enterprise hosting should introduce a fully pinned, vulnerability-scanned lock/constraints file and a supported Python baseline before release.", "warning")

doc.add_heading("5. Application components and repository structure", level=1)
add_table(doc, ["Path", "Purpose", "Production handling"], [
    ["frontend/index.html", "Knowledge portal UI and client logic", "Static/CDN asset; currently approximately 5,000 lines"],
    ["frontend/admin.html", "QAND admin UI and client logic", "Static/CDN asset; currently approximately 2,500 lines"],
    ["frontend/assets/", "Images and UI assets", "Publish with immutable cache fingerprints where possible"],
    ["backend/main.py", "FastAPI routes and business logic", "Deploy as API service/function; currently approximately 2,400 lines"],
    ["backend/*.json", "Seed and runtime records", "Seed only after database migration; not a production database"],
    ["backend/uploads/", "Local uploaded documents", "Migrate to managed object storage"],
    ["api/index.py", "ASGI import for Vercel", "Needed only for Vercel-style serverless deployment"],
    ["vercel.json", "Static and API rewrites", "Translate to enterprise ingress rules if not using Vercel"],
    [".env / .env.local", "Local and deployment secrets", "Never commit or distribute; use enterprise secret manager"],
], [2100, 3800, 3460], 8.7)

doc.add_heading("6. Authentication, authorization and session model", level=1)
add_para(doc, "The portal uses username/password authentication. Passwords are stored as PBKDF2-HMAC-SHA256 hashes with per-password salt and 180,000 iterations. Successful login returns an HMAC-signed bearer token containing identity, role, department and an eight-hour expiry. Browser tokens are stored in sessionStorage and sent in the Authorization header.")
add_table(doc, ["Role", "View", "Upload", "Approve/configure/admin", "Intended usage"], [
    ["QA Admin", "Yes", "Yes", "Yes", "Full QAND administration"],
    ["QA", "Yes", "Yes", "No", "QA document contribution and review work"],
    ["Engineering", "Yes", "Yes", "No", "Newness/document contribution"],
    ["Production", "Yes", "No", "No", "Approved knowledge review"],
    ["Parts Quality", "Yes", "No", "No", "Approved knowledge review"],
], [1600, 800, 900, 1900, 4160], 8.6)
add_callout(doc, "Production requirement", "Replace fallback API/session secrets and default bootstrap passwords. Prefer corporate SSO using OIDC/SAML, MFA, group-to-role mapping, account lifecycle integration, centralized revocation and short-lived tokens. Disable direct API-key administrator bypass unless explicitly approved.", "risk")
add_bullet(doc, "Current token storage is sessionStorage; it clears when the tab/session ends but remains accessible to JavaScript, so XSS controls are essential.")
add_bullet(doc, "User activation/deactivation is checked against the user store on authenticated requests.")
add_bullet(doc, "Non-approved document visibility currently allows any upload-capable role; enterprise policy should confirm whether Engineering may see other contributors' drafts.")

doc.add_heading("7. Data and storage model", level=1)
add_table(doc, ["Current file/store", "Data held", "Required production target"], [
    ["users.json", "Users, roles, departments, password hashes and status", "Identity provider or encrypted relational user table"],
    ["admin_settings.json", "Models, teams, categories, priority/status configuration and policy flags", "Versioned configuration table"],
    ["documents.json", "Document metadata, extracted content, page records, approval and quality report", "Relational document/revision tables plus search index"],
    ["uploads/", "Original PDF and XLSX binaries", "Encrypted object storage with malware scanning and lifecycle rules"],
    ["faqs.json", "FAQ knowledge records and approval metadata", "Transactional FAQ tables"],
    ["mizenboshi_process.json", "Process guidance used by retrieval", "Controlled knowledge table/document collection"],
    ["escalations.json", "QA support tickets and status", "Ticket/workflow tables"],
    ["dashboard_activity.json", "Chat/dashboard activity records", "Event/analytics store with retention policy"],
    ["audit_log.json", "Last 1,000 audit entries", "Append-only centralized audit log with longer retention"],
    ["unanswered_queries.log", "Low-confidence knowledge gaps", "Structured log/event table"],
], [2100, 3800, 3460], 8.5)
add_callout(doc, "Critical current behavior", "When VERCEL is set, the application copies bundled seed files to /tmp/mizenboshi and writes there. Serverless temporary files can be lost between invocations, deployments or instance changes and are not shared across instances.", "risk")
add_para(doc, "Recommended relational entities: users/identity mappings, roles, documents, document revisions, document pages/extracts, approvals, models, teams, categories, FAQs, FAQ feedback, chat activity, escalations, admin settings and audit events. Use foreign keys, transactions, optimistic locking/version columns, immutable revision identifiers and UTC timestamps.")

doc.add_heading("8. AI, semantic retrieval and citations", level=1)
add_number(doc, "At startup, the service loads FAQ questions, approved/document-visible text and Mizenboshi process guidance.")
add_number(doc, "FastEmbed encodes text with sentence-transformers/all-MiniLM-L6-v2; NumPy cosine similarity ranks evidence.")
add_number(doc, "The configured confidence threshold is 0.45. Low-confidence requests return a controlled fallback and are logged as knowledge gaps.")
add_number(doc, "When OPENAI_API_KEY and the OpenAI SDK are available, retrieved evidence and recent chat history are supplied to the configured model to compose an answer.")
add_number(doc, "The API returns confidence, evidence/source metadata, page citations and structured answer-card data. Streaming uses a newline-delimited event stream from /chat/stream.")
add_callout(doc, "Data governance", "Uploaded document excerpts and user questions may be sent to the configured AI provider. Digital Enterprise must approve the provider, region, retention controls, contractual terms, data classification, prompt-injection defenses and permitted document types before enabling production AI.", "warning")
add_bullet(doc, "Default model setting in source: gpt-5.6-sol; model availability must be validated in the approved enterprise account.")
add_bullet(doc, "Default reasoning effort: low; both model and effort are environment-configurable.")
add_bullet(doc, "If OpenAI is unavailable, the system returns retrieved local content or a fallback; this is degraded operation, not equivalent answer quality.")
add_bullet(doc, "Embeddings are rebuilt in process memory after document changes; a multi-instance production service requires coordinated index refresh or a managed vector/search service.")

doc.add_heading("9. Document ingestion and QA workflow", level=1)
add_table(doc, ["Capability", "Current behavior"], [
    ["Accepted files", "PDF and .xlsx for Data Upload; guided review temporary upload is PDF"],
    ["Maximum size", "15 MB per PDF or Excel file"],
    ["PDF extraction", "pypdf text extraction by page; scanned/image-only PDFs require OCR enhancement"],
    ["Excel extraction", "openpyxl read-only/data-only parsing; systems, teams, Factor 1-7 and newness 1-5"],
    ["Design review mode", "QA/QA Admin only; accepts PDF/XLSX and QA, Parts Quality or QANDX feedback source"],
    ["Readiness", "Checkpoint-based score, found/missing elements, page/word counts and structured Excel preview"],
    ["Actions", "Save draft, send to QA, replace eligible existing revision, permanently delete when authorized"],
    ["Classification", "Model, Engineering Team and category selected or inferred, then validated against admin settings"],
    ["Revision", "R-number increment on replacement; old binary is currently deleted after replacement"],
], [2200, 7160], 9)
add_callout(doc, "Required upload controls", "Add MIME/magic-byte validation, malware scanning, encrypted object storage, quarantine, content-disarm policy if required, filename normalization, upload-rate limits, decompression/formula safeguards, data-loss prevention and an asynchronous parser for large workloads.", "warning")

doc.add_heading("10. API surface", level=1)
add_para(doc, "All business endpoints except the service root require a bearer session/API credential according to route permission. The following list reflects the current OpenAPI schema.")
api_rows = [
    ("POST", "/api/auth/login", "Credential login; returns bearer token"),
    ("GET", "/api/auth/me", "Return current identity and permissions"),
    ("GET", "/api/config", "Models, teams, categories and upload policy"),
    ("GET/POST/PUT", "/api/admin/users[/user_id]", "Administer users and roles"),
    ("GET/PUT", "/api/admin/settings", "Read/update application configuration"),
    ("GET", "/api/admin/audit", "Read audit events"),
    ("PUT", "/api/admin/documents/{id}/approval", "Approve or request document changes"),
    ("GET", "/api/dashboard", "Live activity and Mizenboshi pipeline summary"),
    ("POST", "/chat", "Synchronous grounded answer"),
    ("POST", "/chat/stream", "Streaming grounded answer events"),
    ("GET/POST/DELETE", "/api/qa", "List/add/delete FAQ knowledge"),
    ("GET", "/api/documents", "List documents visible to role"),
    ("GET/DELETE", "/api/documents/{id}", "Document details or authorized deletion"),
    ("GET", "/api/documents/{id}/preview", "Inline PDF preview or Excel download"),
    ("GET", "/api/documents/{id}/download", "Download original file"),
    ("POST", "/api/documents/analyze", "Pre-upload parsing/readiness analysis"),
    ("POST", "/api/documents/upload", "Draft, submit or replace PDF/XLSX"),
    ("POST", "/api/mizenboshi/review", "Guided review of a PDF or library document"),
    ("GET", "/api/verify", "Validate credential"),
    ("GET/POST", "/api/unanswered[/remove]", "List/resolve knowledge gaps"),
    ("GET/POST/PUT/DELETE", "/api/escalation[/{id}]", "Support ticket lifecycle"),
    ("POST", "/api/feedback", "Record helpful/unhelpful feedback"),
    ("POST", "/api/upload-pdf", "Legacy/admin FAQ PDF ingestion"),
]
add_table(doc, ["Method", "Route", "Purpose"], api_rows, [1300, 3300, 4760], 8.4)
add_bullet(doc, "Interactive OpenAPI documentation is available at /docs when enabled by FastAPI.")
add_bullet(doc, "For production, expose only required endpoints; consider disabling or restricting /docs and /openapi.json.")
add_bullet(doc, "Define request IDs, error schema, pagination, rate limits and an API versioning policy before broad integration.")

doc.add_heading("11. Configuration and secrets", level=1)
add_table(doc, ["Variable", "Purpose", "Production requirement"], [
    ["API_KEY", "Emergency/direct bearer administrator key", "Generate high entropy; preferably disable after SSO cutover"],
    ["AUTH_SECRET", "HMAC signing secret for eight-hour session tokens", "Independent high-entropy secret; rotate through secret manager"],
    ["DEFAULT_QA_ADMIN_PASSWORD", "Bootstrap QA Admin password", "One-time bootstrap only; force reset/remove defaults"],
    ["DEFAULT_QA_PASSWORD", "Bootstrap QA password", "Do not use a shared default in production"],
    ["DEFAULT_ENGINEERING_PASSWORD", "Bootstrap Engineering password", "Do not use a shared default in production"],
    ["DEFAULT_PRODUCTION_PASSWORD", "Bootstrap Production password", "Do not use a shared default in production"],
    ["DEFAULT_PARTS_QUALITY_PASSWORD", "Bootstrap Parts Quality password", "Do not use a shared default in production"],
    ["OPENAI_API_KEY", "Enables OpenAI answer composition", "Approved enterprise secret; never expose to browser/logs"],
    ["OPENAI_MODEL", "Model identifier", "Pin to an approved and available model"],
    ["OPENAI_REASONING_EFFORT", "Reasoning effort", "Validate supported value and cost/latency impact"],
    ["VERCEL", "Selects /tmp runtime data directory", "Platform-provided; not a persistence solution"],
], [2450, 3300, 3610], 8.3)
add_callout(doc, "Secret handling", "Do not copy .env, .env.local, .vercel environment files, API keys, password values or generated bearer tokens into tickets, email, source control or this handover package. Use the enterprise vault and deployment-time injection.", "risk")

doc.add_heading("12. Network, routing and external dependencies", level=1)
add_table(doc, ["Traffic/dependency", "Current behavior", "Hosting action"], [
    ["Browser to API", "Localhost uses http://127.0.0.1:8000; hosted UI uses same origin", "Preserve same-origin /api and /chat routing or configure explicit API base"],
    ["Public root", "/ and /index.html rewrite to frontend/index.html", "Map root route to knowledge portal"],
    ["Admin", "/admin and /admin.html rewrite to frontend/admin.html", "Protect via portal login and enterprise access policy"],
    ["API", "/api/* and /chat* rewrite to api/index", "Route to FastAPI service; preserve streaming support"],
    ["OpenAI", "Outbound HTTPS when AI enabled", "Allow only approved provider endpoints through egress controls"],
    ["Embedding model", "May download model artifacts from Hugging Face on first use", "Pre-bake/cache model or permit controlled artifact access"],
    ["Google Fonts", "Frontend loads Plus Jakarta Sans externally", "Self-host font or approve CDN/domain"],
    ["Sample portraits", "Departments page references randomuser.me images", "Replace with approved internal assets before production"],
], [1900, 3900, 3560], 8.5)
add_callout(doc, "CORS", "The backend currently allows all origins, methods and headers. Restrict CORS to approved portal origins and required methods/headers in production.", "risk")
add_bullet(doc, "TLS 1.2+ is required end-to-end, with HTTPS redirect and HSTS after validation.")
add_bullet(doc, "Set Content-Security-Policy, frame-ancestors, Referrer-Policy, X-Content-Type-Options and an appropriate Permissions-Policy.")
add_bullet(doc, "Streaming reverse proxies must not buffer /chat/stream and should use suitable idle timeouts.")

doc.add_heading("13. Local build and startup", level=1)
add_para(doc, "There is no frontend compilation step. The following commands reproduce the current local development arrangement from the repository root.")
add_callout(doc, "Backend", "cd backend; source ../.venv/bin/activate; pip install -r requirements.txt; uvicorn main:app --reload --host 127.0.0.1 --port 8000", "info")
add_callout(doc, "Frontend", "From repository root: python3 -m http.server 5500 --bind 127.0.0.1. Open http://127.0.0.1:5500/frontend/index.html", "info")
add_bullet(doc, "Backend health/documentation check: GET http://127.0.0.1:8000/docs returns HTTP 200.")
add_bullet(doc, "Frontend check: GET /frontend/index.html returns HTTP 200 and the login screen renders.")
add_bullet(doc, "Protected API requests return HTTP 401 without a valid bearer credential; this is expected.")
add_callout(doc, "Note", "The README describes earlier product branding, routes and authentication behavior and includes unsafe example credentials. Digital Enterprise should use this handover and the current OpenAPI schema, then update the README as part of productionization.", "warning")

doc.add_heading("14. Recommended enterprise hosting architecture", level=1)
add_number(doc, "Serve versioned static frontend files from enterprise CDN/object hosting behind the corporate domain and WAF.")
add_number(doc, "Deploy FastAPI as a containerized service with at least two instances, health probes, controlled autoscaling and graceful shutdown.")
add_number(doc, "Use PostgreSQL or an approved relational database for transactional records and configuration.")
add_number(doc, "Use encrypted object storage for original PDFs/XLSX and extracted artifacts; store object references in the database.")
add_number(doc, "Use enterprise SSO/OIDC and map directory groups to QA Admin, QA, Engineering, Production and Parts Quality roles.")
add_number(doc, "Use approved AI gateway/provider integration with private secrets, egress policy, usage monitoring and document-classification controls.")
add_number(doc, "Centralize application, access, security and audit logs; expose operational metrics and alerts.")
add_number(doc, "Run database migrations and seed only controlled reference configuration; never seed shared passwords.")
add_table(doc, ["Production component", "Minimum expectation"], [
    ["Web/CDN", "HTTPS, compression, cache policy, CSP, no directory listing"],
    ["API compute", "Supported Python, 2+ instances, 1-2 GB RAM baseline pending load test, outbound AI/model access"],
    ["Database", "HA service, encryption, PITR, connection pooling, migrations and least privilege"],
    ["Object storage", "Private buckets/containers, encryption, antivirus workflow, lifecycle and versioning"],
    ["Secrets", "Central vault, workload identity, rotation and access audit"],
    ["Ingress", "WAF, TLS, rate limiting, request limits and streaming support"],
    ["Identity", "SSO/MFA, group mapping, joiner-mover-leaver process and break-glass control"],
    ["Observability", "Structured logs, traces/metrics, dashboards, alerting and audit export"],
], [2600, 6760], 9)

doc.add_heading("15. Security and privacy controls", level=1)
add_table(doc, ["Control domain", "Required action before production"], [
    ["Secrets", "Remove fallback secret values; rotate all prototype keys/passwords; scan Git history and deployment settings"],
    ["Identity", "Integrate SSO/MFA or perform formal review of custom auth and recovery"],
    ["Authorization", "Add document-level ownership/department policy tests and admin separation-of-duties review"],
    ["Input security", "MIME validation, malware scan, parser sandboxing, file quarantine, size/rate limits and safe errors"],
    ["Browser security", "CSP, output encoding review, dependency/domain allowlist, secure headers and XSS testing"],
    ["API security", "Origin restriction, rate limiting, request schema enforcement, security logging and penetration test"],
    ["Data protection", "Classification, encryption, retention, deletion, backup, DLP and regional requirements"],
    ["AI governance", "Approved provider, no-training/retention settings, prompt-injection controls, redaction and human review"],
    ["Audit", "Immutable/append-only events with actor, timestamp, action, target, result and correlation ID"],
], [2200, 7160], 8.7)
add_callout(doc, "Current high-risk defaults", "API_KEY falls back to a known example value, AUTH_SECRET can inherit that value, bootstrap accounts can use known defaults, CORS is wildcard, and filesystem records are mutable. These must be remediated before enterprise production approval.", "risk")

doc.add_heading("16. Observability, backup and disaster recovery", level=1)
add_bullet(doc, "Emit JSON logs to stdout/central collector; do not depend on local log files.")
add_bullet(doc, "Add correlation/request IDs across browser, API, AI calls, document parsing and audit events.")
add_bullet(doc, "Monitor request rate, p50/p95/p99 latency, HTTP errors, authentication failures, AI latency/errors/tokens, retrieval confidence, parsing failures, queue age and storage growth.")
add_bullet(doc, "Alert on sustained 5xx rates, login anomalies, database/storage failures, AI provider failures, upload scanning failures and overdue QA actions.")
add_bullet(doc, "Back up relational data with point-in-time recovery and test restoration; enable object versioning and lifecycle retention.")
add_bullet(doc, "Define RPO/RTO with business owners. A reasonable starting proposal is RPO <= 15 minutes and RTO <= 4 hours, subject to classification and criticality review.")
add_bullet(doc, "Audit backup restoration, secret rotation, incident response, provider outage fallback and regional recovery at least annually or per enterprise policy.")

doc.add_heading("17. Deployment and release procedure", level=1)
add_number(doc, "Create a protected release branch/tag from a clean working tree and record the commit SHA.")
add_number(doc, "Run secret scanning, SAST, dependency/license scanning, unit/integration tests and document-parser security tests.")
add_number(doc, "Build an immutable frontend package and backend container with pinned dependencies and pre-cached embedding model if approved.")
add_number(doc, "Apply database migrations using a dedicated deployment identity; verify backup/rollback point.")
add_number(doc, "Inject environment configuration from the enterprise secret/configuration service.")
add_number(doc, "Deploy to non-production, run smoke/UAT/security tests, then obtain QA and platform approval.")
add_number(doc, "Promote the same immutable artifacts to production using blue/green or rolling deployment.")
add_number(doc, "Verify login, role restrictions, dashboard data, document upload/approval, preview/download, AI answer/citations, audit logging and logout.")
add_number(doc, "Monitor the release and retain a documented rollback procedure for frontend, API and database changes.")
add_callout(doc, "Current repository state", "At the time of this handover the working tree contains local modifications and runtime-data changes. Do not package production directly from the current working directory without review, cleanup, committed release scope and data/secrets inspection.", "warning")

doc.add_heading("18. Testing and acceptance criteria", level=1)
add_table(doc, ["Test area", "Minimum acceptance"], [
    ["Availability", "Portal and API health pass after cold start, restart and multi-instance deployment"],
    ["Authentication", "Valid login succeeds; invalid/disabled/expired sessions fail; logout clears browser session"],
    ["Authorization", "Each role is tested against every view/upload/admin/approve action and document state"],
    ["Persistence", "Records and files survive restart, redeploy, scale-out and regional failover tests"],
    ["Upload", "Valid PDF/XLSX parses; invalid, oversized, malicious and malformed files are rejected/quarantined"],
    ["Workflow", "Draft, QA submission, approval, changes requested, replacement, revision history and deletion behave as policy"],
    ["Search/AI", "Known-answer set meets agreed relevance; citations open correct document/page; low confidence is controlled"],
    ["Performance", "Load test agreed concurrency, large documents, streaming and cold-start behavior"],
    ["Security", "SAST/dependency scans, penetration test, CSP/header checks, secret scan and abuse/rate-limit tests pass"],
    ["Accessibility", "Keyboard, focus, contrast, labels and screen-reader checks meet enterprise standard"],
    ["Operations", "Dashboards, alerts, backup restore, audit export and rollback are demonstrated"],
], [2200, 7160], 8.7)

doc.add_heading("19. Known limitations and remediation backlog", level=1)
add_table(doc, ["Priority", "Current limitation", "Recommended remediation"], [
    ["Critical", "Vercel /tmp and local JSON/files are not durable or shared", "Database + object storage + migrations"],
    ["Critical", "Fallback secrets and bootstrap password defaults exist", "Fail-fast secret validation; rotate/remove defaults; SSO"],
    ["High", "Admin policy flags for auto-approval/retention are not fully enforced", "Implement policy service and automated tests"],
    ["High", "Replacement deletes the old source file despite revision-retention setting", "Immutable revisions and retention workflow"],
    ["High", "JSON read-modify-write has no transaction/locking", "Transactional persistence"],
    ["High", "No meaningful automated test suite is present", "Unit, API, authorization, parser and browser tests"],
    ["High", "Wildcard CORS and limited security headers", "Restrict origins and apply gateway/browser controls"],
    ["Medium", "Frontend is two large inline HTML/JS/CSS files", "Modularize components and introduce maintainable build/test pipeline"],
    ["Medium", "Personal workspace/chat data is browser-local", "Persist per-user workspace in backend if cross-device continuity is required"],
    ["Medium", "PDF parsing does not OCR scanned documents", "OCR service with confidence and human review"],
    ["Medium", "Excel accepts .xlsx only and does not recalculate formulas", "Define supported workbook contract and validation"],
    ["Medium", "External fonts/sample photos rely on public internet", "Self-host approved assets"],
    ["Medium", "README and root requirements are outdated/incomplete", "Replace with release-controlled operations documentation"],
], [1050, 3900, 4410], 8.2)

doc.add_heading("20. Hosting handover checklist", level=1)
for item in [
    "Confirm business owner, technical owner, support team, service criticality, data classification, RPO and RTO.",
    "Confirm target domain, DNS, certificates, network zones, WAF, ingress and outbound allowlists.",
    "Select supported Python runtime and compute model; validate memory and cold-start performance.",
    "Provision database, object storage, backups, lifecycle, encryption and service identities.",
    "Approve enterprise identity/SSO design and role mappings.",
    "Create and rotate production secrets; remove all prototype defaults and inspect repository history.",
    "Approve OpenAI/provider account, model, data controls, quota, cost center and egress.",
    "Implement persistence migration and verify all policies, approvals and revision history.",
    "Create CI/CD with immutable artifacts, scans, tests, approvals and rollback.",
    "Complete performance, security, accessibility, DR and user acceptance testing.",
    "Publish runbook, support matrix, monitoring dashboards, escalation contacts and maintenance windows.",
    "Obtain Digital Enterprise, Cybersecurity, Data Privacy, QA and business go-live approvals.",
]:
    add_bullet(doc, item)

doc.add_heading("Appendix A - Current route mapping", level=1)
add_table(doc, ["External path", "Current destination"], [
    ["/", "/frontend/index.html"],
    ["/index.html", "/frontend/index.html"],
    ["/admin", "/frontend/admin.html"],
    ["/admin.html", "/frontend/admin.html"],
    ["/legal-policies.js", "/frontend/legal-policies.js"],
    ["/chat and /chat/*", "/api/index"],
    ["/faqs", "/api/index"],
    ["/api/*", "/api/index"],
], [3000, 6360], 9.5)

doc.add_heading("Appendix B - Production decision record", level=1)
add_para(doc, "Digital Enterprise should record the final decisions below before implementation begins.")
add_table(doc, ["Decision", "Selected option / owner / date"], [
    ["Hosting platform and region", ""],
    ["Corporate domain and DNS owner", ""],
    ["Identity provider and group mapping", ""],
    ["Database technology and HA tier", ""],
    ["Object storage and malware scanning", ""],
    ["AI provider/model/data-processing approval", ""],
    ["Data classification and retention schedule", ""],
    ["RPO / RTO", ""],
    ["Support owner and on-call path", ""],
    ["Go-live authority", ""],
], [3800, 5560], 9.2)

# Avoid splitting headings from first content and set table rows to grow naturally.
for paragraph in doc.paragraphs:
    if paragraph.style.name.startswith("Heading"):
        paragraph.paragraph_format.keep_with_next = True

doc.core_properties.title = "Mizenboshi Knowledge Portal - Technical Hosting Handover"
doc.core_properties.subject = "Architecture, hosting requirements and production readiness"
doc.core_properties.author = "Mizenboshi Portal Project Team"
doc.core_properties.keywords = "Mizenboshi, hosting, FastAPI, technical handover, QAND"
doc.core_properties.comments = "Prepared from the current source repository on 5 August 2026."
doc.save(OUT)
print(OUT)
