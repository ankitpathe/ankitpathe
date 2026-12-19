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

## Profile

**AI/ML Engineer | Generative AI | RAG Pipelines | Python | FastAPI | Full-Stack Development**

I build **AI-powered software systems** backed by **4+ years of Full-Stack & UI engineering experience**. My work focuses on connecting **Retrieval-Augmented Generation (RAG)**, **vector search with access control**, and **machine learning microservices** with reliable Python/Node backends and modern React/Next.js interfaces.

| Focus Area | What I Build |
| :--- | :--- |
| **Generative AI & RAG** | End-to-end PDF ingestion, chunking, vector indexing, RBAC pre-filtering, hybrid re-ranking, and grounded LLM citations |
| **Applied ML Services** | Isolated FastAPI ML microservices, forecasting pipelines, leakage-free feature engineering, and baseline evaluation |
| **Full-Stack & Enterprise** | Scalable React/Next.js frontends, Node.js/Express & FastAPI APIs, RBAC dashboards, and real-time operational workflows |

---

## Featured Systems

### 01 · Enterprise RBAC RAG Knowledge Hub
> **Zero-trust document intelligence & Q&A engine with vector-layer access control.**  
> [github.com/ankitpathe/enterprise-rbac-rag](https://github.com/ankitpathe/enterprise-rbac-rag) · `Python` · `FastAPI` · `Qdrant` · `LangChain` · `Gemini / OpenAI` · `React`

- **Access Control at Retrieval Layer:** Enforces Qdrant `MatchAny` metadata pre-filtering on `access_level` (`employee`, `hr`, `admin`) *before* ANN vector scoring — preventing unauthorized context from entering ranking slots.
- **Guardrails & Hybrid Ranking:** Short-circuits queries below `0.60` cosine similarity (0 LLM calls), oversamples `max(top_k * 3, 12)` candidates, and re-ranks with `0.75 * vector_score + 0.25 * keyword_overlap`.
- **Grounded Citations & Lifecycle:** Enforces `temperature=0.0` structured JSON output (`has_answer`, `answer`, `used_chunk_ids`) for page-level citations, role-gated PDF upload (`PyMuPDF`), and permanent vector purging via `FilterSelector`.

### 02 · Pench Hotel & Restaurant ERP with AI/ML
> **Full-stack hospitality ERP paired with an isolated FastAPI demand-forecasting microservice.**  
> [github.com/ankitpathe/HotelERP_AI_ML](https://github.com/ankitpathe/HotelERP_AI_ML) · `Python` · `FastAPI` · `scikit-learn` · `React` · `Node.js` · `Prisma` · `Socket.io`

- **Decoupled ML Architecture:** Runs an isolated FastAPI service (`/api/v1/{eda, train, model-info, forecast}`) proxied by Express (`/api/ml/*`) with `X-ML-Service-Key` auth alongside Front Desk, POS, and live Kitchen KOT modules.
- **Forecasting Pipeline:** Uses leakage-free `.shift(1)` lag and rolling features with a chronological 80/20 split to train a `RandomForestRegressor` for 1–14 day dish demand forecasting.
- **BOM Inventory Intelligence:** Converts predicted dish portions into ingredient-level requirements and shortfall alerts using Recipe Bill of Materials mappings.
- **Data Disclosure:** Currently trains and evaluates on **reproducible synthetic demo data** (`DEMO_SYNTHETIC`, `synthetic_restaurant_sales.csv`) isolated from the production SQLite database. On that synthetic dataset: `RandomForestRegressor` MAE `3.952` (RMSE `5.167`) vs. 7-day rolling baseline MAE `4.562` (RMSE `6.018`). Not trained on real hotel sales data.

---

## AI/ML & RAG Capabilities

| Domain | Verified Implementation Details |
| :--- | :--- |
| **RAG Pipeline** | `PyMuPDF` extraction · `RecursiveCharacterTextSplitter` (600 chars / 100 overlap) · persistent Qdrant indexing |
| **Embeddings & Search** | `gemini-embedding-001` / OpenAI embeddings · cosine similarity · `MatchAny` metadata pre-filtering · `FilterSelector` delete |
| **Ranking & Grounding** | Hybrid cosine + keyword overlap re-ranking · `0.60` similarity guardrail · `GroundedLLMOutput` JSON schema |
| **ML & Forecasting** | `scikit-learn` `RandomForestRegressor` · `Pandas` / `NumPy` / `Joblib` · lag/rolling features · MAE/RMSE baseline comparison |

---

## Technical Stack

<div align="center">
  <img src="./profile/stack.svg" alt="AI/ML and Full-Stack Technology Stack" width="100%" />
</div>

<br/>

| Layer | Technologies |
| :--- | :--- |
| **Languages** | `Python` · `TypeScript` · `JavaScript (ES6+)` · `HTML5` · `CSS3` |
| **AI / ML & RAG** | `Qdrant` · `LangChain Text Splitters` · `PyMuPDF` · `Google GenAI (Gemini)` · `OpenAI API` · `scikit-learn` · `Pandas` · `NumPy` · `Joblib` · `XGBoost` *(declared dependency)* |
| **Backend & APIs** | `FastAPI` · `Uvicorn` · `Pydantic` · `Node.js` · `Express.js` · `Socket.io` · `Prisma ORM` · `PyJWT` · `Zod` · `REST APIs` |
| **Frontend & UI** | `React` · `Next.js` · `Vite` · `Tailwind CSS` · `React Router` · `Axios` · `react-markdown` · `Lucide React` · Design Systems |
| **Data & Stores** | `Qdrant` (local persistent) · `SQLite` · `MongoDB` · `MySQL` · `Firebase` |
| **Tooling & Design** | `Git` · `GitHub` · `GitHub Actions` · `Pytest` · `Playwright Core` · `Postman` · `VS Code` · `Figma` · `Photoshop` · `Illustrator` · `Blender` |

---

## Current Focus

- Retrieval evaluation and advanced RAG architectures for enterprise knowledge bases
- Reliable LLM grounding, citation verification, and cost-aware guardrails
- Integrating Python ML microservices cleanly into full-stack production applications

---

<div align="center">

### Connect

Open to opportunities and engineering discussions in **AI/ML Engineering, RAG Systems, and Full-Stack Development**.

<br/>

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

</div>
