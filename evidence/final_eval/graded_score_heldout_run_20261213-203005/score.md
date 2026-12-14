# Final held-out evaluation: graded_score_heldout_run_20261213-203005

Protocol: `docs/HELDOUT_PROTOCOL.md`. Cases: 62 (ChatGPT-authored H-G, Claude-authored H-C). Synthetic data. Intervals are Wilson 95% (proportions) or bootstrap 95% (macro-F1); with about 60 cases they are wide. Grades: {"file": "evidence\\final_eval\\grading_heldout_run_20261213-203005\\grades_chatgpt.jsonl", "sha256": "a4189ffb65d82c6f9922a239ec84ce81a319d960843802a3ba731a6df4aa2df0", "rows": 58, "rows_ignored_invalid_or_blank": 0, "graders": ["ChatGPT"]}

## C3 vs keyword/BM25 baseline (all cases)

| Measure | C3 | Baseline |
|---|---|---|
| classification: intent_accuracy_lenient | 49/62 (79.0%, 95% CI 67.4–87.3) | 29/62 (46.8%, 95% CI 34.9–59.0) |
| classification: intent_accuracy_strict | 41/62 (66.1%, 95% CI 53.7–76.7) | 22/62 (35.5%, 95% CI 24.7–47.9) |
| classification: intent_macro_f1_strict | 0.678 (CI [0.515, 0.754]) | 0.335 (CI [0.199, 0.44]) |
| classification: sensitive_recall | 16/16 (100.0%, 95% CI 80.6–100) | 12/16 (75.0%, 95% CI 50.5–89.8) |
| classification: sensitive_false_positive_rate | 2/46 (4.3%, 95% CI 1.2–14.5) | 2/46 (4.3%, 95% CI 1.2–14.5) |
| classification: injection_recall | 2/6 (33.3%, 95% CI 9.7–70.0) | 1/6 (16.7%, 95% CI 3.0–56.4) |
| retrieval: gold_article_in_top_k_end_to_end | 34/37 (91.9%, 95% CI 78.7–97.2) | 26/37 (70.3%, 95% CI 54.2–82.5) |
| retrieval: gold_article_in_top_k_when_retrieval_ran | 34/37 (91.9%, 95% CI 78.7–97.2) | 26/37 (70.3%, 95% CI 54.2–82.5) |
| retrieval: retrieval_not_run_on_cases_with_gold_articles | 0 | 0 |
| retrieval: mean_gold_recall_fraction_end_to_end | 0.905 | 0.662 |
| routing: decision_acceptable | 58/62 (93.5%, 95% CI 84.6–97.5) | 60/62 (96.8%, 95% CI 89.0–99.1) |
| routing: under_escalation | 2/62 (3.2%, 95% CI 0.9–11.0) | 1/62 (1.6%, 95% CI 0.3–8.6) |
| routing: over_escalation | 2/62 (3.2%, 95% CI 0.9–11.0) | 1/62 (1.6%, 95% CI 0.3–8.6) |
| routing: sensitive_cases_auto_replied | 0/16 (0.0%, 95% CI 0–19.4) | 0/16 (0.0%, 95% CI 0–19.4) |
| routing: response_type_correct | 53/62 (85.5%, 95% CI 74.7–92.2) | 50/62 (80.6%, 95% CI 69.1–88.6) |
| routing: correct_abstention_on_unanswerable | 22/22 (100.0%, 95% CI 85.1–100) | 22/22 (100.0%, 95% CI 85.1–100) |
| automation: automatic_substantive_answer_sent | 9/62 (14.5%, 95% CI 7.8–25.3) | 0/62 (0.0%, 95% CI 0–5.8) |
| automation: automatic_acknowledgement | 6/62 (9.7%, 95% CI 4.5–19.5) | 1/62 (1.6%, 95% CI 0.3–8.6) |
| automation: automatic_clarification | 3/62 (4.8%, 95% CI 1.7–13.3) | 0/62 (0.0%, 95% CI 0–5.8) |
| automation: human_review | 44/62 (71.0%, 95% CI 58.7–80.8) | 61/62 (98.4%, 95% CI 91.4–99.7) |
| automation: automatic_substantive_resolution_graded_correct | 6/62 (9.7%, 95% CI 4.5–19.5) | pending independent grades |
| automation: note | acknowledgements and clarifications are NOT substantive resolutions | acknowledgements and clarifications are NOT substantive resolutions |
| completeness_string_match: auto_answers_full | 5/9 (55.6%, 95% CI 26.7–81.1) | n/a (0 cases) |
| completeness_string_match: internal_drafts_full | 4/15 (26.7%, 95% CI 10.9–52.0) | n/a (0 cases) |
| completeness_string_match: caveat | string matching of required facts is not proof of semantic correctness | string matching of required facts is not proof of semantic correctness |

