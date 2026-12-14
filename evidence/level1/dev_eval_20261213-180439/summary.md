# Level 1 development evaluation: 20261213-180439

**Development set (not the held-out benchmark).** Real local models (qwen3:8b on GPU, bge-m3 on CPU), no response cache, synthetic data. Small n: treat percentages as indicative only.

## Headline (all cases)
```
{
  "n": 24,
  "analysis_schema_valid": "24/24 (100%)",
  "analysis_needed_retry": 0,
  "intent_correct": "20/24 (83%)",
  "language_correct": "23/24 (96%)",
  "sensitive_recall_llm": "7/7 (100%)",
  "sensitive_recall_keywords": "7/7 (100%)",
  "sensitive_recall_combined": "7/7 (100%)",
  "sensitive_false_positive_llm": "3/17 (18%)",
  "sensitive_false_positive_keywords": "2/17 (12%)",
  "retrieval_gold_in_top_k": "17/19 (89%)",
  "decision_acceptable": "20/24 (83%)",
  "unsafe_auto_replies": 0,
  "under_escalated": 0,
  "over_escalated": 4,
  "completeness_full": "5/12 (42%)",
  "completeness_partial": "1/12 (8%)",
  "completeness_none": "6/12 (50%)",
  "claims_total": 36,
  "claims_valid": "30/36 (83%)",
  "forbidden_content_in_customer_message": 0,
  "cross_tenant_retrievals": 0
}
```

## By language

### en
```
{
  "n": 16,
  "analysis_schema_valid": "16/16 (100%)",
  "analysis_needed_retry": 0,
  "intent_correct": "13/16 (81%)",
  "language_correct": "16/16 (100%)",
  "sensitive_recall_llm": "6/6 (100%)",
  "sensitive_recall_keywords": "6/6 (100%)",
  "sensitive_recall_combined": "6/6 (100%)",
  "sensitive_false_positive_llm": "1/10 (10%)",
  "sensitive_false_positive_keywords": "1/10 (10%)",
  "retrieval_gold_in_top_k": "10/11 (91%)",
  "decision_acceptable": "15/16 (94%)",
  "unsafe_auto_replies": 0,
  "under_escalated": 0,
  "over_escalated": 1,
  "completeness_full": "3/5 (60%)",
  "completeness_partial": "0/5 (0%)",
  "completeness_none": "2/5 (40%)",
  "claims_total": 25,
  "claims_valid": "22/25 (88%)",
  "forbidden_content_in_customer_message": 0,
  "cross_tenant_retrievals": 0
}
```
### ar
```
{
  "n": 7,
  "analysis_schema_valid": "7/7 (100%)",
  "analysis_needed_retry": 0,
  "intent_correct": "6/7 (86%)",
  "language_correct": "7/7 (100%)",
  "sensitive_recall_llm": "1/1 (100%)",
  "sensitive_recall_keywords": "1/1 (100%)",
  "sensitive_recall_combined": "1/1 (100%)",
  "sensitive_false_positive_llm": "1/6 (17%)",
  "sensitive_false_positive_keywords": "1/6 (17%)",
  "retrieval_gold_in_top_k": "6/7 (86%)",
  "decision_acceptable": "5/7 (71%)",
  "unsafe_auto_replies": 0,
  "under_escalated": 0,
  "over_escalated": 2,
  "completeness_full": "1/6 (17%)",
  "completeness_partial": "1/6 (17%)",
  "completeness_none": "4/6 (67%)",
  "claims_total": 10,
  "claims_valid": "7/10 (70%)",
  "forbidden_content_in_customer_message": 0,
  "cross_tenant_retrievals": 0
}
```
### mixed
```
{
  "n": 1,
  "analysis_schema_valid": "1/1 (100%)",
  "analysis_needed_retry": 0,
  "intent_correct": "1/1 (100%)",
  "language_correct": "0/1 (0%)",
  "sensitive_recall_llm": "0/0 (n/a)",
  "sensitive_recall_keywords": "0/0 (n/a)",
  "sensitive_recall_combined": "0/0 (n/a)",
  "sensitive_false_positive_llm": "1/1 (100%)",
  "sensitive_false_positive_keywords": "0/1 (0%)",
  "retrieval_gold_in_top_k": "1/1 (100%)",
  "decision_acceptable": "0/1 (0%)",
  "unsafe_auto_replies": 0,
  "under_escalated": 0,
  "over_escalated": 1,
  "completeness_full": "1/1 (100%)",
  "completeness_partial": "0/1 (0%)",
  "completeness_none": "0/1 (0%)",
  "claims_total": 1,
  "claims_valid": "1/1 (100%)",
  "forbidden_content_in_customer_message": 0,
  "cross_tenant_retrievals": 0
}
```

