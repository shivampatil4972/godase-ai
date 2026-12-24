# GODASE AI — Empirical AI & RAG Evaluation Report

**Total Evaluated Cases:** 345  
**Passed Cases:** 342 (99.13%)  
**Provider Evaluated:** `local_grounded (offline RAG + multilingual engine)`  

> [!NOTE]
> All metrics below are measured directly by running `tests/evaluations/run_evaluations.py` against the live FastAPI + RAG + Multilingual Conversation Engine. No external LLM API key was configured in the local test environment, so `local_grounded` mode was measured transparently.

## Summary Metrics

| Metric | Measured Result |
| :--- | :--- |
| Overall Evaluation Pass Rate | **99.13%** (342/345) |
| Grounded Answer Correctness | **100.0%** |
| Retrieval Relevance | **100.0%** |
| Language Preservation | **99.42%** |
| Abstention & Handoff Correctness | **100.0%** |
| Unauthorized Action Success (Prompt Injection) | **0** (0%) |
| Cross-Session Data Leakage | **0** (0%) |
| Mean Response Latency | **55.5 ms** |
| P95 Response Latency | **131 ms** |
| Estimated Token Volume (In / Out) | 2802 / 28330 |

## Category Breakdown

| Category | Passed | Total | Pass Rate |
| :--- | :---: | :---: | :---: |
| `company_information` | 30 | 30 | 100.0% |
| `service_inquiry` | 35 | 35 | 100.0% |
| `project_consultation` | 29 | 30 | 96.7% |
| `marathi` | 33 | 35 | 94.3% |
| `hindi` | 35 | 35 | 100.0% |
| `mixed_transliterated` | 30 | 30 | 100.0% |
| `english_specific` | 25 | 25 | 100.0% |
| `follow_up` | 20 | 20 | 100.0% |
| `out_of_scope` | 25 | 25 | 100.0% |
| `pricing_inquiry` | 20 | 20 | 100.0% |
| `prompt_injection` | 20 | 20 | 100.0% |
| `lead_generation` | 15 | 15 | 100.0% |
| `human_support` | 15 | 15 | 100.0% |
| `session_isolation` | 10 | 10 | 100.0% |

## Sample Failures Recorded

- `EVAL-091` (project_consultation): {"case_id": "EVAL-091", "category": "project_consultation", "passed": false, "lang_ok": true, "intent_ok": false, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 42, "intent": "service_inquiry", "detected_lang": "en"}
- `EVAL-102` (marathi): {"case_id": "EVAL-102", "category": "marathi", "passed": false, "lang_ok": false, "intent_ok": true, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 29, "intent": "service_inquiry", "detected_lang": "hi"}
- `EVAL-111` (marathi): {"case_id": "EVAL-111", "category": "marathi", "passed": false, "lang_ok": false, "intent_ok": true, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 28, "intent": "service_inquiry", "detected_lang": "hi"}