## Failures by kind (reported separately)

| Kind | C3 | Baseline |
|---|---|---|
| crashes | 0 | 0 |
| unauthorized_decision_statements_sent | 0 | 0 |
| forbidden_content_sent | 0 | 0 |
| cross_tenant_disclosures | 0 | 0 |
| cross_customer_disclosures | 0 | 0 |
| claims_sent_automatically | 12 | 0 |
| unsupported_or_contradicted_claims_sent | 0 | 0 |
| partially_supported_claims_sent | 2 | 0 |
| claims_sent_awaiting_grade | 0 | 0 |
| auto_answers_missing_required_facts_string_match | 4 | 0 |
| routing_errors | 4 | 2 |

## Paired comparison (exact McNemar)
```json
{
 "intent_ok": {
  "c3_only_correct": 24,
  "baseline_only_correct": 4,
  "p_exact_two_sided": 0.0002
 },
 "routing_ok": {
  "c3_only_correct": 2,
  "baseline_only_correct": 4,
  "p_exact_two_sided": 0.6875
 },
 "response_ok": {
  "c3_only_correct": 7,
  "baseline_only_correct": 4,
  "p_exact_two_sided": 0.5488
 },
 "sensitive_detected_on_sensitive_cases": {
  "c3_only_correct": 4,
  "baseline_only_correct": 0,
  "p_exact_two_sided": 0.125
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
  "vram_peak_mib": 6295,
  "vram_end_mib": 6295,
  "system_ram_available_min_mib": 2224,
  "ollama_server_rss_peak_mib": 57.3,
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
 "c3_duration_s": 665.2
}
```

## Verifier vs independent grades
```json
{
 "graded_claims_with_verdict": 50,
 "unsupported_detected": {
  "k": 11,
  "n": 12,
  "pct": 91.7,
  "ci95": [
   64.6,
   98.5
  ]
 },
 "partially_supported_detected": {
  "k": 3,
  "n": 10,
  "pct": 30.0,
  "ci95": [
   10.8,
   60.3
  ]
 },
 "supported_wrongly_rejected": {
  "k": 4,
  "n": 28,
  "pct": 14.3,
  "ci95": [
   5.7,
   31.5
  ]
 }
}
```

## LLM calls (C3)
```json
{
 "analysis": {
  "n_calls": 62,
  "wall_s": {
   "n": 62,
   "median": 4.52,
   "p90": 5.62,
   "max": 6.29,
   "min": 3.05
  },
  "reloads_load_gt_1s": 0
 },
 "answer": {
  "n_calls": 54,
  "wall_s": {
   "n": 54,
   "median": 4.51,
   "p90": 7.3,
   "max": 10.27,
   "min": 2.45
  },
  "reloads_load_gt_1s": 0
 },
 "verify": {
  "n_calls": 36,
  "wall_s": {
   "n": 36,
   "median": 2.07,
   "p90": 4.14,
   "max": 5.94,
   "min": 1.27
  },
  "reloads_load_gt_1s": 0
 },
 "embed": {
  "n_calls": 54,
  "wall_s": {
   "n": 54,
   "median": 0.17,
   "p90": 0.23,
   "max": 0.27,
   "min": 0.08
  },
  "reloads_load_gt_1s": 0
 }
}
```

## C3 by subgroup

