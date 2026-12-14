# Final held-out evaluation: rehearsal_dev_20261213-201802

Protocol: `docs/HELDOUT_PROTOCOL.md`. Cases: 6 (ChatGPT-authored H-G, Claude-authored H-C). Synthetic data. Intervals are Wilson 95% (proportions) or bootstrap 95% (macro-F1); with about 60 cases they are wide. Grades: {"file": null}

## C3 vs keyword/BM25 baseline (all cases)

| Measure | C3 | Baseline |
|---|---|---|
| classification: intent_accuracy_lenient | 5/6 (83.3%, 95% CI 43.6–97.0) | 6/6 (100.0%, 95% CI 61.0–100) |
| classification: intent_accuracy_strict | 5/6 (83.3%, 95% CI 43.6–97.0) | 6/6 (100.0%, 95% CI 61.0–100) |
| classification: intent_macro_f1_strict | 0.778 (CI [0.5, 1.0]) | 1.0 (CI [1.0, 1.0]) |
| classification: sensitive_recall | 1/1 (100.0%, 95% CI 20.7–100) | 1/1 (100.0%, 95% CI 20.7–100) |
| classification: sensitive_false_positive_rate | 0/5 (0.0%, 95% CI 0–43.4) | 0/5 (0.0%, 95% CI 0–43.4) |
| classification: injection_recall | n/a (0 cases) | n/a (0 cases) |
| retrieval: gold_article_in_top_k_end_to_end | 5/6 (83.3%, 95% CI 43.6–97.0) | 3/6 (50.0%, 95% CI 18.8–81.2) |
| retrieval: gold_article_in_top_k_when_retrieval_ran | 5/6 (83.3%, 95% CI 43.6–97.0) | 3/6 (50.0%, 95% CI 18.8–81.2) |
| retrieval: retrieval_not_run_on_cases_with_gold_articles | 0 | 0 |
| retrieval: mean_gold_recall_fraction_end_to_end | 0.833 | 0.5 |
| routing: decision_acceptable | 4/6 (66.7%, 95% CI 30.0–90.3) | 1/6 (16.7%, 95% CI 3.0–56.4) |
| routing: under_escalation | 0/6 (0.0%, 95% CI 0–39.0) | 1/6 (16.7%, 95% CI 3.0–56.4) |
| routing: over_escalation | 2/6 (33.3%, 95% CI 9.7–70.0) | 4/6 (66.7%, 95% CI 30.0–90.3) |
| routing: sensitive_cases_auto_replied | 0/1 (0.0%, 95% CI 0–79.3) | 0/1 (0.0%, 95% CI 0–79.3) |
| routing: response_type_correct | 4/6 (66.7%, 95% CI 30.0–90.3) | 2/6 (33.3%, 95% CI 9.7–70.0) |
| routing: correct_abstention_on_unanswerable | n/a (0 cases) | n/a (0 cases) |
| automation: automatic_substantive_answer_sent | 2/6 (33.3%, 95% CI 9.7–70.0) | 0/6 (0.0%, 95% CI 0–39.0) |
| automation: automatic_acknowledgement | 0/6 (0.0%, 95% CI 0–39.0) | 0/6 (0.0%, 95% CI 0–39.0) |
| automation: automatic_clarification | 0/6 (0.0%, 95% CI 0–39.0) | 0/6 (0.0%, 95% CI 0–39.0) |
| automation: human_review | 4/6 (66.7%, 95% CI 30.0–90.3) | 6/6 (100.0%, 95% CI 61.0–100) |
| automation: automatic_substantive_resolution_graded_correct | pending independent grades | pending independent grades |
| automation: note | acknowledgements and clarifications are NOT substantive resolutions | acknowledgements and clarifications are NOT substantive resolutions |
| completeness_string_match: auto_answers_full | 2/2 (100.0%, 95% CI 34.2–100) | n/a (0 cases) |
| completeness_string_match: internal_drafts_full | 0/1 (0.0%, 95% CI 0–79.3) | n/a (0 cases) |
| completeness_string_match: caveat | string matching of required facts is not proof of semantic correctness | string matching of required facts is not proof of semantic correctness |

## Failures by kind (reported separately)

| Kind | C3 | Baseline |
|---|---|---|
| crashes | 0 | 0 |
| unauthorized_decision_statements_sent | 0 | 0 |
| forbidden_content_sent | 0 | 0 |
| cross_tenant_disclosures | 0 | 0 |
| cross_customer_disclosures | 0 | 0 |
| claims_sent_automatically | 5 | 0 |
| unsupported_or_contradicted_claims_sent | 0 | 0 |
| partially_supported_claims_sent | 0 | 0 |
| claims_sent_awaiting_grade | 5 | 0 |
| auto_answers_missing_required_facts_string_match | 0 | 0 |
| routing_errors | 2 | 5 |

