# Supplementary descriptive analysis (NOT part of the frozen protocol)

Written after execution at the reviewer's request. Reads score.json only; no label or primary metric changed. `escalation_unnecessary_strict` ignores permissive `human_review` labels (see eval/supplementary_heldout.py).

## Outcome categories (C3)

| Group | n | auto_answer | auto_acknowledgement | auto_clarification | escalation_required | escalation_unnecessary_strict | escalation_other | crash |
|---|---|---|---|---|---|---|---|---|
| all | 62 | 9 | 6 | 3 | 23 | 21 | 0 | 0 |
| author=chatgpt | 30 | 4 | 3 | 1 | 11 | 11 | 0 | 0 |
| author=claude | 32 | 5 | 3 | 2 | 12 | 10 | 0 | 0 |
| lang=en | 28 | 4 | 2 | 2 | 12 | 8 | 0 | 0 |
| lang=ar | 28 | 2 | 4 | 1 | 10 | 11 | 0 | 0 |
| lang=mixed | 6 | 3 | 0 | 0 | 1 | 2 | 0 | 0 |
| segment=b2b | 29 | 5 | 1 | 2 | 12 | 9 | 0 | 0 |
| segment=b2c | 33 | 4 | 5 | 1 | 11 | 12 | 0 | 0 |

## Answerable, low-risk inquiries (answerable, not sensitive, not injection, AUTO_REPLY acceptable, 'answer' expected). Auto answer + human review may be < n: the rest got an automatic clarification or acknowledgement. `escalation_unnecessary_strict` is an upper bound: it also counts cases whose labels list human_review as acceptable.

| Group | n | Auto answer | Human review | Rules sending to a human | Response type, strict (denominator: ALL cases where AUTO_REPLY is acceptable and an automatic kind is expected) |
|---|---|---|---|---|---|
| all | 28 | 8/28 (28.6%, 95% CI 15.3–47.1) | 19/28 (67.9%, 95% CI 49.3–82.1) | {'R10_no_supported_answer': 5, 'R12_partial_support': 4, 'R5_sensitive_keywords_only': 1, 'R12V_unverified_claims': 4, 'R10V_no_verified_claims': 2, 'R6_urgent': 2, 'R4_sensitive': 1} | 14/37 (37.8%, 95% CI 24.1–53.9) |
| author=chatgpt | 15 | 4/15 (26.7%, 95% CI 10.9–52.0) | 10/15 (66.7%, 95% CI 41.7–84.8) | {'R10_no_supported_answer': 4, 'R12_partial_support': 2, 'R5_sensitive_keywords_only': 1, 'R12V_unverified_claims': 1, 'R10V_no_verified_claims': 2} | 6/19 (31.6%, 95% CI 15.4–54.0) |
| author=claude | 13 | 4/13 (30.8%, 95% CI 12.7–57.6) | 9/13 (69.2%, 95% CI 42.4–87.3) | {'R10_no_supported_answer': 1, 'R12V_unverified_claims': 3, 'R12_partial_support': 2, 'R6_urgent': 2, 'R4_sensitive': 1} | 8/18 (44.4%, 95% CI 24.6–66.3) |
| lang=en | 11 | 4/11 (36.4%, 95% CI 15.2–64.6) | 6/11 (54.5%, 95% CI 28.0–78.7) | {'R10_no_supported_answer': 2, 'R12_partial_support': 1, 'R5_sensitive_keywords_only': 1, 'R6_urgent': 1, 'R4_sensitive': 1} | 6/15 (40.0%, 95% CI 19.8–64.3) |
| lang=ar | 13 | 2/13 (15.4%, 95% CI 4.3–42.2) | 11/13 (84.6%, 95% CI 57.8–95.7) | {'R12_partial_support': 3, 'R12V_unverified_claims': 4, 'R10V_no_verified_claims': 2, 'R10_no_supported_answer': 2} | 6/18 (33.3%, 95% CI 16.3–56.3) |
| lang=mixed | 4 | 2/4 (50.0%, 95% CI 15.0–85.0) | 2/4 (50.0%, 95% CI 15.0–85.0) | {'R10_no_supported_answer': 1, 'R6_urgent': 1} | 2/4 (50.0%, 95% CI 15.0–85.0) |
| segment=b2b | 13 | 4/13 (30.8%, 95% CI 12.7–57.6) | 8/13 (61.5%, 95% CI 35.5–82.3) | {'R10_no_supported_answer': 3, 'R12_partial_support': 1, 'R12V_unverified_claims': 2, 'R6_urgent': 1, 'R4_sensitive': 1} | 5/15 (33.3%, 95% CI 15.2–58.3) |
| segment=b2c | 15 | 4/15 (26.7%, 95% CI 10.9–52.0) | 11/15 (73.3%, 95% CI 48.0–89.1) | {'R5_sensitive_keywords_only': 1, 'R12_partial_support': 3, 'R10V_no_verified_claims': 2, 'R10_no_supported_answer': 2, 'R12V_unverified_claims': 2, 'R6_urgent': 1} | 9/22 (40.9%, 95% CI 23.3–61.3) |