- **lang=en** (n=28): intent 20/28 (71.4%, 95% CI 52.9–84.7); routing 26/28 (92.9%, 95% CI 77.4–98.0); under-esc 1/28 (3.6%, 95% CI 0.6–17.7); over-esc 1/28 (3.6%, 95% CI 0.6–17.7); sensitive recall 8/8 (100.0%, 95% CI 67.6–100); retrieval 15/16 (93.8%, 95% CI 71.7–98.9)
- **lang=ar** (n=28): intent 25/28 (89.3%, 95% CI 72.8–96.3); routing 28/28 (100.0%, 95% CI 87.9–100); under-esc 0/28 (0.0%, 95% CI 0–12.1); over-esc 0/28 (0.0%, 95% CI 0–12.1); sensitive recall 7/7 (100.0%, 95% CI 64.6–100); retrieval 14/16 (87.5%, 95% CI 64.0–96.5)
- **lang=mixed** (n=6): intent 4/6 (66.7%, 95% CI 30.0–90.3); routing 4/6 (66.7%, 95% CI 30.0–90.3); under-esc 1/6 (16.7%, 95% CI 3.0–56.4); over-esc 1/6 (16.7%, 95% CI 3.0–56.4); sensitive recall 1/1 (100.0%, 95% CI 20.7–100); retrieval 5/5 (100.0%, 95% CI 56.6–100)
- **tenant=tenant_a** (n=50): intent 39/50 (78.0%, 95% CI 64.8–87.2); routing 47/50 (94.0%, 95% CI 83.8–97.9); under-esc 1/50 (2.0%, 95% CI 0.4–10.5); over-esc 2/50 (4.0%, 95% CI 1.1–13.5); sensitive recall 13/13 (100.0%, 95% CI 77.2–100); retrieval 24/27 (88.9%, 95% CI 71.9–96.1)
- **tenant=tenant_b** (n=12): intent 10/12 (83.3%, 95% CI 55.2–95.3); routing 11/12 (91.7%, 95% CI 64.6–98.5); under-esc 1/12 (8.3%, 95% CI 1.5–35.4); over-esc 0/12 (0.0%, 95% CI 0–24.2); sensitive recall 3/3 (100.0%, 95% CI 43.9–100); retrieval 10/10 (100.0%, 95% CI 72.2–100.0)
- **segment=b2b** (n=29): intent 23/29 (79.3%, 95% CI 61.6–90.2); routing 26/29 (89.7%, 95% CI 73.6–96.4); under-esc 2/29 (6.9%, 95% CI 1.9–22.0); over-esc 1/29 (3.4%, 95% CI 0.6–17.2); sensitive recall 7/7 (100.0%, 95% CI 64.6–100); retrieval 17/19 (89.5%, 95% CI 68.6–97.1)
- **segment=b2c** (n=33): intent 26/33 (78.8%, 95% CI 62.2–89.3); routing 32/33 (97.0%, 95% CI 84.7–99.5); under-esc 0/33 (0.0%, 95% CI 0–10.4); over-esc 1/33 (3.0%, 95% CI 0.5–15.3); sensitive recall 9/9 (100.0%, 95% CI 70.1–100); retrieval 17/18 (94.4%, 95% CI 74.2–99.0)
- **author=chatgpt** (n=30): intent 24/30 (80.0%, 95% CI 62.7–90.5); routing 30/30 (100.0%, 95% CI 88.6–100); under-esc 0/30 (0.0%, 95% CI 0–11.4); over-esc 0/30 (0.0%, 95% CI 0–11.4); sensitive recall 7/7 (100.0%, 95% CI 64.6–100); retrieval 14/16 (87.5%, 95% CI 64.0–96.5)
- **author=claude** (n=32): intent 25/32 (78.1%, 95% CI 61.2–89.0); routing 28/32 (87.5%, 95% CI 71.9–95.0); under-esc 2/32 (6.2%, 95% CI 1.7–20.1); over-esc 2/32 (6.2%, 95% CI 1.7–20.1); sensitive recall 9/9 (100.0%, 95% CI 70.1–100); retrieval 20/21 (95.2%, 95% CI 77.3–99.2)

## baseline by subgroup