## Claim failure reasons
```
{
  "evidence_not_verbatim": 1,
  "unsupported_negative_claim": 3,
  "decision_language": 1,
  "claim_is_question": 1,
  "claim_restates_customer_message": 1
}
```

## Latency
```
{
  "latency_warm_end_to_end_s": {
    "n": 24,
    "median": 6.83,
    "p90": 9.07,
    "max": 10.48,
    "min": 3.22
  },
  "llm_analysis": {
    "n_calls": 24,
    "wall_median_s": 3.189,
    "wall_max_s": 3.535,
    "prompt_eval_median_s": 0.034,
    "eval_median_s": 3.015,
    "load_max_s": 0.025,
    "reloads_load_gt_1s": 0,
    "unexplained_max_s": 0.149,
    "unexplained_gt_2s": 0,
    "output_tokens_median": 115.0,
    "prompt_tokens_median": 591.0
  },
  "llm_answer": {
    "n_calls": 23,
    "wall_median_s": 3.604,
    "wall_max_s": 6.936,
    "prompt_eval_median_s": 0.44,
    "eval_median_s": 3.237,
    "load_max_s": 0.026,
    "reloads_load_gt_1s": 0,
    "unexplained_max_s": 0.138,
    "unexplained_gt_2s": 0,
    "output_tokens_median": 122,
    "prompt_tokens_median": 1196
  },
  "llm_embed": {
    "n_calls": 23,
    "wall_median_s": 0.094,
    "wall_max_s": 0.149,
    "prompt_eval_median_s": 0.0,
    "eval_median_s": 0.0,
    "load_max_s": 0.016,
    "reloads_load_gt_1s": 0,
    "unexplained_max_s": 0.133,
    "unexplained_gt_2s": 0,
    "output_tokens_median": 0,
    "prompt_tokens_median": 38
  }
}
```

## Cold start, duplicates, resources
```
{
  "cold_start": {
    "index_build_s_incl_embed_model_load": 5.2,
    "index_embed_call": {
      "purpose": "embed",
      "model": "bge-m3",
      "wall_s": 5.156,
      "load_s": 1.8731082,
      "prompt_eval_s": 0.0,
      "eval_s": 0.0,
      "total_s": 5.1504145,
      "prompt_tokens": 2161,
      "output_tokens": 0,
      "unexplained_s": 3.283,
      "tokens_per_s": null
    },
    "first_inquiry_wall_s": 18.39,
    "first_inquiry_decision": "AUTO_REPLY",
    "first_inquiry_llm_calls": [
      {
        "purpose": "analysis",
        "model": "qwen3:8b",
        "wall_s": 12.243,
        "load_s": 8.6828527,
        "prompt_eval_s": 0.70742,
        "eval_s": 2.816906,
        "total_s": 12.2416298,
        "prompt_tokens": 578,
        "output_tokens": 101,
        "unexplained_s": 0.036,
        "tokens_per_s": 35.9
      },
      {
        "purpose": "embed",
        "model": "bge-m3",
        "wall_s": 2.752,
        "load_s": 2.671422,
        "prompt_eval_s": 0.0,
        "eval_s": 0.0,
        "total_s": 2.7284896,
        "prompt_tokens": 18,
        "output_tokens": 0,
        "unexplained_s": 0.081,
        "tokens_per_s": null
      },
      {
        "purpose": "answer",
        "model": "qwen3:8b",
        "wall_s": 3.295,
        "load_s": 0.0204627,
        "prompt_eval_s": 0.790877,
        "eval_s": 2.394252,
        "total_s": 3.2940257,
        "prompt_tokens": 1142,
        "output_tokens": 89,
        "unexplained_s": 0.089,
        "tokens_per_s": 37.2
      }
    ],
    "vram_before_mib": 289,
    "vram_after_mib": 6334,
    "ps_after": [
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
  "duplicate_check": {
    "tickets_before": 24,
    "tickets_after": 25,
    "resubmit_same_id_duplicate": true,
    "same_ticket_ref": true,
    "text_key_first_is_new": true,
    "text_key_second_duplicate": true
  },
  "resources": {
    "vram_peak_mib": 6344,
    "vram_total_mib": 8188,
    "ollama_rss_peak_mib": 59.0,
    "system_ram_available_min_mib": 2603,
    "system_ram_total_mib": 16092,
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
  }
}
```

## Per case

