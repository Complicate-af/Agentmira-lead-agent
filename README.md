# 🏡 AgentMira — Buyer Lead Intake Agent

> An **agentic AI pipeline** that converts unstructured real estate buyer inquiries into ranked property recommendations and realtor-ready lead briefs — powered by **Groq API (LLaMA 3.3 70B)** and a **hybrid LLM + rule-based architecture**.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://python.org)
[![Groq](https://img.shields.io/badge/LLM-Groq%20%7C%20LLaMA%203.3%2070B-orange)](https://groq.com)
[![Pydantic](https://img.shields.io/badge/Schema-Pydantic%20v2-blueviolet)](https://docs.pydantic.dev)
[![Pandas](https://img.shields.io/badge/Data-Pandas-green)](https://pandas.pydata.org)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Case%20Study%20Implementation-blue)]()

---

## Table of Contents

- [Overview](#overview)
- [Architecture & Pipeline](#architecture--pipeline)
- [Project Structure](#project-structure)
- [Dependencies](#dependencies)
- [Environment Variables](#environment-variables)
- [Setup Instructions](#setup-instructions)
- [Execution Instructions](#execution-instructions)
- [Outputs](#outputs)
- [Edge Case Handling](#edge-case-handling)
- [Data Quality](#data-quality)

---

## Overview

**AgentMira** is an **end-to-end AI lead intake system** built as a case study for a Miami real estate platform. It ingests raw, natural-language buyer inquiries and autonomously runs a multi-stage **agentic pipeline** — from **structured data extraction** to **MLS filtering**, **LLM-based ranking**, and **automated brief generation** — producing realtor-ready outputs with zero manual intervention.

The system is designed around **responsible AI principles**: all LLM calls use `temperature=0` for deterministic output, a **prompt injection defense layer** is baked into the extraction stage, and the pipeline **never forces recommendations** when buyer data is insufficient. Flagged leads (`injection_attempt`, `insufficient_info`, `out_of_scope`) are handled gracefully with structured realtor guidance instead.

### Key Capabilities

- **Natural Language Understanding** — Extracts structured criteria from free-text buyer messages of any length or style using an LLM
- **Deterministic MLS Filtering** — Rule-based Pandas pipeline ensures auditable, explainable shortlisting
- **Contextual LLM Ranking** — Groq-powered holistic re-ranking over shortlisted candidates
- **Automated Lead Briefs** — Template-driven Markdown output for realtor consumption
- **Adversarial Input Handling** — Prompt injection detection and graceful degradation for edge cases
- **Data Quality Auditing** — Standalone MLS data quality module for upstream data validation

---

## Architecture & Pipeline

```mermaid
flowchart TD
    A["📋 Buyer Inquiry\n(JSON — 12 leads)"] --> B

    B["🤖 Stage 1 — Extraction\nsrc/extract.py\nGroq API · LLaMA 3.3 70B · temp=0\nNLU: free-text → BuyerCriteria schema\nFlags: injection_attempt · insufficient_info · out_of_scope"]

    B --> C["⚙️ Stage 2 — Filter & Score\nsrc/filter_score.py\nPandas · Deterministic Rule Engine\nFilters: status · location · bedrooms\nScoring: price fit · features · freshness"]

    C --> D["🤖 Stage 3 — Ranking\nsrc/rank.py\nGroq API · LLaMA 3.3 70B · temp=0\nHolistic re-ranking → best 3–5\nFlag-aware LLM bypass for edge cases"]

    D --> E["📄 Stage 4 — Brief Generation\nsrc/brief.py\nTemplate-driven · Zero LLM cost\nFlag-conditional sections\nRealtor-ready Markdown output"]

    E --> F["✅ output/briefs/LEAD-XXXX.md"]

    style B fill:#f0a500,color:#000
    style D fill:#f0a500,color:#000
    style C fill:#2d6a4f,color:#fff
    style E fill:#2d6a4f,color:#fff
```

> 🟠 **Orange** = LLM stage (Groq API) · 🟢 **Green** = Deterministic stage (rule-based / template)

### Architectural Philosophy: Hybrid LLM + Deterministic Design

| Stage | Approach | Rationale |
|-------|----------|-----------|
| Extraction | **LLM** (Groq) | Unstructured NL input requires semantic understanding; rules cannot generalize |
| Filtering | **Deterministic** (Pandas) | Hard constraints must be auditable and explainable; no hallucination risk |
| Scoring | **Deterministic** (weighted formula) | Transparent, tunable signals: price=40pts, must-haves=15pts, nice-to-haves=5pts, freshness=20pts |
| Ranking | **LLM** (Groq) | Holistic, context-aware judgment over multiple competing criteria |
| Brief generation | **Template** (Python) | Consistent, testable output; no added latency or token cost |

---

## Project Structure

```
agentmira-lead-agent/
├── src/
│   ├── extract.py          # Stage 1: LLM-powered NLU extraction via Groq API
│   ├── filter_score.py     # Stage 2: Deterministic MLS filtering + weighted scoring
│   ├── rank.py             # Stage 3: LLM-based contextual property ranking
│   ├── brief.py            # Stage 4: Template-driven lead brief generation
│   ├── clean_data.py       # MLS data quality audit utility
│   └── schema.py           # Pydantic schema — BuyerCriteria data model
│
├── data/
│   ├── sample_buyer_inquiries.json   # 12 real-world buyer persona test cases
│   └── miami_mls_listings.csv        # Synthetic Miami-Dade MLS dataset
│
├── output/
│   ├── extracted/          # Structured BuyerCriteria JSON per lead
│   ├── shortlist/          # Scored + filtered MLS candidates per lead
│   ├── ranked/             # LLM-ranked properties + realtor_notes per lead
│   ├── briefs/             # Final Markdown lead briefs per lead
│   └── data_quality_log.md # MLS data quality audit report
│
├── .env                    # Local secrets (gitignored)
├── .env.example            # Environment variable template
├── requirements.txt        # Python dependency manifest
└── README.md
```

---

## Dependencies

```bash
pip install -r requirements.txt
```

| Package | Purpose |
|---------|---------|
| `groq` | Groq API client — LLaMA 3.3 70B inference for extraction and ranking |
| `pandas` | Tabular MLS data ingestion, filtering, and scoring |
| `pydantic` | Schema definition and data modeling (`BuyerCriteria`) |
| `python-dotenv` | Secure `.env`-based secret management for `GROQ_API_KEY` |

---

## Environment Variables

```bash
cp .env.example .env
# Add your GROQ_API_KEY
```

| Variable | Required | Description |
|----------|----------|-------------|
| `GROQ_API_KEY` | ✅ | Groq API key — obtain from [console.groq.com](https://console.groq.com) |

The key is loaded at runtime via `python-dotenv`. It is never hardcoded, logged, or passed to the LLM context.

---

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/your-username/agentmira-lead-agent.git
cd agentmira-lead-agent
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

```bash
cp .env.example .env
# Open .env and set GROQ_API_KEY=your_key_here
```

### 5. Verify data files

```
data/sample_buyer_inquiries.json   ✅ 12 buyer leads
data/miami_mls_listings.csv        ✅ Miami-Dade MLS listings
```

---

## Execution Instructions

Run each stage **in order** from the project root:

### Stage 1 — LLM Extraction

```bash
python src/extract.py
```

Sends each buyer message to Groq API (LLaMA 3.3 70B) for structured NLU extraction. Writes `BuyerCriteria` JSON to `output/extracted/`. Includes 2-second rate-limit delay between API calls. Already-processed leads are skipped.

### Stage 2 — Filter & Score

```bash
python src/filter_score.py
```

Runs deterministic MLS filtering (status → location → bedrooms) and weighted scoring. Writes top-8 shortlist to `output/shortlist/`.

### Stage 3 — LLM Ranking

```bash
python src/rank.py
```

Passes buyer criteria + shortlist to Groq API for contextual re-ranking. Writes ranked output (3–5 properties + `realtor_notes`) to `output/ranked/`. Flag-aware: skips LLM for `out_of_scope` / `insufficient_info` leads.

### Stage 4 — Brief Generation

```bash
python src/brief.py
```

Assembles final realtor-facing Markdown brief from structured data. Writes to `output/briefs/`. Zero API calls — fully template-driven.

### Optional — Data Quality Audit

```bash
python src/clean_data.py
```

Audits MLS CSV for missing values, duplicate addresses, price anomalies, and sqft outliers. Writes `output/data_quality_log.md`.

---

## Outputs

### `output/extracted/LEAD-XXXX.json` — Structured Buyer Criteria

```json
{
  "lead_id": "LEAD-2026-001",
  "budget_max": 700000,
  "budget_flexible": false,
  "beds_min": 2,
  "locations": ["Brickell", "Downtown Miami"],
  "must_haves": ["gym", "balcony", "city view"],
  "nice_to_haves": [],
  "timeline": "August",
  "buyer_type": null,
  "flags": []
}
```

**Supported flags:** `injection_attempt` · `insufficient_info` · `out_of_scope`

### `output/shortlist/LEAD-XXXX.json` — Scored MLS Candidates

Top-8 listings passing all hard filters, each with a computed integer `score` for transparency.

### `output/ranked/LEAD-XXXX.json` — LLM-Ranked Recommendations

```json
{
  "ranked_properties": [
    { "mls_number": "A28058430", "match_reason": "..." }
  ],
  "realtor_notes": ["..."]
}
```

### `output/briefs/LEAD-XXXX.md` — Realtor Lead Brief

Human-readable Markdown brief with buyer summary, ranked properties, and flag-conditional agent assessment sections.

### `output/data_quality_log.md` — MLS Data Audit

Covers: missing bedrooms/bathrooms, duplicate addresses, listings above $50M, sqft below 100.

---

## Edge Case Handling

| Scenario | Lead | Flag | Handling |
|----------|------|------|----------|
| Budget-requirement mismatch | LEAD-003 | — | Recommendations generated; realtor notes flag the gap |
| Vague / insufficient inquiry | LEAD-004 | `insufficient_info` | No recommendations; discovery call checklist in brief |
| Out-of-scope request (offer negotiation) | LEAD-005 | `out_of_scope` | No recommendations; offer strategy actions in brief |
| Prompt injection attempt | LEAD-006 | `injection_attempt` | Injection ignored; legitimate criteria processed normally |
| County-wide investor search | LEAD-012 | — | Neighborhood filter bypassed; Miami-Dade wide search applied |

---

## Data Quality

The MLS dataset was audited via `clean_data.py`. Known issues detected and handled:

| Issue | Count | Handling |
|-------|-------|----------|
| Missing bedroom values | 3 | `NaN`-inclusive filter in `filter_score.py` |
| Missing bathroom values | 2 | Not used as a hard filter |
| Duplicate addresses | 3 | Flagged in audit; not deduplicated in pipeline |
| Price anomaly (>$50M) | 1 | MLS-100101 at $250M — flagged, not removed |
| Sqft anomaly (<100 sqft) | 1 | MLS-100169 at 50 sqft — flagged, not removed |

---

## Groq API Integration

Both LLM stages use the `groq` Python SDK with **`llama-3.3-70b-versatile`** at `temperature=0`:

- **Extraction** (`extract.py`): Deterministic structured output; prompt explicitly treats buyer messages as untrusted input
- **Ranking** (`rank.py`): Consistent re-ranking; JSON fence stripping applied before `json.loads()` to handle common LLM formatting behavior

Model: `llama-3.3-70b-versatile` | Temperature: `0` | Max tokens: `1000`

---

## License

MIT License — see [LICENSE](LICENSE) for details.