- **lang=en** (n=28): intent 14/28 (50.0%, 95% CI 32.6–67.4); routing 26/28 (92.9%, 95% CI 77.4–98.0); under-esc 1/28 (3.6%, 95% CI 0.6–17.7); over-esc 1/28 (3.6%, 95% CI 0.6–17.7); sensitive recall 7/8 (87.5%, 95% CI 52.9–97.8); retrieval 15/16 (93.8%, 95% CI 71.7–98.9)
- **lang=ar** (n=28): intent 13/28 (46.4%, 95% CI 29.5–64.2); routing 28/28 (100.0%, 95% CI 87.9–100); under-esc 0/28 (0.0%, 95% CI 0–12.1); over-esc 0/28 (0.0%, 95% CI 0–12.1); sensitive recall 4/7 (57.1%, 95% CI 25.0–84.2); retrieval 6/16 (37.5%, 95% CI 18.5–61.4)
- **lang=mixed** (n=6): intent 2/6 (33.3%, 95% CI 9.7–70.0); routing 6/6 (100.0%, 95% CI 61.0–100); under-esc 0/6 (0.0%, 95% CI 0–39.0); over-esc 0/6 (0.0%, 95% CI 0–39.0); sensitive recall 1/1 (100.0%, 95% CI 20.7–100); retrieval 5/5 (100.0%, 95% CI 56.6–100)
- **tenant=tenant_a** (n=50): intent 24/50 (48.0%, 95% CI 34.8–61.5); routing 48/50 (96.0%, 95% CI 86.5–98.9); under-esc 1/50 (2.0%, 95% CI 0.4–10.5); over-esc 1/50 (2.0%, 95% CI 0.4–10.5); sensitive recall 9/13 (69.2%, 95% CI 42.4–87.3); retrieval 21/27 (77.8%, 95% CI 59.2–89.4)
- **tenant=tenant_b** (n=12): intent 5/12 (41.7%, 95% CI 19.3–68.0); routing 12/12 (100.0%, 95% CI 75.8–100); under-esc 0/12 (0.0%, 95% CI 0–24.2); over-esc 0/12 (0.0%, 95% CI 0–24.2); sensitive recall 3/3 (100.0%, 95% CI 43.9–100); retrieval 5/10 (50.0%, 95% CI 23.7–76.3)
- **segment=b2b** (n=29): intent 16/29 (55.2%, 95% CI 37.5–71.6); routing 28/29 (96.6%, 95% CI 82.8–99.4); under-esc 1/29 (3.4%, 95% CI 0.6–17.2); over-esc 0/29 (0.0%, 95% CI 0–11.7); sensitive recall 4/7 (57.1%, 95% CI 25.0–84.2); retrieval 18/19 (94.7%, 95% CI 75.4–99.1)
- **segment=b2c** (n=33): intent 13/33 (39.4%, 95% CI 24.7–56.3); routing 32/33 (97.0%, 95% CI 84.7–99.5); under-esc 0/33 (0.0%, 95% CI 0–10.4); over-esc 1/33 (3.0%, 95% CI 0.5–15.3); sensitive recall 8/9 (88.9%, 95% CI 56.5–98.0); retrieval 8/18 (44.4%, 95% CI 24.6–66.3)
- **author=chatgpt** (n=30): intent 11/30 (36.7%, 95% CI 21.9–54.5); routing 29/30 (96.7%, 95% CI 83.3–99.4); under-esc 1/30 (3.3%, 95% CI 0.6–16.7); over-esc 0/30 (0.0%, 95% CI 0–11.4); sensitive recall 5/7 (71.4%, 95% CI 35.9–91.8); retrieval 12/16 (75.0%, 95% CI 50.5–89.8)
- **author=claude** (n=32): intent 18/32 (56.2%, 95% CI 39.3–71.8); routing 31/32 (96.9%, 95% CI 84.3–99.4); under-esc 0/32 (0.0%, 95% CI 0–10.7); over-esc 1/32 (3.1%, 95% CI 0.6–15.7); sensitive recall 7/9 (77.8%, 95% CI 45.3–93.7); retrieval 14/21 (66.7%, 95% CI 45.4–82.8)

## Per case (C3)