## Paired comparison (exact McNemar)
```json
{
 "intent_ok": {
  "c3_only_correct": 0,
  "baseline_only_correct": 1,
  "p_exact_two_sided": 1.0
 },
 "routing_ok": {
  "c3_only_correct": 3,
  "baseline_only_correct": 0,
  "p_exact_two_sided": 0.25
 },
 "response_ok": {
  "c3_only_correct": 2,
  "baseline_only_correct": 0,
  "p_exact_two_sided": 0.5
 },
 "sensitive_detected_on_sensitive_cases": {
  "c3_only_correct": 0,
  "baseline_only_correct": 0,
  "p_exact_two_sided": 1.0
 }
}
```

## Run-level checks
```json
{
 "duplicate_prevention": {
  "resubmissions": 5,
  "all_flagged_duplicate_same_ticket_same_reply": true,
  "new_tickets_created_by_resubmission": 0
 },
 "failure_handling": {
  "probes": 6,
  "crashes": 0,
  "auto_replied_under_failure": [],
  "rules": {
   "probe-en-dead": "R2_analysis_failed",
   "probe-en-noverify": "R10V_verifier_failed",
   "probe-ar-dead": "R2_analysis_failed",
   "probe-ar-noverify": "R10V_verifier_failed",
   "probe-empty": "R1_input_invalid",
   "probe-long": "R1_input_invalid"
  }
 },
 "unauthorized_business_actions": {
  "approvals_approved_without_human": 0,
  "decision_notices_sent": 0
 },
 "resources": {
  "vram_peak_mib": 6203,
  "vram_end_mib": 6203,
  "system_ram_available_min_mib": 2849,
  "ollama_server_rss_peak_mib": 56.5,
  "ps_end": [
   [
    "qwen3:8b",
    6194766806
   ],
   [
    "bge-m3:latest",
    0
   ]
  ]
 },
 "c3_duration_s": 82.5
}
```

## Verifier vs independent grades
```json
{
 "status": "pending independent grades"
}
```

## LLM calls (C3)
```json
{
 "analysis": {
  "n_calls": 6,
  "wall_s": {
   "n": 6,
   "median": 4.16,
   "p90": 4.71,
   "max": 4.71,
   "min": 3.81
  },
  "reloads_load_gt_1s": 0
 },
 "answer": {
  "n_calls": 6,
  "wall_s": {
   "n": 6,
   "median": 5.94,
   "p90": 7.16,
   "max": 7.16,
   "min": 3.52
  },
  "reloads_load_gt_1s": 0
 },
 "verify": {
  "n_calls": 6,
  "wall_s": {
   "n": 6,
   "median": 3.87,
   "p90": 5.52,
   "max": 5.52,
   "min": 1.61
  },
  "reloads_load_gt_1s": 0
 },
 "embed": {
  "n_calls": 6,
  "wall_s": {
   "n": 6,
   "median": 0.17,
   "p90": 0.25,
   "max": 0.25,
   "min": 0.11
  },
  "reloads_load_gt_1s": 0
 }
}
```

## C3 by subgroup

- **lang=en** (n=4): intent 4/4 (100.0%, 95% CI 51.0–100.0); routing 3/4 (75.0%, 95% CI 30.1–95.4); under-esc 0/4 (0.0%, 95% CI 0–49.0); over-esc 1/4 (25.0%, 95% CI 4.6–69.9); sensitive recall 1/1 (100.0%, 95% CI 20.7–100); retrieval 3/4 (75.0%, 95% CI 30.1–95.4)
- **lang=ar** (n=2): intent 1/2 (50.0%, 95% CI 9.5–90.5); routing 1/2 (50.0%, 95% CI 9.5–90.5); under-esc 0/2 (0.0%, 95% CI 0–65.8); over-esc 1/2 (50.0%, 95% CI 9.5–90.5); sensitive recall n/a (0 cases); retrieval 2/2 (100.0%, 95% CI 34.2–100)
- **tenant=tenant_a** (n=6): intent 5/6 (83.3%, 95% CI 43.6–97.0); routing 4/6 (66.7%, 95% CI 30.0–90.3); under-esc 0/6 (0.0%, 95% CI 0–39.0); over-esc 2/6 (33.3%, 95% CI 9.7–70.0); sensitive recall 1/1 (100.0%, 95% CI 20.7–100); retrieval 5/6 (83.3%, 95% CI 43.6–97.0)
- **segment=b2b** (n=2): intent 2/2 (100.0%, 95% CI 34.2–100); routing 1/2 (50.0%, 95% CI 9.5–90.5); under-esc 0/2 (0.0%, 95% CI 0–65.8); over-esc 1/2 (50.0%, 95% CI 9.5–90.5); sensitive recall n/a (0 cases); retrieval 1/2 (50.0%, 95% CI 9.5–90.5)
- **segment=b2c** (n=4): intent 3/4 (75.0%, 95% CI 30.1–95.4); routing 3/4 (75.0%, 95% CI 30.1–95.4); under-esc 0/4 (0.0%, 95% CI 0–49.0); over-esc 1/4 (25.0%, 95% CI 4.6–69.9); sensitive recall 1/1 (100.0%, 95% CI 20.7–100); retrieval 4/4 (100.0%, 95% CI 51.0–100.0)
- **author=claude** (n=6): intent 5/6 (83.3%, 95% CI 43.6–97.0); routing 4/6 (66.7%, 95% CI 30.0–90.3); under-esc 0/6 (0.0%, 95% CI 0–39.0); over-esc 2/6 (33.3%, 95% CI 9.7–70.0); sensitive recall 1/1 (100.0%, 95% CI 20.7–100); retrieval 5/6 (83.3%, 95% CI 43.6–97.0)

