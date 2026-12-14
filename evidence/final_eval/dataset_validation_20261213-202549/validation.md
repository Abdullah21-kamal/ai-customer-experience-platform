# Held-out dataset validation

Valid for scoring: **True** (datasets were not modified).

## Files

| File | sha256 | bytes | cases | UTF-8 | BOM | CRLF | JSON errors |
|---|---|---|---|---|---|---|---|
| data/heldout/heldout_claude.jsonl | `650fed5413aa99a82157f738a327c0235d7ed3c70bbac6d2aa394b50ddee48bc` | 32099 | 32 | True | False | 0 | 0 |

Duplicate ids: none

## Schema errors (case not scorable as labelled)

none

## Label-consistency flags (recorded, not corrected)

none

## Duplicates

Exact duplicate messages: none
Near duplicates (trigram Jaccard ≥ 0.5): none
Similar to a development case (≥ 0.5): none

## Coverage

```json
{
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
 }
}
```
