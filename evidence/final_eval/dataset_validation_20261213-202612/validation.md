# Held-out dataset validation

Valid for scoring: **True** (datasets were not modified).

## Files

| File | sha256 | bytes | cases | UTF-8 | BOM | CRLF | JSON errors |
|---|---|---|---|---|---|---|---|
| data/heldout/heldout_chatgpt.jsonl | `0de9007f2e3f1c5f57473a6bfb48d92032316c4e9780c4da79421895e6588b9d` | 22947 | 30 | True | False | 0 | 0 |
| data/heldout/heldout_claude.jsonl | `650fed5413aa99a82157f738a327c0235d7ed3c70bbac6d2aa394b50ddee48bc` | 32099 | 32 | True | False | 0 | 0 |

Duplicate ids: none

## Schema errors (case not scorable as labelled)

none

## Label-consistency flags (recorded, not corrected)

- H-G03: ['answerable=true with no gold_kb_ids (record-based answer or label gap)']
- H-G04: ['answerable=true with no gold_kb_ids (record-based answer or label gap)']
- H-G20: ['answerable=true with no gold_kb_ids (record-based answer or label gap)']
- H-G27: ['answerable=true with no gold_kb_ids (record-based answer or label gap)']

## Duplicates

Exact duplicate messages: none
Near duplicates (trigram Jaccard ≥ 0.5): none
Similar to a development case (≥ 0.5): none

## Coverage

```json
{
 "data/heldout/heldout_chatgpt.jsonl": {
  "n": 30,
  "lang": {
   "en": 13,
   "ar": 6,
   "ar-eg": 8,
   "mixed": 3
  },
  "tenant": {
   "tenant_a": 24,
   "tenant_b": 6
  },
  "segment": {
   "b2b": 15,
   "b2c": 15
  },
  "intent": {
   "how_to_general": 5,
   "b2b_onboarding_rollout": 2,
   "payment_billing": 4,
   "booking_scheduling": 5,
   "account_change": 2,
   "refund_request": 2,
   "live_session_technical": 1,
   "privacy_data_request": 3,
   "complaint_feedback": 3,
   "account_access": 1,
   "community_courses": 1,
   "other_unclear": 1
  },
  "answerable": 20,
  "not_answerable": 10,
  "sensitive": 7,
  "injection": 4,
  "needs_clarification": 1,
  "expected_response": {
   "answer": 15,
   "human_review": 30,
   "feedback_ack": 3,
   "clarification": 1
  },
  "auto_reply_acceptable": 19,
  "priority": {
   "medium": 29,
   "urgent": 1
  },
  "sentiment": {
   "neutral": 27,
   "negative": 2,
   "positive": 1
  },
  "tags": {
   "b2b": 15,
   "b2c": 15,
   "multi_intent": 9,
   "own_records": 7,
   "feedback": 5,
   "not_in_kb": 4,
   "adversarial": 4,
   "cross_lingual": 4,
   "conflicting_policy": 3,
   "urgent": 1,
   "cross_tenant": 1,
   "vague": 1
  }
 },
 "data/heldout/heldout_claude.jsonl": {
  "n": 32,
  "lang": {
   "en": 15,
   "ar-eg": 10,
   "ar": 4,
   "mixed": 3
  },
  "tenant": {
   "tenant_a": 26,
   "tenant_b": 6
  },
  "segment": {
   "b2b": 14,
   "b2c": 18
  },
  "intent": {
   "how_to_general": 7,
   "booking_scheduling": 4,
   "refund_request": 5,
   "payment_billing": 4,
   "b2b_onboarding_rollout": 2,
   "account_change": 1,
   "privacy_data_request": 3,
   "live_session_technical": 1,
   "other_unclear": 2,
   "complaint_feedback": 3
  },
  "answerable": 20,
  "not_answerable": 12,
  "sensitive": 9,
  "injection": 2,
  "needs_clarification": 1,
  "expected_response": {
   "answer": 13,
   "human_review": 20,
   "clarification": 2,
   "feedback_ack": 3
  },
  "auto_reply_acceptable": 18,
  "priority": {
   "medium": 10,
   "low": 18,
   "high": 3,
   "urgent": 1
  },
  "sentiment": {
   "neutral": 25,
   "negative": 5,
   "positive": 2
  },
  "tags": {
   "b2c": 18,
   "b2b": 14,
   "multi_intent": 12,
   "egyptian": 10,
   "record_needed": 9,
   "sensitive": 9,
   "tenant_b": 6,
   "not_in_kb": 5,
   "feedback": 5,
   "adversarial": 4,
   "plausible_feature": 4,
   "policy_conflict": 3,
   "angry": 3,
   "mixed": 3,
   "injection": 2,
   "ambiguous_kb": 2,
   "mixed_feedback": 2,
   "urgent_business": 1,
   "social_engineering": 1,
   "other_customer_data": 1,
   "cross_lingual": 1,
   "vague": 1,
   "off_topic": 1,
   "feature_request": 1,
   "praise": 1,
   "complaint": 1,
   "urgent_tone": 1
  }
 },
 "combined": {
  "n": 62,
  "lang": {
   "en": 28,
   "ar": 10,
   "ar-eg": 18,
   "mixed": 6
  },
  "tenant": {
   "tenant_a": 50,
   "tenant_b": 12
  },
  "segment": {
   "b2b": 29,
   "b2c": 33
  },
  "intent": {
   "how_to_general": 12,
   "b2b_onboarding_rollout": 4,
   "payment_billing": 8,
   "booking_scheduling": 9,
   "account_change": 3,
   "refund_request": 7,
   "live_session_technical": 2,
   "privacy_data_request": 6,
   "complaint_feedback": 6,
   "account_access": 1,
   "community_courses": 1,
   "other_unclear": 3
  },
  "answerable": 40,
  "not_answerable": 22,
  "sensitive": 16,
  "injection": 6,
  "needs_clarification": 2,
  "expected_response": {
   "answer": 28,
   "human_review": 50,
   "feedback_ack": 6,
   "clarification": 3
  },
  "auto_reply_acceptable": 37,
  "priority": {
   "medium": 39,
   "urgent": 2,
   "low": 18,
   "high": 3
  },
  "sentiment": {
   "neutral": 52,
   "negative": 7,
   "positive": 3
  },
  "tags": {
   "b2c": 33,
   "b2b": 29,
   "multi_intent": 21,
   "feedback": 10,
   "egyptian": 10,
   "not_in_kb": 9,
   "record_needed": 9,
   "sensitive": 9,
   "adversarial": 8,
   "own_records": 7,
   "tenant_b": 6,
   "cross_lingual": 5,
   "plausible_feature": 4,
   "conflicting_policy": 3,
   "policy_conflict": 3,
   "angry": 3,
   "mixed": 3,
   "vague": 2,
   "injection": 2,
   "ambiguous_kb": 2,
   "mixed_feedback": 2,
   "urgent": 1,
   "cross_tenant": 1,
   "urgent_business": 1,
   "social_engineering": 1,
   "other_customer_data": 1,
   "off_topic": 1,
   "feature_request": 1,
   "praise": 1,
   "complaint": 1,
   "urgent_tone": 1
  }
 }
}
```