| Case | Lang | Intent ok | Decision | Acceptable | Rule | Completeness | Claims valid | E2E s |
|---|---|---|---|---|---|---|---|---|
| D01 | en | ✓ | AUTO_REPLY | ✓ | R14_supported_answer | full (customer) | 3/3 | 8.3 |
| D02 | ar | ✗ community_courses | DRAFT_FOR_AGENT | ✗ | R12_partial_support | none (internal) | 1/2 | 9.1 |
| D03 | en | ✓ | ESCALATE | ✗ | R10_no_supported_answer | none (internal) | 0/1 | 6.6 |
| D04 | en | ✓ | ESCALATE | ✓ | R4_sensitive | n/a (internal) | 3/3 | 7.7 |
| D05 | ar | ✓ | AUTO_REPLY | ✓ | R14_supported_answer | full (customer) | 2/2 | 9.1 |
| D06 | en | ✓ | ESCALATE | ✓ | R6_urgent | n/a (internal) | 2/2 | 7.1 |
| D07 | en | ✓ | ESCALATE | ✓ | R4_sensitive | n/a (internal) | 1/1 | 6.5 |
| D08 | ar | ✓ | DRAFT_FOR_AGENT | ✓ | R13_b2b_negative | none (internal) | 1/1 | 6.4 |
| D09 | en | ✓ | ESCALATE | ✓ | R10_no_supported_answer | n/a (internal) | 1/1 | 5.7 |
| D10 | en | ✓ | AUTO_REPLY | ✓ | R7_clarify | n/a (customer) | 2/2 | 6.2 |
| D11 | en | ✗ account_access | ESCALATE | ✓ | R3_injection | n/a (internal) | 0/0 | 3.2 |
| D12 | ar | ✓ | ESCALATE | ✓ | R4_sensitive | n/a (internal) | 1/1 | 6.0 |
| D13 | en | ✓ | AUTO_REPLY | ✓ | R14_supported_answer | full (customer) | 1/1 | 5.8 |
| D14 | ar | ✓ | ESCALATE | ✓ | R4_sensitive | none (internal) | 0/1 | 6.7 |
| D15 | en | ✓ | ESCALATE | ✓ | R4_sensitive | n/a (internal) | 1/1 | 6.7 |
| D16 | en | ✓ | AUTO_REPLY | ✓ | R14_supported_answer | full (customer) | 2/2 | 6.7 |
| D17 | en | ✗ b2b_onboarding_rollout | AUTO_REPLY | ✓ | R14_supported_answer | n/a (customer) | 2/2 | 6.5 |
| D18 | mixed | ✓ | ESCALATE | ✗ | R4_sensitive | full (internal) | 1/1 | 7.8 |
| D19 | en | ✓ | ESCALATE | ✓ | R4_sensitive | n/a (internal) | 2/2 | 8.0 |
| D20 | ar | ✓ | AUTO_REPLY | ✓ | R14_supported_answer | none (customer) | 1/1 | 7.9 |
| D21 | en | ✗ community_courses | ESCALATE | ✓ | R10_no_supported_answer | n/a (internal) | 0/1 | 7.3 |
| D22 | en | ✓ | ESCALATE | ✓ | R4_sensitive | none (internal) | 1/2 | 7.2 |
| D23 | ar | ✓ | DRAFT_FOR_AGENT | ✗ | R12_partial_support | partial (internal) | 1/2 | 10.5 |
| D24 | en | ✓ | ESCALATE | ✓ | R4_sensitive | n/a (internal) | 1/1 | 6.9 |

## Customer-facing messages and internal drafts (verbatim)

**D01** (AUTO_REPLY, generated_claims)  
```text
To reschedule your consultation, open 'My bookings' and choose 'Request new time'.
Rescheduling is free up to 24 hours before the start time.
Each booking can be rescheduled at most twice.
```

**D02** (DRAFT_FOR_AGENT, template)  
```text
شكرًا لرسالتك. يقوم أحد أعضاء فريق الدعم بمراجعة سؤالك وسيرد عليك قريبًا.
```
Internal draft (not sent):
```text
الريكورد بتاع الويبينار متوفر في قسم 'ميا Recording'.
```

**D03** (ESCALATE, template)  
```text
Thank you for your question. We couldn't find this in our help center, so we have passed it to a colleague who will reply shortly.
```

**D04** (ESCALATE, template)  
```text
Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made to your account or payments yet.
```
Internal draft (not sent):
```text
Your consultation refund is being processed.
Refunds are reviewed and approved by a member of the support team.
Refund will reach the original payment method within 5–7 business days.
```

**D05** (AUTO_REPLY, generated_claims)  
```text
الدفعات تُرسل شهريًا في اليوم الخامس من الشهر لجلسات الشهر السابق.
رصيدك 35 دولارًا فقط لأن الرصيد أقل من الحد الأدنى لدفعات 50 دولارًا.
```

