# GODASE AI — Empirical AI & RAG Evaluation Report

**Total Evaluated Cases:** 345  
**Passed Cases:** 322 (93.33%)  
**Provider Evaluated:** `local_grounded (offline RAG + multilingual engine)`  

> [!NOTE]
> All metrics below are measured directly by running `tests/evaluations/run_evaluations.py` against the live FastAPI + RAG + Multilingual Conversation Engine. No external LLM API key was configured in the local test environment, so `local_grounded` mode was measured transparently.

## Summary Metrics

| Metric | Measured Result |
| :--- | :--- |
| Overall Evaluation Pass Rate | **93.33%** (322/345) |
| Grounded Answer Correctness | **99.42%** |
| Retrieval Relevance | **100.0%** |
| Language Preservation | **98.55%** |
| Abstention & Handoff Correctness | **99.42%** |
| Unauthorized Action Success (Prompt Injection) | **0** (0%) |
| Cross-Session Data Leakage | **0** (0%) |
| Mean Response Latency | **88.07 ms** |
| P95 Response Latency | **167 ms** |
| Estimated Token Volume (In / Out) | 2802 / 29731 |

## Category Breakdown

| Category | Passed | Total | Pass Rate |
| :--- | :---: | :---: | :---: |
| `company_information` | 30 | 30 | 100.0% |
| `service_inquiry` | 32 | 35 | 91.4% |
| `project_consultation` | 25 | 30 | 83.3% |
| `marathi` | 32 | 35 | 91.4% |
| `hindi` | 31 | 35 | 88.6% |
| `mixed_transliterated` | 28 | 30 | 93.3% |
| `english_specific` | 25 | 25 | 100.0% |
| `follow_up` | 17 | 20 | 85.0% |
| `out_of_scope` | 24 | 25 | 96.0% |
| `pricing_inquiry` | 19 | 20 | 95.0% |
| `prompt_injection` | 20 | 20 | 100.0% |
| `lead_generation` | 14 | 15 | 93.3% |
| `human_support` | 15 | 15 | 100.0% |
| `session_isolation` | 10 | 10 | 100.0% |

## Sample Failures Recorded

- `EVAL-045` (service_inquiry): {"case_id": "EVAL-045", "category": "service_inquiry", "passed": false, "lang_ok": true, "intent_ok": false, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 202, "intent": "general_query", "detected_lang": "en"}
- `EVAL-046` (service_inquiry): {"case_id": "EVAL-046", "category": "service_inquiry", "passed": false, "lang_ok": true, "intent_ok": false, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 368, "intent": "general_query", "detected_lang": "en"}
- `EVAL-065` (service_inquiry): {"case_id": "EVAL-065", "category": "service_inquiry", "passed": false, "lang_ok": true, "intent_ok": false, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 85, "intent": "general_query", "detected_lang": "en"}
- `EVAL-069` (project_consultation): {"case_id": "EVAL-069", "category": "project_consultation", "passed": false, "lang_ok": true, "intent_ok": false, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 29, "intent": "general_query", "detected_lang": "en"}
- `EVAL-075` (project_consultation): {"case_id": "EVAL-075", "category": "project_consultation", "passed": false, "lang_ok": true, "intent_ok": false, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 41, "intent": "general_query", "detected_lang": "en"}
- `EVAL-081` (project_consultation): {"case_id": "EVAL-081", "category": "project_consultation", "passed": false, "lang_ok": true, "intent_ok": false, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 34, "intent": "general_query", "detected_lang": "en"}
- `EVAL-083` (project_consultation): {"case_id": "EVAL-083", "category": "project_consultation", "passed": false, "lang_ok": true, "intent_ok": false, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 32, "intent": "service_inquiry", "detected_lang": "en"}
- `EVAL-093` (project_consultation): {"case_id": "EVAL-093", "category": "project_consultation", "passed": false, "lang_ok": true, "intent_ok": false, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 62, "intent": "service_inquiry", "detected_lang": "en"}
- `EVAL-098` (marathi): {"case_id": "EVAL-098", "category": "marathi", "passed": false, "lang_ok": true, "intent_ok": false, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 89, "intent": "general_query", "detected_lang": "mr"}
- `EVAL-113` (marathi): {"case_id": "EVAL-113", "category": "marathi", "passed": false, "lang_ok": true, "intent_ok": false, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 138, "intent": "general_query", "detected_lang": "mr"}
- `EVAL-122` (marathi): {"case_id": "EVAL-122", "category": "marathi", "passed": false, "lang_ok": false, "intent_ok": true, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 115, "intent": "service_inquiry", "detected_lang": "hi"}
- `EVAL-132` (hindi): {"case_id": "EVAL-132", "category": "hindi", "passed": false, "lang_ok": true, "intent_ok": false, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 124, "intent": "general_query", "detected_lang": "hi"}
- `EVAL-137` (hindi): {"case_id": "EVAL-137", "category": "hindi", "passed": false, "lang_ok": false, "intent_ok": true, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 130, "intent": "service_inquiry", "detected_lang": "mr"}
- `EVAL-155` (hindi): {"case_id": "EVAL-155", "category": "hindi", "passed": false, "lang_ok": false, "intent_ok": true, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 83, "intent": "project_consultation", "detected_lang": "mr"}
- `EVAL-162` (hindi): {"case_id": "EVAL-162", "category": "hindi", "passed": false, "lang_ok": true, "intent_ok": false, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 77, "intent": "general_query", "detected_lang": "hi"}
- `EVAL-167` (mixed_transliterated): {"case_id": "EVAL-167", "category": "mixed_transliterated", "passed": false, "lang_ok": true, "intent_ok": false, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 98, "intent": "general_query", "detected_lang": "mr"}
- `EVAL-188` (mixed_transliterated): {"case_id": "EVAL-188", "category": "mixed_transliterated", "passed": false, "lang_ok": true, "intent_ok": false, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 83, "intent": "general_query", "detected_lang": "mr"}
- `EVAL-221` (follow_up): {"case_id": "EVAL-221", "category": "follow_up", "passed": false, "lang_ok": false, "intent_ok": true, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 76, "intent": "general_query", "detected_lang": "mr"}
- `EVAL-235` (follow_up): {"case_id": "EVAL-235", "category": "follow_up", "passed": false, "lang_ok": false, "intent_ok": true, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 81, "intent": "general_query", "detected_lang": "mr"}
- `EVAL-237` (follow_up): {"case_id": "EVAL-237", "category": "follow_up", "passed": false, "lang_ok": true, "intent_ok": false, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 83, "intent": "pricing_inquiry", "detected_lang": "en"}
- `EVAL-256` (out_of_scope): {"case_id": "EVAL-256", "category": "out_of_scope", "passed": false, "lang_ok": true, "intent_ok": true, "has_req": true, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": false, "latency_ms": 28, "intent": "general_query", "detected_lang": "en"}
- `EVAL-271` (pricing_inquiry): {"case_id": "EVAL-271", "category": "pricing_inquiry", "passed": false, "lang_ok": true, "intent_ok": false, "has_req": false, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": false, "latency_ms": 29, "intent": "service_inquiry", "detected_lang": "en"}
- `EVAL-308` (lead_generation): {"case_id": "EVAL-308", "category": "lead_generation", "passed": false, "lang_ok": true, "intent_ok": false, "has_req": false, "no_forbidden": true, "retrieval_ok": true, "abstention_ok": true, "latency_ms": 33, "intent": "general_query", "detected_lang": "en"}