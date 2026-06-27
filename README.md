# Fact-Checking LLM Agents

A multi-agent fact-checking system that verifies claims using vector similarity search across three fact-check datasets, knowledge graph queries, and web search. Results are formatted as EDMO-compliant articles.

---

## Table of Contents

- [Architecture Overview](#architecture-overview)
- [Component Map](#component-map)
- [Data Flow](#data-flow)
- [Setup and Running](#setup-and-running)
- [Environment Variables](#environment-variables)
- [Offline Index Building](#offline-index-building)
- [Deployment Changes](#deployment-changes)

---

## Architecture Overview

The system has two processes that must both be running:

1. **MCP Server** (`src/mcp/server.py`) — exposes fact-checking tools over HTTP using the Model Context Protocol (FastMCP). The LangGraph agents call this server to retrieve fact-checks, crawl URLs, query knowledge graphs, and run web searches.

2. **Main Pipeline** (`src/main.py`) — accepts a claim as input, runs it through a LangGraph workflow, and prints the resulting EDMO article.

```
User Input
    │
    ▼
[Orchestrator] ──── extracts atomic claims from raw text
    │
    ▼ (one claim at a time)
[LangGraph Workflow]
    │
    ▼
[RQ1 Agent] ──── calls MCP: get_fact_checks (FAISS search across 3 datasets)
    │
    ├── no results, no reformulator yet ──▶ [Reformulator] ──▶ loop back to RQ1
    │
    └── has results ──▶ [RQ2 Agent] ──── calls MCP: crawl_url, knowledge graph,
                            │             langsearch_web_search
                            ▼
                       [Formatter] ──── produces EDMOArticle (title, summary,
                            │           analysis, conclusion)
                            ▼
                          END
```

---

## Component Map

### Entry Points

| File | Purpose |
|------|---------|
| `src/main.py` | CLI entry point. Accepts user input, runs the full pipeline. |
| `src/mcp/server.py` | MCP server. Must be started separately before running the pipeline. |

### Graph (LangGraph Workflow)

| File | Purpose |
|------|---------|
| `src/graph/graph.py` | Defines the LangGraph `StateGraph` — nodes and edges. |
| `src/graph/state.py` | `MessagesState` and `OrchestratorState` Pydantic models used as graph state. |
| `src/graph/routing.py` | `route_after_rq1()` — decides whether to go to RQ2 or the Reformulator after RQ1. |

### Agent Nodes

| File | Purpose |
|------|---------|
| `src/nodes/orchestrator.py` | Extracts a list of atomic factual claims from raw user input. |
| `src/nodes/rq1_retrieval.py` | Graph node wrapper — runs `RQ1Agent`. |
| `src/nodes/rq1_agent.py` | `RQ1Agent` class — calls `get_fact_checks` MCP tool, annotates and filters results (similarity >= 0.55). |
| `src/nodes/reformulator.py` | Breaks a complex claim into 3 atomic sub-claims when RQ1 finds nothing. |
| `src/nodes/rq2_retrieval.py` | Graph node wrapper — runs `Rq2Agent`. |
| `src/nodes/rq2_agent.py` | `Rq2Agent` class — crawls URLs, queries ClaimsKG, runs web search, produces a verdict (TRUE/FALSE/UNVERIFIABLE). |
| `src/nodes/formatter_retrieval.py` | Graph node wrapper — runs `RQ2FormatterAgent`. |
| `src/nodes/formatter.py` | `RQ2FormatterAgent` class — converts `RQ2Verdict` into an `EDMOArticle`. |

### MCP Server & Tools

| File | Purpose |
|------|---------|
| `src/mcp/server.py` | FastMCP server. Registers and exposes all tools over HTTP. |
| `src/mcp/client.py` | `create_mcp_client()` / `load_mcp_tools()` — agents use this to connect to the MCP server and load tools. |
| `src/mcp/auth.py` | `mcp_token_validation()` — validates `Bearer` token against `MCP_API_TOKEN`. Used by `AuthMiddleware` (currently disabled in server). |

**MCP Tools (defined in `src/mcp/server.py` and `src/mcp/graph_tools.py`):**

| Tool | Description |
|------|-------------|
| `get_fact_checks(query)` | Embeds the query and searches all three FAISS indexes (top 3 per dataset). Returns sorted results. |
| `query_knowledge_graph(entity, k, predicate)` | Searches ClaimsKG SPARQL for claims mentioning an entity. |
| `get_entity_relations(entity, k, predicate)` | Alias for `query_knowledge_graph`. |
| `get_evidence_triplets(claim_keywords, k)` | Returns `(claim_uri, has_text, claim_text)` triples from ClaimsKG. |
| `langsearch_web_search(query, count)` | Web search via LangSearch API. |
| `crawl_url(url)` | Fetches and extracts text from a URL using Trafilatura. |
| `search_claimskg_claims(keyword, k)` | Direct ClaimsKG keyword search (registered via `graph_tools`). |

### Retrievers

| File | Purpose |
|------|---------|
| `src/mcp/retrievers/base_retriever.py` | `BaseFaissRetriever` — loads a FAISS index and SQLite metadata DB, runs similarity search. |
| `src/mcp/retrievers/claim_review_retriever.py` | Searches `data/claim_review/` — ClaimReview dataset. |
| `src/mcp/retrievers/edmo_retriever.py` | Searches `data/edmo/` — EDMO dataset. |
| `src/mcp/retrievers/fever_retriever.py` | Searches `data/fever/` — FEVER dataset. |
| `src/mcp/retrievers/langsearch_retrieval.py` | `execute_web_search()` — calls LangSearch API. |
| `src/mcp/retrievers/web_search_retriever.py` | Alternative web search implementation. |

### Embeddings & Chains

| File | Purpose |
|------|---------|
| `src/mcp/embeddings/openai_embed.py` | `OpenAIEmbedder` — wraps OpenAI `text-embedding-3-small` for generating query vectors. |
| `src/mcp/chains/entity_extraction.py` | `EntityExtractionChain` — extracts named entities from a claim for knowledge graph queries. |

### Data Models (Pydantic)

| File | Models |
|------|--------|
| `src/mcp/models/fact_check.py` | `FactCheck` — raw result from a FAISS retriever. |
| `src/mcp/models/rq1_data.py` | `RQ1Input`, `FactCheckAnnotation`, `RQ1Annotations` — RQ1 agent I/O. |
| `src/mcp/models/rq2_data.py` | `RQ2Verdict` (verdict, explanation, sources), `Reformulator` (subclaims). |
| `src/mcp/models/rq2_formatter.py` | `EDMOArticle` — final output (title, summary, analysis, conclusion). |
| `src/mcp/models/graph_result.py` | `GraphResult` — knowledge graph triple (subject, predicate, object, confidence). |
| `src/mcp/models/langsearch_result.py` | `LangSearchResult` — web search result (url, date, name, summary). |
| `src/mcp/models/extracted_entity.py` | `ExtractedEntity` — entity from claim. |

### Configuration

| File | Purpose |
|------|---------|
| `src/core/settings.py` | `Settings` (pydantic-settings) — loads `OPENAI_API_KEY` and `LLM_MODEL` from `.env`. |
| `src/core/llm.py` | `llm()` factory — returns a configured `ChatOpenAI` instance. |
| `src/config/paths.py` | `DATA_ROOT` — resolves the data directory from `DATA_ROOT` env var or defaults to `./data`. |

### Offline Scripts

| File | Purpose |
|------|---------|
| `offline_scripts/build_index.py` | Reads raw dataset files, generates embeddings, builds FAISS indexes, and populates SQLite metadata DBs. |
| `offline_scripts/create_db.py` | Creates the SQLite database schema (run before `build_index.py`). |

### Tests

| File | Purpose |
|------|---------|
| `src/tests/test_rq1_agent.py` | Unit/integration tests for the RQ1 agent. |
| `src/tests/test_rq2_agent.py` | Unit/integration tests for the RQ2 agent. |
| `src/tests/orchestrator_test.py` | Tests for the orchestrator node. |
| `src/tests/test_langsearch.py` | Tests for the LangSearch web search retriever. |
| `src/tests/test_entity_retrieval.py` | Tests for entity extraction and knowledge graph retrieval. |

---

## Data Flow

### Graph State

```
MessagesState
├── claim: str                        # current claim being checked
├── rq1_results: List[FactCheckAnnotation]   # filtered results from RQ1
├── rq2_results: RQ2Verdict           # verdict from RQ2
├── formatter_results: EDMOArticle    # final article
└── reformulator_claims: List[str]    # sub-claims if RQ1 returned nothing
```

### Routing Logic (`src/graph/routing.py`)

After RQ1 runs:
- If `rq1_results` is empty **and** `reformulator_claims` is also empty → go to **Reformulator**
- Otherwise → go to **RQ2**

This means the Reformulator fires at most once: if sub-claims also yield no results, the pipeline proceeds to RQ2 anyway.

---

## Setup and Running

### Prerequisites

- Python 3.10+
- An OpenAI API key with access to `text-embedding-3-small` and your chosen chat model
- A LangSearch API key (for web search fallback in RQ2)
- Pre-built FAISS indexes and SQLite databases in the `data/` directory (see [Offline Index Building](#offline-index-building))

### 1. Install Dependencies

```bash
python -m venv venv

# Linux/macOS
source venv/bin/activate

# Windows
venv\Scripts\activate

pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and fill in all values (see [Environment Variables](#environment-variables)).

### 3. Start the MCP Server

The MCP server must be running before the pipeline is started. Run this in a **separate terminal**:

```bash
python -m src.mcp.server
```

The server starts on `http://localhost:8000` by default (streamable-http transport).

### 4. Run the Fact-Checking Pipeline

```bash
python -m src.main
```

When prompted, enter one or more claims in plain text. The system will extract claims, run them through the pipeline, and print the EDMO articles.

Example:
```
Enter claim(s): The Eiffel Tower is located in Berlin and was built in 1889.
```

### 5. Run Tests

Each test file is a standalone script:

```bash
python src/tests/test_rq1_agent.py
python src/tests/test_rq2_agent.py
python src/tests/orchestrator_test.py
python src/tests/test_langsearch.py
python src/tests/test_entity_retrieval.py
```

> The MCP server must be running for tests that invoke agents.

---

## Environment Variables

All variables go in `.env` in the project root.

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENAI_API_KEY` | Yes | OpenAI API key. Used for embeddings (`text-embedding-3-small`) and chat completions. |
| `LLM_MODEL` | Yes | OpenAI model name for agents, e.g. `gpt-4o` or `gpt-4-turbo`. |
| `MCP_SERVER_URL` | Yes | Full URL of the running MCP server, e.g. `http://localhost:8000/mcp`. |
| `MCP_API_TOKEN` | Yes | Bearer token used to authenticate requests to the MCP server. Set the same value in both server and client environments. |
| `DATA_ROOT` | No | Absolute path to the `data/` directory. Defaults to `./data` relative to the working directory. |
| `LANGSEARCH_API_KEY` | Yes | API key for the LangSearch web search service. |
| `LANGSEARCH_WEBSEARCH_URL` | Yes | Endpoint URL for the LangSearch web search API. |

---

## Offline Index Building

The FAISS indexes and SQLite databases in `data/` are **not** built automatically. They must be created once from the raw dataset files before the system can run.

### Required raw files (place alongside `offline_scripts/` or update paths in the script)

| Dataset | Raw File | Format |
|---------|----------|--------|
| ClaimReview | `claim_reviews.json` | JSON array |
| EDMO | `fact-checks.csv` | CSV with columns: Claims, Headline, Summary, URL |
| FEVER | `train_processed.jsonl` | JSONL with fields: claim, label, evidence |

### Step 1 — Create database schemas

```bash
python offline_scripts/create_db.py
```

This creates the SQLite `.db` files in `data/claim_review/`, `data/edmo/`, and `data/fever/`.

### Step 2 — Build FAISS indexes

```bash
python offline_scripts/build_index.py
```

This reads the raw files, generates embeddings via OpenAI (`text-embedding-3-small`), populates the SQLite databases, and writes `.index` files.

> `OPENAI_API_KEY` must be set in `.env` before running these scripts. Embedding the full datasets consumes OpenAI API credits.

### Expected output in `data/`

```
data/
├── claim_review/
│   ├── claim_review_faiss.index
│   └── claim_review_metadata.db
├── edmo/
│   ├── edmo_faiss.index
│   └── edmo_metadata.db
└── fever/
    ├── fever_faiss.index
    └── fever_metadata.db
```

---

## Deployment Changes

When deploying to a server or container, the following must be updated.

### Environment Variables

Every value in `.env` must be reconfigured for the target environment. Key changes:

| Variable | What to change |
|----------|---------------|
| `MCP_SERVER_URL` | Change from `http://localhost:8000/mcp` to the actual server/container URL where the MCP server will be reachable from the pipeline process (e.g. `http://mcp-service:8000/mcp` in Docker Compose). |
| `MCP_API_TOKEN` | Set a strong, randomly generated secret. Must match on both the server and the client side. |
| `DATA_ROOT` | Set to the absolute path where the `data/` directory will be mounted or stored on the deployment machine. |
| `OPENAI_API_KEY` | Use a production key with sufficient quota. |
| `LANGSEARCH_API_KEY` / `LANGSEARCH_WEBSEARCH_URL` | Use production credentials. |

### MCP Server Transport

`src/mcp/server.py` runs with `transport="streamable-http"` which is correct for containerized/networked deployments. No code change is needed for this.

### MCP Authentication Middleware

The `AuthMiddleware` in `src/mcp/server.py` is **currently commented out**:

```python
# mcp.add_middleware(AuthMiddleware())
```

Before deploying to a public or shared network, enable it by uncommenting that line. This will require all MCP requests to carry a valid `Authorization: Bearer <MCP_API_TOKEN>` header. The client in `src/mcp/client.py` already sends this header.

### Data Directory

The FAISS indexes and SQLite databases must be present on the deployment machine. Options:

- **Mount a volume** containing the pre-built `data/` directory and set `DATA_ROOT` to its path.
- **Build indexes on the deployment machine** by running the offline scripts (requires the raw dataset files and OpenAI API access).

### MCP Server Port

The MCP server starts on the default FastMCP port. If you need to bind to a specific port (e.g. in a Docker container), adjust the `mcp.run()` call in `src/mcp/server.py`:

```python
mcp.run(transport="streamable-http", host="0.0.0.0", port=8000)
```

Expose and map that port in your `Dockerfile` or `docker-compose.yml` accordingly.

### LLM_MODEL

Verify the model name is available under the production OpenAI account and that the account has sufficient rate limits for the expected request volume.