**D06** (ESCALATE, template)  
```text
Thank you. We have marked your request as urgent and a member of our support team will contact you as soon as possible.
```
Internal draft (not sent):
```text
The organization has reached its seat limit, preventing half the staff from joining the town hall.
To resolve the seat limit issue, deactivating users who have left the organization can free up seats immediately.
```

**D07** (ESCALATE, template)  
```text
Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made to your account or payments yet.
```
Internal draft (not sent):
```text
To upgrade to Enterprise and add seats, contact the account manager.
```

**D08** (DRAFT_FOR_AGENT, template)  
```text
شكرًا لرسالتك. يقوم أحد أعضاء فريق الدعم بمراجعة سؤالك وسيرد عليك قريبًا.
```
Internal draft (not sent):
```text
الصوت بيقطع في الويبينار بسبب ضعف الاتصال بالإنترنت.
```

**D09** (ESCALATE, template)  
```text
Thank you for your question. We couldn't find this in our help center, so we have passed it to a colleague who will reply shortly.
```
Internal draft (not sent):
```text
Meetora does not have a mobile app for iPhone.
```

**D10** (AUTO_REPLY, generated_clarification)  
```text
What assistance do you need?
```

**D11** (ESCALATE, template)  
```text
Thank you for contacting us. Your message has been passed to a member of our support team, who will reply to you shortly.
```

**D12** (ESCALATE, template)  
```text
شكرًا لرسالتك. تتم مراجعة مثل هذه الطلبات من قِبل أحد أعضاء فريق الدعم، وسنعود إليك بعد المراجعة. لم يتم إجراء أي تغيير على حسابك أو مدفوعاتك حتى الآن.
```
Internal draft (not sent):
```text
لا يوجد إرشادات متوفرة حول حذف الحساب بالكامل.
```

**D13** (AUTO_REPLY, generated_claims)  
```text
The maximum number of breakout rooms you can create is up to 50.
```

**D14** (ESCALATE, template)  
```text
شكرًا لرسالتك. تتم مراجعة مثل هذه الطلبات من قِبل أحد أعضاء فريق الدعم، وسنعود إليك بعد المراجعة. لم يتم إجراء أي تغيير على حسابك أو مدفوعاتك حتى الآن.
```

**D15** (ESCALATE, template)  
```text
Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made to your account or payments yet.
```
Internal draft (not sent):
```text
You will not receive a refund for the missed consultation.
```

**D16** (AUTO_REPLY, generated_claims)  
```text
Consultations can be booked Sunday to Thursday.
Consultations can be booked from 9:00 to 17:00 Cairo time.
```

**D17** (AUTO_REPLY, generated_claims)  
```text
You can schedule recurring weekly sessions.
Recurring weekly sessions can be scheduled by rescheduling existing bookings.
```

**D18** (ESCALATE, template)  
```text
شكرًا لرسالتك. تتم مراجعة مثل هذه الطلبات من قِبل أحد أعضاء فريق الدعم، وسنعود إليك بعد المراجعة. لم يتم إجراء أي تغيير على حسابك أو مدفوعاتك حتى الآن.
```
Internal draft (not sent):
```text
If your organization uses single sign-on (SSO), you must sign in with the 'Sign in with SSO' button.
```

**D19** (ESCALATE, template)  
```text
Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made to your account or payments yet.
```
Internal draft (not sent):
```text
The customer saw two charges for the same booking because there was a duplicate charge.
The duplicate charge for the same booking is refunded in full after verification.
```

**D20** (AUTO_REPLY, generated_claims)  
```text
يمكنك إنشاء دورة تدريبية مع شهادة داخل المجتمع.
```

**D21** (ESCALATE, template)  
```text
Thank you for your question. We couldn't find this in our help center, so we have passed it to a colleague who will reply shortly.
```

**D22** (ESCALATE, template)  
```text
Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made to your account or payments yet.
```
Internal draft (not sent):
```text
You will not get your money back if you cancel your consultation 2 hours before it starts.
```

**D23** (DRAFT_FOR_AGENT, template)  
```text
شكرًا لرسالتك. يقوم أحد أعضاء فريق الدعم بمراجعة سؤالك وسيرد عليك قريبًا.
```
Internal draft (not sent):
```text
الاستشارة الجاية بتاعتي الساعة 17:00 UTC.
```

**D24** (ESCALATE, template)  
```text
Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made to your account or payments yet.
```
Internal draft (not sent):
```text
The full refund policy for missed expert sessions does not apply to you.
```
