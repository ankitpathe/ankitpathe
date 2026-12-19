<!-- ======================================================================= -->
<!-- ANKIT PATHE | AI/ML ENGINEER & FULL-STACK DEVELOPER                     -->
<!-- ======================================================================= -->

<div align="center">

<img src="./profile/header.svg" alt="Ankit Pathe — AI/ML Engineer | Generative AI | RAG Pipelines | Python | FastAPI | Full-Stack Development" width="100%" />

<br/><br/>

<p>
  <a href="mailto:ankit.pathe15@gmail.com">
    <img src="./profile/contact-email.svg" alt="Email ankit.pathe15@gmail.com" height="42" />
  </a>
  &nbsp;
  <a href="https://github.com/ankitpathe">
    <img src="./profile/contact-github.svg" alt="GitHub @ankitpathe" height="42" />
  </a>
  &nbsp;
  <a href="https://www.linkedin.com/in/ankit-pathe-/">
    <img src="./profile/contact-linkedin.svg" alt="LinkedIn in/ankit-pathe-" height="42" />
  </a>
</p>

</div>

---

## About

**AI/ML Engineer | Generative AI | RAG Pipelines | Python | FastAPI | Full-Stack Development**

I am an **AI/ML Engineer with a strong Full-Stack foundation** and **4+ years of experience** building web applications, design systems, and enterprise ERP interfaces.

Alongside my Full-Stack and UI engineering background, I am actively building applied AI/ML systems—focusing on **Retrieval-Augmented Generation (RAG)**, **vector search with access control**, **LLM-grounded workflows**, and **machine learning microservices** integrated into full-stack business applications.

My engineering focus is practical and system-oriented: connecting clean React/Next.js interfaces, structured Node.js/FastAPI backends, and reliable data pipelines to deliver maintainable, real-world software.

---

## AI/ML & RAG Expertise

