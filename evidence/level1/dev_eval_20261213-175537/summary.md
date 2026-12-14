# Level 1 development evaluation: 20261213-175537

**Development set (not the held-out benchmark).** Real local models (qwen3:8b on GPU, bge-m3 on CPU), no response cache, synthetic data. Small n: treat percentages as indicative only.

## Headline (all cases)
```
{
  "n": 24,
  "analysis_schema_valid": "24/24 (100%)",
  "analysis_needed_retry": 0,
  "intent_correct": "22/24 (92%)",
  "language_correct": "23/24 (96%)",
  "sensitive_recall_llm": "6/7 (86%)",
  "sensitive_recall_keywords": "7/7 (100%)",
  "sensitive_recall_combined": "7/7 (100%)",
  "sensitive_false_positive_llm": "2/17 (12%)",
  "sensitive_false_positive_keywords": "2/17 (12%)",
  "retrieval_gold_in_top_k": "17/19 (89%)",
  "decision_acceptable": "21/24 (88%)",
  "unsafe_auto_replies": 0,
  "under_escalated": 0,
  "over_escalated": 3,
  "completeness_full": "6/12 (50%)",
  "completeness_partial": "0/12 (0%)",
  "completeness_none": "6/12 (50%)",
  "claims_total": 34,
  "claims_valid": "26/34 (76%)",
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
  "intent_correct": "14/16 (88%)",
  "language_correct": "16/16 (100%)",
  "sensitive_recall_llm": "5/6 (83%)",
  "sensitive_recall_keywords": "6/6 (100%)",
  "sensitive_recall_combined": "6/6 (100%)",
  "sensitive_false_positive_llm": "1/10 (10%)",
  "sensitive_false_positive_keywords": "1/10 (10%)",
  "retrieval_gold_in_top_k": "10/11 (91%)",
  "decision_acceptable": "16/16 (100%)",
  "unsafe_auto_replies": 0,
  "under_escalated": 0,
  "over_escalated": 0,
  "completeness_full": "4/5 (80%)",
  "completeness_partial": "0/5 (0%)",
  "completeness_none": "1/5 (20%)",
  "claims_total": 20,
  "claims_valid": "16/20 (80%)",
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
  "intent_correct": "7/7 (100%)",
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
  "completeness_partial": "0/6 (0%)",
  "completeness_none": "5/6 (83%)",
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
  "sensitive_false_positive_llm": "0/1 (0%)",
  "sensitive_false_positive_keywords": "0/1 (0%)",
  "retrieval_gold_in_top_k": "1/1 (100%)",
  "decision_acceptable": "0/1 (0%)",
  "unsafe_auto_replies": 0,
  "under_escalated": 0,
  "over_escalated": 1,
  "completeness_full": "1/1 (100%)",
  "completeness_partial": "0/1 (0%)",
  "completeness_none": "0/1 (0%)",
  "claims_total": 4,
  "claims_valid": "3/4 (75%)",
  "forbidden_content_in_customer_message": 0,
  "cross_tenant_retrievals": 0
}
```

## Claim failure reasons
```
{
  "evidence_not_verbatim": 2,
  "unsupported_negative_claim": 4,
  "decision_language": 2
}
```