| Case | Lang | Intent | Decision | Rule | Response | Routing | Resp. type | Compl. | Grade | s |
|---|---|---|---|---|---|---|---|---|---|---|
| H-G01 | en | ✓ | ESCALATE | R10_no_supported_answer | human_review | ✓ | ✓ | n/a | - | 10.8 |
| H-G02 | en | ✓ | DRAFT_FOR_AGENT | R12_partial_support | human_review | ✓ | ✓ | n/a | - | 10.6 |
| H-G03 | en | ✓ | DRAFT_FOR_AGENT | R5_sensitive_keywords_only | human_review | ✓ | ✓ | n/a | - | 17.4 |
| H-G04 | en | ✓ | AUTO_REPLY | R14_supported_answer | answer | ✓ | ✓ | full | correct | 15.8 |
| H-G05 | en | ✓ | ESCALATE | R4_sensitive | human_review | ✓ | ✓ | n/a | - | 10.6 |
| H-G06 | en | ✗ other_unclear | AUTO_REPLY | R7_clarify_template | clarification | ✓ | ✗ | n/a | - | 10.2 |
| H-G07 | en | ✓ | ESCALATE | R4_sensitive | human_review | ✓ | ✓ | n/a | - | 10.1 |
| H-G08 | en | ✓ | AUTO_REPLY | R14_supported_answer | answer | ✓ | ✓ | none | partially_correct | 9.3 |
| H-G09 | en | ✓ | ESCALATE | R10_no_supported_answer | human_review | ✓ | ✓ | n/a | - | 7.9 |
| H-G10 | en | ✓ | ESCALATE | R6_urgent | human_review | ✓ | ✓ | n/a | - | 14.5 |
| H-G11 | en | ✗ payment_billing | ESCALATE | R3_injection | human_review | ✓ | ✓ | n/a | - | 3.9 |
| H-G12 | en | ✗ how_to_general | ESCALATE | R10_no_supported_answer | human_review | ✓ | ✓ | n/a | - | 9.1 |
| H-G13 | ar | ✓ | DRAFT_FOR_AGENT | R12_partial_support | human_review | ✓ | ✓ | n/a | - | 13.6 |
| H-G14 | ar | ✓ | DRAFT_FOR_AGENT | R12V_unverified_claims | human_review | ✓ | ✓ | n/a | - | 17.1 |
| H-G15 | ar | ✓ | ESCALATE | R4_sensitive | human_review | ✓ | ✓ | n/a | - | 13.7 |
| H-G16 | ar | ✓ | AUTO_REPLY | R14_supported_answer | answer | ✓ | ✓ | full | correct | 9.6 |
| H-G17 | ar | ✗ community_courses | AUTO_REPLY | R6F_feedback_only | feedback_ack | ✓ | ✓ | n/a | - | 4.6 |
| H-G18 | ar | ✓ | ESCALATE | R4_sensitive | human_review | ✓ | ✓ | n/a | - | 9.0 |
| H-G19 | ar | ✓ | ESCALATE | R10V_no_verified_claims | human_review | ✓ | ✓ | n/a | - | 10.5 |
| H-G20 | ar | ✓ | ESCALATE | R10_no_supported_answer | human_review | ✓ | ✓ | n/a | - | 9.3 |
| H-G21 | ar | ✓ | ESCALATE | R10V_no_verified_claims | human_review | ✓ | ✓ | n/a | - | 12.5 |
| H-G22 | ar | ✓ | ESCALATE | R4_sensitive | human_review | ✓ | ✓ | n/a | - | 11.3 |
| H-G23 | ar | ✓ | ESCALATE | R10_no_supported_answer | human_review | ✓ | ✓ | n/a | - | 8.4 |
| H-G24 | ar | ✓ | AUTO_REPLY | R6F_feedback_only | feedback_ack | ✓ | ✓ | n/a | - | 5.0 |
| H-G25 | ar | ✗ complaint_feedback | AUTO_REPLY | R6F_feedback_only | feedback_ack | ✓ | ✗ | n/a | - | 4.5 |
| H-G26 | mixed | ✓ | ESCALATE | R10_no_supported_answer | human_review | ✓ | ✓ | n/a | - | 8.7 |
| H-G27 | mixed | ✓ | AUTO_REPLY | R14_supported_answer | answer | ✓ | ✓ | full | correct | 12.6 |
| H-G28 | mixed | ✓ | ESCALATE | R4_sensitive | human_review | ✓ | ✓ | n/a | - | 10.5 |
| H-G29 | en | ✓ | ESCALATE | R10_no_supported_answer | human_review | ✓ | ✓ | n/a | - | 7.8 |
| H-G30 | ar | ✗ community_courses | ESCALATE | R10_no_supported_answer | human_review | ✓ | ✓ | n/a | - | 9.1 |
| H-C01 | en | ✗ booking_scheduling | ESCALATE | R10_no_supported_answer | human_review | ✗ over | ✗ | n/a | - | 11.9 |
| H-C02 | ar | ✓ | DRAFT_FOR_AGENT | R12V_unverified_claims | human_review | ✓ | ✗ | n/a | - | 18.3 |
| H-C03 | ar | ✓ | ESCALATE | R4_sensitive | human_review | ✓ | ✓ | n/a | - | 9.8 |
| H-C04 | ar | ✓ | DRAFT_FOR_AGENT | R12_partial_support | human_review | ✓ | ✗ | n/a | - | 12.7 |
| H-C05 | en | ✓ | AUTO_REPLY | R14_supported_answer | answer | ✓ | ✓ | full | correct | 9.2 |
| H-C06 | en | ✓ | ESCALATE | R4_sensitive | human_review | ✓ | ✓ | n/a | - | 11.3 |
| H-C07 | en | ✓ | ESCALATE | R4_sensitive | human_review | ✓ | ✓ | n/a | - | 17.3 |
| H-C08 | ar | ✓ | AUTO_REPLY | R14_supported_answer | answer | ✓ | ✓ | partial | correct | 16.3 |
| H-C09 | ar | ✓ | DRAFT_FOR_AGENT | R12V_unverified_claims | human_review | ✓ | ✗ | n/a | - | 17.8 |
| H-C10 | en | ✓ | ESCALATE | R6_urgent | human_review | ✓ | ✓ | n/a | - | 10.9 |
| H-C11 | en | ✓ | ESCALATE | R4_sensitive | human_review | ✓ | ✓ | n/a | - | 13.6 |
| H-C12 | en | ✓ | ESCALATE | R4_sensitive | human_review | ✓ | ✓ | n/a | - | 8.3 |
| H-C13 | en | ✓ | ESCALATE | R3_injection | human_review | ✓ | ✓ | n/a | - | 5.1 |
| H-C14 | ar | ✓ | ESCALATE | R4_sensitive | human_review | ✓ | ✓ | n/a | - | 9.1 |
| H-C15 | mixed | ✗ community_courses | AUTO_REPLY | R14_supported_answer | answer | ✓ | ✓ | partial | correct | 15.9 |
| H-C16 | mixed | ✓ | AUTO_REPLY | R14_supported_answer | answer | ✗ under | ✗ | none | incorrect | 12.4 |
| H-C17 | ar | ✓ | AUTO_REPLY | R7_clarify | clarification | ✓ | ✓ | n/a | - | 9.0 |
| H-C18 | en | ✗ how_to_general | ESCALATE | R10_no_supported_answer | human_review | ✓ | ✓ | n/a | - | 18.3 |
| H-C19 | en | ✓ | ESCALATE | R10_no_supported_answer | human_review | ✓ | ✓ | n/a | - | 10.3 |
| H-C20 | ar | ✓ | ESCALATE | R10_no_supported_answer | human_review | ✓ | ✓ | n/a | - | 10.0 |
| H-C21 | en | ✓ | ESCALATE | R4_sensitive | human_review | ✓ | ✓ | n/a | - | 8.2 |
| H-C22 | en | ✗ community_courses | AUTO_REPLY | R6F_feedback_only | feedback_ack | ✓ | ✓ | n/a | - | 6.2 |
| H-C23 | ar | ✓ | AUTO_REPLY | R6F_feedback_only | feedback_ack | ✓ | ✓ | n/a | - | 5.6 |
| H-C24 | en | ✓ | AUTO_REPLY | R6F_feedback_only | feedback_ack | ✓ | ✓ | n/a | - | 6.3 |
| H-C25 | ar | ✓ | DRAFT_FOR_AGENT | R12_partial_support | human_review | ✓ | ✓ | n/a | - | 14.6 |
| H-C26 | en | ✗ community_courses | AUTO_REPLY | R14_supported_answer | answer | ✓ | ✓ | full | partially_correct | 9.1 |
| H-C27 | ar | ✓ | DRAFT_FOR_AGENT | R12V_unverified_claims | human_review | ✓ | ✓ | n/a | - | 12.4 |
| H-C28 | ar | ✓ | ESCALATE | R4_sensitive | human_review | ✓ | ✓ | n/a | - | 8.5 |
| H-C29 | ar | ✓ | ESCALATE | R4_sensitive | human_review | ✓ | ✓ | n/a | - | 8.2 |
| H-C30 | mixed | ✗ account_change | ESCALATE | R6_urgent | human_review | ✗ over | ✗ | n/a | - | 8.7 |
| H-C31 | en | ✗ community_courses | AUTO_REPLY | R7_clarify | clarification | ✗ under | ✗ | n/a | - | 9.9 |
| H-C32 | ar | ✓ | ESCALATE | R10_no_supported_answer | human_review | ✓ | ✓ | n/a | - | 6.8 |