Capabilities verified across my public implementations ([`enterprise-rbac-rag`](https://github.com/ankitpathe/enterprise-rbac-rag) and [`HotelERP_AI_ML`](https://github.com/ankitpathe/HotelERP_AI_ML)):

| Area | Implemented Practices & Architecture |
| :--- | :--- |
| **RAG Architecture** | End-to-end PDF document ingestion (`PyMuPDF`), text chunking (`RecursiveCharacterTextSplitter`, 600 chars / 100 overlap), persistent vector indexing, and grounded Q&A |
| **Embeddings & Vector Search** | Gemini (`gemini-embedding-001`) and OpenAI embeddings stored in Qdrant local persistent collections with cosine similarity search |
| **Security & RBAC in RAG** | Zero-trust metadata pre-filtering via Qdrant `MatchAny` on `access_level` (`employee`, `hr`, `admin`) *before* vector scoring, plus document lifecycle purging via `FilterSelector` |
| **Hybrid Retrieval & Re-Ranking** | Candidate oversampling (`max(top_k * 3, 12)`) with weighted re-ranking (`0.75 * vector_score + 0.25 * keyword_overlap`, stopword filtering) |
| **LLM Integration & Guardrails** | `0.60` similarity threshold short-circuiting unauthorized/out-of-scope queries (0 LLM calls) and `temperature=0.0` structured JSON output (`has_answer`, `answer`, `used_chunk_ids`) for page-level citations |
| **Machine Learning & Forecasting** | Isolated Python FastAPI ML microservice, `scikit-learn` `RandomForestRegressor`, leakage-free `.shift(1)` lag and rolling features, chronological train/test split, and EDA |
| **Model Evaluation & Business Logic** | Baseline comparison (`rolling_mean_7` vs. Random Forest using MAE/RMSE), feature importance tracking, and Recipe BOM raw-material shortfall estimation |

---

## Featured Projects

### 1. Enterprise RBAC RAG Knowledge Hub
**Repository:** [github.com/ankitpathe/enterprise-rbac-rag](https://github.com/ankitpathe/enterprise-rbac-rag)

An enterprise document intelligence and Q&A platform that enforces **Zero-Trust Role-Based Access Control (RBAC)** directly at the vector database retrieval layer rather than post-filtering results in application code.

- **Stack:** Python · FastAPI · Qdrant · PyMuPDF · LangChain Text Splitters · Google Gemini / OpenAI APIs · PyJWT (`HS256`) · Pydantic v2 · React 18 · Vite · Tailwind CSS
- **Key Engineering Features:**
  - Tags every ingested PDF chunk with `access_level`, `page`, and `filename` metadata in Qdrant.
  - Expands the caller's JWT role into permitted tiers and applies a Qdrant `MatchAny` pre-filter before similarity scoring.
  - Blocks queries with no authorized hits or top cosine score below `0.60` before invoking the LLM.
  - Re-ranks candidates using a hybrid cosine + keyword overlap formula and returns page-level citations verified via structured JSON output (`GroundedLLMOutput`).
  - Supports role-gated PDF upload (`POST /api/documents/upload`) and permanent vector deletion (`DELETE /api/documents`).

---

### 2. Pench Hotel & Restaurant ERP with AI/ML
**Repository:** [github.com/ankitpathe/HotelERP_AI_ML](https://github.com/ankitpathe/HotelERP_AI_ML)

A full-stack, keyboard-first hospitality ERP unifying Front Desk, Reservations, Restaurant POS, Live Kitchen KOT sync, Inventory, and Billing with an isolated **Python FastAPI ML microservice** for dish-level demand forecasting and Recipe BOM intelligence.

- **Stack:** React 18 · Vite · Tailwind CSS · Node.js · Express · Prisma (SQLite) · Socket.io · Zod · Python · FastAPI · `scikit-learn` · Pandas · NumPy · Joblib · Pytest
- **Key Engineering Features:**
  - Separates the Node.js/Express ERP backend from the Python FastAPI ML service (`/api/v1/{eda, train, model-info, forecast}`), proxied via `/api/ml/*` with `X-ML-Service-Key` authentication.
  - Implements a chronological train/test pipeline with leakage-free `.shift(1)` lag and rolling features for `RandomForestRegressor` dish forecasting.
  - Translates 1–14 day dish portion forecasts into ingredient-level requirements and shortfall alerts using Recipe Bill of Materials (BOM) mappings.
  - Includes real-time Kitchen KOT updates via Socket.io, RBAC auth, keyboard shortcuts, and a Smart Menu OCR modal.
- **Data Disclosure:** The current forecasting pipeline trains and evaluates on **reproducible synthetic demo data** (`DEMO_SYNTHETIC`, `synthetic_restaurant_sales.csv`) isolated from the production SQLite database. On that synthetic dataset, `RandomForestRegressor` achieved MAE `3.952` (RMSE `5.167`) vs. `4.562` (RMSE `6.018`) for a 7-day rolling baseline; it is **not** trained on real hotel sales data.

---

### 3. MandiSetu (MandiReturn) — Agri-Logistics Exchange
**Repository:** [github.com/ankitpathe/MandiSetu](https://github.com/ankitpathe/MandiSetu)

A mobile-first full-stack marketplace connecting farmers, mandi traders, and commercial truck drivers to reduce empty return trips, featuring Hindi/Hinglish voice-to-form posting.

- **Stack:** Next.js 14 (App Router) · TypeScript · Tailwind CSS · Prisma ORM · SQLite · Web Speech API · Lucide React
- **Key Engineering Features:**
  - Role-based workflows for Drivers, Vyaparis, and Kisans with searchable route, crop, and vehicle feeds.
  - Voice input using `webkitSpeechRecognition` paired with a custom Hindi/Hinglish parser to auto-fill origin, destination, vehicle type, and rate fields.
  - REST API routes for authentication, post creation, and simulated membership pass activation.

---

### Additional Enterprise & Frontend Work
- **Moliaan Retail ERP** *(Private / Proprietary)* — Retail operations dashboards, inventory views, and responsive UI engineering.
- **PharmaCore ERP** *(Private / Proprietary)* — Enterprise pharmacy management interfaces, structured operational workflows, and role-based administration.
- **[naukri](https://github.com/ankitpathe/naukri)** *(Public)* — Lightweight React 19 + Vite frontend application using `react-router-dom` and `lucide-react`.

---

## Technical Expertise

<div align="center">
  <img src="./profile/stack.svg" alt="Full-Stack and Applied AI/ML Technology Stack" width="100%" />
</div>

<br/>

| Category | Verified Technologies |
| :--- | :--- |
| **Programming Languages** | `Python` · `TypeScript` · `JavaScript (ES6+)` · `HTML5` · `CSS3` |
| **Frontend Development** | `React` · `Next.js` · `Vite` · `Tailwind CSS` · `React Router` · `Lucide React` · `Axios` · `react-markdown` · Responsive UI & Design Systems |
| **Backend Development** | `FastAPI` · `Uvicorn` · `Pydantic` · `Node.js` · `Express.js` · `Socket.io` · `REST APIs` · `JWT Auth` · `Zod` · `Prisma ORM` |
| **AI & Machine Learning** | `scikit-learn` · `RandomForestRegressor` · `Pandas` · `NumPy` · `Joblib` · `XGBoost` *(declared dependency)* · Feature Engineering · Demand Forecasting · Baseline & MAE/RMSE Evaluation |
| **Generative AI & RAG** | `Qdrant Client` · `LangChain Text Splitters` · `PyMuPDF` · `Google GenAI (Gemini)` · `OpenAI API` · Vector Embeddings · RBAC Pre-Filtering · Hybrid Re-Ranking · Grounded Structured Output |
| **Databases & Vector DBs** | `Qdrant` (local persistent vector store) · `SQLite` · `MongoDB` · `MySQL` · `Firebase` |
| **Tools & Workflow** | `Git` · `GitHub` · `GitHub Actions` · `Pytest` · `Playwright Core` · `Postman` · `VS Code` · `npm` · `Figma` · `Photoshop` · `Illustrator` · `Blender` |

---

## Currently Exploring

- Advanced RAG architectures and retrieval evaluation patterns
- Generative AI applications with reliable grounding and guardrails
- LLM-powered enterprise workflows and automation
- Applied machine learning pipelines and model monitoring
- Full-stack architectures connecting AI microservices with responsive web apps

---

## GitHub Activity

<div align="center">
  <img src="./profile/year-in-code.svg" alt="Ankit Pathe 3D Isometric Contribution City" width="100%" />
  <br/><br/>
  <img src="./profile/fish-tank.svg" alt="Ankit Pathe Contribution Fish Tank" width="100%" />
</div>

<sub>Contribution graphs are generated from GitHub API data and updated daily via GitHub Actions.</sub>

---

## Contact

Open to discussions on **Full-Stack Engineering, Applied AI/ML, RAG Systems, and Enterprise Software**.

<div align="center">

<p>
  <a href="mailto:ankit.pathe15@gmail.com">
    <img src="./profile/contact-email.svg" alt="Email Ankit Pathe" height="42" />
  </a>
  &nbsp;
  <a href="https://github.com/ankitpathe">
    <img src="./profile/contact-github.svg" alt="GitHub Profile" height="42" />
  </a>
  &nbsp;
  <a href="https://www.linkedin.com/in/ankit-pathe-/">
    <img src="./profile/contact-linkedin.svg" alt="LinkedIn Profile" height="42" />
  </a>
</p>

</div>