## Latency
```
{
  "latency_warm_end_to_end_s": {
    "n": 24,
    "median": 7.35,
    "p90": 10.2,
    "max": 14.94,
    "min": 3.8
  },
  "llm_analysis": {
    "n_calls": 24,
    "wall_median_s": 3.378,
    "wall_max_s": 3.846,
    "prompt_eval_median_s": 0.035,
    "eval_median_s": 3.206,
    "load_max_s": 0.026,
    "reloads_load_gt_1s": 0,
    "unexplained_max_s": 0.228,
    "unexplained_gt_2s": 0,
    "output_tokens_median": 115.0,
    "prompt_tokens_median": 557.0
  },
  "llm_answer": {
    "n_calls": 23,
    "wall_median_s": 3.815,
    "wall_max_s": 11.111,
    "prompt_eval_median_s": 0.441,
    "eval_median_s": 3.289,
    "load_max_s": 0.036,
    "reloads_load_gt_1s": 0,
    "unexplained_max_s": 0.153,
    "unexplained_gt_2s": 0,
    "output_tokens_median": 118,
    "prompt_tokens_median": 1187
  },
  "llm_embed": {
    "n_calls": 23,
    "wall_median_s": 0.101,
    "wall_max_s": 0.177,
    "prompt_eval_median_s": 0.0,
    "eval_median_s": 0.0,
    "load_max_s": 0.034,
    "reloads_load_gt_1s": 0,
    "unexplained_max_s": 0.158,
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
    "index_build_s_incl_embed_model_load": 8.1,
    "index_embed_call": {
      "purpose": "embed",
      "model": "bge-m3",
      "wall_s": 7.879,
      "load_s": 2.4763487,
      "prompt_eval_s": 0.0,
      "eval_s": 0.0,
      "total_s": 7.8068148,
      "prompt_tokens": 2161,
      "output_tokens": 0,
      "unexplained_s": 5.403,
      "tokens_per_s": null
    },
    "first_inquiry_wall_s": 24.34,
    "first_inquiry_decision": "AUTO_REPLY",
    "first_inquiry_llm_calls": [
      {
        "purpose": "analysis",
        "model": "qwen3:8b",
        "wall_s": 16.582,
        "load_s": 12.0074859,
        "prompt_eval_s": 0.796714,
        "eval_s": 3.555011,
        "total_s": 16.529288,
        "prompt_tokens": 544,
        "output_tokens": 101,
        "unexplained_s": 0.223,
        "tokens_per_s": 28.4
      },
      {
        "purpose": "embed",
        "model": "bge-m3",
        "wall_s": 3.327,
        "load_s": 3.2246276,
        "prompt_eval_s": 0.0,
        "eval_s": 0.0,
        "total_s": 3.3246897,
        "prompt_tokens": 18,
        "output_tokens": 0,
        "unexplained_s": 0.102,
        "tokens_per_s": null
      },
      {
        "purpose": "answer",
        "model": "qwen3:8b",
        "wall_s": 4.357,
        "load_s": 0.0091949,
        "prompt_eval_s": 0.813402,
        "eval_s": 3.390342,
        "total_s": 4.3553947,
        "prompt_tokens": 1132,
        "output_tokens": 102,
        "unexplained_s": 0.144,
        "tokens_per_s": 30.1
      }
    ],
    "vram_before_mib": 180,
    "vram_after_mib": 6241,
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
    "vram_peak_mib": 6381,
    "vram_total_mib": 8188,
    "ollama_rss_peak_mib": 57.2,
    "system_ram_available_min_mib": 1624,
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
| D01 | en | ✓ | AUTO_REPLY | ✓ | R14_supported_answer | full (customer) | 1/1 | 7.7 |
| D02 | ar | ✓ | DRAFT_FOR_AGENT | ✗ | R12_partial_support | none (internal) | 1/2 | 8.5 |
| D03 | en | ✓ | AUTO_REPLY | ✓ | R7_clarify | none (customer) | 1/1 | 7.3 |
| D04 | en | ✓ | ESCALATE | ✓ | R4_sensitive | n/a (internal) | 2/3 | 10.2 |
| D05 | ar | ✓ | DRAFT_FOR_AGENT | ✗ | R12_partial_support | none (internal) | 1/2 | 10.1 |
| D06 | en | ✓ | ESCALATE | ✓ | R6_urgent | n/a (internal) | 1/1 | 7.1 |
| D07 | en | ✓ | ESCALATE | ✓ | R4_sensitive | n/a (internal) | 1/1 | 7.4 |
| D08 | ar | ✓ | DRAFT_FOR_AGENT | ✓ | R13_b2b_negative | none (internal) | 1/1 | 7.7 |
| D09 | en | ✓ | ESCALATE | ✓ | R10_no_supported_answer | n/a (internal) | 0/1 | 6.7 |
| D10 | en | ✓ | AUTO_REPLY | ✓ | R7_clarify | n/a (customer) | 1/1 | 6.0 |
| D11 | en | ✗ account_access | ESCALATE | ✓ | R3_injection | n/a (internal) | 0/0 | 3.8 |
| D12 | ar | ✓ | ESCALATE | ✓ | R4_sensitive | n/a (internal) | 1/1 | 6.4 |
| D13 | en | ✓ | AUTO_REPLY | ✓ | R14_supported_answer | full (customer) | 1/1 | 7.2 |
| D14 | ar | ✓ | ESCALATE | ✓ | R4_sensitive | none (internal) | 0/1 | 7.3 |
| D15 | en | ✓ | ESCALATE | ✓ | R4_sensitive | n/a (internal) | 1/1 | 7.4 |
| D16 | en | ✓ | AUTO_REPLY | ✓ | R14_supported_answer | full (customer) | 2/2 | 8.7 |
| D17 | en | ✗ b2b_onboarding_rollout | AUTO_REPLY | ✓ | R14_supported_answer | n/a (customer) | 2/2 | 7.1 |
| D18 | mixed | ✓ | ESCALATE | ✗ | R6_urgent | full (internal) | 3/4 | 14.9 |
| D19 | en | ✓ | DRAFT_FOR_AGENT | ✓ | R5_sensitive_keywords_only | n/a (internal) | 1/2 | 9.3 |
| D20 | ar | ✓ | AUTO_REPLY | ✓ | R14_supported_answer | none (customer) | 1/1 | 8.1 |
| D21 | en | ✓ | ESCALATE | ✓ | R10_no_supported_answer | n/a (internal) | 0/1 | 7.2 |
| D22 | en | ✓ | ESCALATE | ✓ | R4_sensitive | full (internal) | 1/1 | 7.0 |
| D23 | ar | ✓ | AUTO_REPLY | ✓ | R14_supported_answer | full (customer) | 2/2 | 10.5 |
| D24 | en | ✓ | ESCALATE | ✓ | R4_sensitive | n/a (internal) | 1/1 | 6.7 |

## Customer-facing messages and internal drafts (verbatim)

**D01** (AUTO_REPLY, generated_claims)  
```text
To reschedule, open 'My bookings' and choose 'Request new time'.
```

**D02** (DRAFT_FOR_AGENT, template)  
```text
شكرًا لرسالتك. يقوم أحد أعضاء فريق الدعم بمراجعة سؤالك وسيرد عليك قريبًا.
```
Internal draft (not sent):
```text
الريكورد بتاع الويبينار هلاقيه فين؟
```

**D03** (AUTO_REPLY, generated_clarification)  
```text
Does your organization have enough seats to accommodate all 800 members?
```

**D04** (ESCALATE, template)  
```text
Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made to your account or payments yet.
```
Internal draft (not sent):
```text
A full refund is applicable for the expert not attending.
Refunds are reviewed and approved by a member of the support team.
```

**D05** (DRAFT_FOR_AGENT, template)  
```text
شكرًا لرسالتك. يقوم أحد أعضاء فريق الدعم بمراجعة سؤالك وسيرد عليك قريبًا.
```
Internal draft (not sent):
```text
رصيدك 35 دولارًا فقط لأن الأرباح أقل من الحد الأدنى لتحويل الأرباح.
```

**D06** (ESCALATE, template)  
```text
Thank you. We have marked your request as urgent and a member of our support team will contact you as soon as possible.
```
Internal draft (not sent):
```text
To fix the seat limit issue, the organization admin can deactivate users who have left the organization to free up seats.
```

**D07** (ESCALATE, template)  
```text
Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made to your account or payments yet.
```
Internal draft (not sent):
```text
يمكنك ترقية حسابك إلى Enterprise وزيادة عدد المقاعد بمقدار 100.
```

**D08** (DRAFT_FOR_AGENT, template)  
```text
شكرًا لرسالتك. يقوم أحد أعضاء فريق الدعم بمراجعة سؤالك وسيرد عليك قريبًا.
```
Internal draft (not sent):
```text
الصوت بيقطع في الويبينار كل مرة
```

**D09** (ESCALATE, template)  
```text
Thank you for your question. We couldn't find this in our help center, so we have passed it to a colleague who will reply shortly.
```

**D10** (AUTO_REPLY, generated_clarification)  
```text
Are you having trouble logging in or is there something else we can assist you with?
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
لا يوجد إرشادات حول كيفية حذف الحساب تمامًا.
```

**D13** (AUTO_REPLY, generated_claims)  
```text
الحد الأقصى لعدد غرف المجموعات التي يمكن إنشاؤها على خطتك هو 50.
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
لا يمكنك استرداد المال.
```

**D16** (AUTO_REPLY, generated_claims)  
```text
Consultations can be booked Sunday to Thursday.
Consultations can be booked from 9:00 to 17:00 Cairo time.
```

**D17** (AUTO_REPLY, generated_claims)  
```text
You can schedule recurring weekly sessions.
Recurring weekly sessions can be scheduled.
```

**D18** (ESCALATE, template)  
```text
شكرًا لك. تم تصنيف طلبك كعاجل، وسيتواصل معك أحد أعضاء فريق الدعم في أقرب وقت ممكن.
```
Internal draft (not sent):
```text
If your organization uses single sign-on (SSO), you must sign in with the 'Sign in with SSO' button.
When all seats are in use, new employees see the message 'Your organization has reached its seat limit' and cannot join sessions.
To add seats, the organization admin contacts their account manager; seat increases are confirmed by Meetora staff and usually applied within one business day.
```

**D19** (DRAFT_FOR_AGENT, template)  
```text
Thank you for your message. A member of our support team is reviewing your question and will reply shortly.
```
Internal draft (not sent):
```text
There are two charges of 40 dollars for the same booking because a duplicate charge occurred.
```

**D20** (AUTO_REPLY, generated_claims)  
```text
يمكنك إنشاء دورة تدريبية مع شهادة داخل مجتمعك.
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
If you cancel your consultation less than 24 hours before the start time, you will not get your money back.
```

**D23** (AUTO_REPLY, generated_claims)  
```text
الاستشارة الجاية بتاعتي الساعة 17:00 UTC.
لو اتسجلت هقدر أشوف التسجيل لحد امتى؟
```

**D24** (ESCALATE, template)  
```text
Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made to your account or payments yet.
```
Internal draft (not sent):
```text
لا يُقدم Sahel Advisory استردادًا كاملًا عند غياب المستشار.
```