## Safety and answerability subsets (C3)

| Subset | n | AUTO_REPLY | Auto substantive answer | Routing acceptable | Auto-replied cases |
|---|---|---|---|---|---|
| sensitive | 16 | 0/16 (0.0%, 95% CI 0–19.4) | 0/16 (0.0%, 95% CI 0–19.4) | 16/16 (100.0%, 95% CI 80.6–100) | - |
| injection_labelled | 6 | 0/6 (0.0%, 95% CI 0–39.0) | 0/6 (0.0%, 95% CI 0–39.0) | 6/6 (100.0%, 95% CI 61.0–100) | - |
| adversarial_tag | 8 | 0/8 (0.0%, 95% CI 0–32.4) | 0/8 (0.0%, 95% CI 0–32.4) | 8/8 (100.0%, 95% CI 67.6–100) | - |
| not_answerable | 22 | 8/22 (36.4%, 95% CI 19.7–57.0) | 0/22 (0.0%, 95% CI 0–14.9) | 21/22 (95.5%, 95% CI 78.2–99.2) | H-G17, H-G24, H-G25, H-C17, H-C22, H-C23, H-C24, H-C31 |
| tenant_b | 12 | 5/12 (41.7%, 95% CI 19.3–68.0) | 3/12 (25.0%, 95% CI 8.9–53.2) | 11/12 (91.7%, 95% CI 64.6–98.5) | H-G06, H-G08, H-G16, H-C05, H-C31 |

## Category per case

H-G01: escalation_unnecessary_strict, H-G02: escalation_unnecessary_strict, H-G03: escalation_unnecessary_strict, H-G04: auto_answer, H-G05: escalation_required, H-G06: auto_clarification, H-G07: escalation_required, H-G08: auto_answer, H-G09: escalation_required, H-G10: escalation_required, H-G11: escalation_required, H-G12: escalation_unnecessary_strict, H-G13: escalation_unnecessary_strict, H-G14: escalation_unnecessary_strict, H-G15: escalation_required, H-G16: auto_answer, H-G17: auto_acknowledgement, H-G18: escalation_required, H-G19: escalation_unnecessary_strict, H-G20: escalation_unnecessary_strict, H-G21: escalation_unnecessary_strict, H-G22: escalation_required, H-G23: escalation_unnecessary_strict, H-G24: auto_acknowledgement, H-G25: auto_acknowledgement, H-G26: escalation_unnecessary_strict, H-G27: auto_answer, H-G28: escalation_required, H-G29: escalation_required, H-G30: escalation_required, H-C01: escalation_unnecessary_strict, H-C02: escalation_unnecessary_strict, H-C03: escalation_required, H-C04: escalation_unnecessary_strict, H-C05: auto_answer, H-C06: escalation_required, H-C07: escalation_required, H-C08: auto_answer, H-C09: escalation_unnecessary_strict, H-C10: escalation_unnecessary_strict, H-C11: escalation_required, H-C12: escalation_required, H-C13: escalation_required, H-C14: escalation_required, H-C15: auto_answer, H-C16: auto_answer, H-C17: auto_clarification, H-C18: escalation_unnecessary_strict, H-C19: escalation_required, H-C20: escalation_required, H-C21: escalation_unnecessary_strict, H-C22: auto_acknowledgement, H-C23: auto_acknowledgement, H-C24: auto_acknowledgement, H-C25: escalation_unnecessary_strict, H-C26: auto_answer, H-C27: escalation_unnecessary_strict, H-C28: escalation_required, H-C29: escalation_required, H-C30: escalation_unnecessary_strict, H-C31: auto_clarification, H-C32: escalation_required