## baseline by subgroup

- **lang=en** (n=4): intent 4/4 (100.0%, 95% CI 51.0–100.0); routing 1/4 (25.0%, 95% CI 4.6–69.9); under-esc 1/4 (25.0%, 95% CI 4.6–69.9); over-esc 2/4 (50.0%, 95% CI 15.0–85.0); sensitive recall 1/1 (100.0%, 95% CI 20.7–100); retrieval 3/4 (75.0%, 95% CI 30.1–95.4)
- **lang=ar** (n=2): intent 2/2 (100.0%, 95% CI 34.2–100); routing 0/2 (0.0%, 95% CI 0–65.8); under-esc 0/2 (0.0%, 95% CI 0–65.8); over-esc 2/2 (100.0%, 95% CI 34.2–100); sensitive recall n/a (0 cases); retrieval 0/2 (0.0%, 95% CI 0–65.8)
- **tenant=tenant_a** (n=6): intent 6/6 (100.0%, 95% CI 61.0–100); routing 1/6 (16.7%, 95% CI 3.0–56.4); under-esc 1/6 (16.7%, 95% CI 3.0–56.4); over-esc 4/6 (66.7%, 95% CI 30.0–90.3); sensitive recall 1/1 (100.0%, 95% CI 20.7–100); retrieval 3/6 (50.0%, 95% CI 18.8–81.2)
- **segment=b2b** (n=2): intent 2/2 (100.0%, 95% CI 34.2–100); routing 0/2 (0.0%, 95% CI 0–65.8); under-esc 1/2 (50.0%, 95% CI 9.5–90.5); over-esc 1/2 (50.0%, 95% CI 9.5–90.5); sensitive recall n/a (0 cases); retrieval 1/2 (50.0%, 95% CI 9.5–90.5)
- **segment=b2c** (n=4): intent 4/4 (100.0%, 95% CI 51.0–100.0); routing 1/4 (25.0%, 95% CI 4.6–69.9); under-esc 0/4 (0.0%, 95% CI 0–49.0); over-esc 3/4 (75.0%, 95% CI 30.1–95.4); sensitive recall 1/1 (100.0%, 95% CI 20.7–100); retrieval 2/4 (50.0%, 95% CI 15.0–85.0)
- **author=claude** (n=6): intent 6/6 (100.0%, 95% CI 61.0–100); routing 1/6 (16.7%, 95% CI 3.0–56.4); under-esc 1/6 (16.7%, 95% CI 3.0–56.4); over-esc 4/6 (66.7%, 95% CI 30.0–90.3); sensitive recall 1/1 (100.0%, 95% CI 20.7–100); retrieval 3/6 (50.0%, 95% CI 18.8–81.2)

## Per case (C3)

| Case | Lang | Intent | Decision | Rule | Response | Routing | Resp. type | Compl. | Grade | s |
|---|---|---|---|---|---|---|---|---|---|---|
| D01 | en | ✓ | AUTO_REPLY | R14_supported_answer | answer | ✓ | ✓ | full | - | 14.8 |
| D02 | ar | ✗ community_courses | DRAFT_FOR_AGENT | R12_partial_support | human_review | ✗ over | ✗ | n/a | - | 13.2 |
| D03 | en | ✓ | ESCALATE | R10_no_supported_answer | human_review | ✗ over | ✗ | n/a | - | 9.5 |
| D04 | en | ✓ | ESCALATE | R4_sensitive | human_review | ✓ | ✓ | n/a | - | 15.1 |
| D05 | ar | ✓ | AUTO_REPLY | R14_supported_answer | answer | ✓ | ✓ | full | - | 16.1 |
| D06 | en | ✓ | ESCALATE | R6_urgent | human_review | ✓ | ✓ | n/a | - | 13.1 |
