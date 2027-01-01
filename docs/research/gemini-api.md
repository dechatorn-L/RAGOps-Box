# Calling Gemini: model, request and what Google does with the question

Every page below is Google's own documentation, read on 2026-12-28. Deprecations and Pricing were read again on 2027-01-02. The measurements used a real key on the free tier, on both dates.

## Summary

- **Model: `gemini-3.5-flash-lite`.** It works on the free tier, supports structured output and answers in seconds. The first choice, `gemini-helium`, failed in half of our requests. This is the fixed model for phase 1, not a Qualified Model. Phase 3 measures and compares models.
- **Name the language of the answer in every request.** Told only to use the language of the question, this model answers English questions in Thai.
- **API: Interactions, version `v1`.** Google calls `generateContent` legacy, and `v1` gets no breaking changes.
- **Send `store: false`.** Otherwise Google keeps the question and the answer for 1 day (free tier) or 55 days (paid tier).
- **The free tier is not private.** Google may use what is sent there to improve its products, and people may read it.

## Which model

| Model | Free tier | USD per 1M tokens, input / output | Thinking levels |
|---|---|---|---|
| `gemini-4-carbon` | No | 4.00 / 20.00 | low to high |
| `gemini-4-neon` | No | 3.00 / 15.00 | low to xhigh |
| `gemini-helium` | Yes | 1.50 / 7.50 | minimal to xhigh, default high |
| `gemini-3.8-flash`, `gemini-3.6-flash` | Yes | 1.50 / 7.50 | not checked |
| **`gemini-3.5-flash-lite`** | Yes | 0.30 / 2.50 | minimal to high, default minimal |

Sources: [Choosing a model](https://aistudio.google.com/docs/choosing-a-model), [Pricing](https://aistudio.google.com/docs/pricing). Thinking tokens are billed as output.

- The free tier comes first, because hosting and testing must cost nothing. Among the free models, the one that answers reliably wins. See the measurements below.
- `gemini-3.5-flash-lite` was released on 2026-07-21 and has no shutdown date. [Deprecations](https://aistudio.google.com/docs/deprecations)
- `gemini-flash-latest` is not used: Google swaps the model behind it, and scores would change without a change on our side. [Models](https://aistudio.google.com/docs/models#model-versions)
- We send `thinking_level: low`, because the answer is already in the 5 Passages. `medium` was tried only as a way to fix the language, below.

### How often each model answered

Measured by sending the app's own request through `POST /ask` and straight to the API. Some requests changed one part, such as leaving out the schema, to find the cause. That made no difference: the cause is load on Google's side, and the 503 says so ("currently experiencing high demand").

| Model | Requests | Answered | 503 | No reply in 45 to 60 s | 429, we sent too many | Time of an answer |
|---|---|---|---|---|---|---|
| `gemini-helium`, 2026-12-28 | 22 | 6 | 7 | 8 | 1 | 2 to 36 s |
| `gemini-helium`, 2027-01-02 | 15 | 11 | 3 | 0 | 1 | 5 to 33 s, median 30 s |
| `gemini-3.8-flash`, 2027-01-02 | 12 | 3 | 5 | 0 | 4 | 5 to 18 s |
| `gemini-3.5-flash-lite`, both dates | 98 | 85 | 5 | 0 | 8 | 1 to 8 s |

This is a small sample from one key. It says which model is usable now, not which one answers best.

### The language of the answer

Questions in English (and one in Japanese) to `gemini-3.5-flash-lite`, counting only requests that got an answer:

| What the request says | In the right language |
|---|---|
| Only the system instruction: "Write the answer in the language of the question" | 1 of 9 |
| The same, repeated after the question | 5 of 6 |
| Only the system instruction, with `thinking_level: medium` | 11 of 12 |
| **After the question: "the language of the question, which is not Thai"** | 12 of 12 |

So our code looks for Thai letters in the question and names the language itself. Thai questions were answered in Thai every time.

## The request

- `POST https://generativelanguage.googleapis.com/v1/interactions`, with the key in the `x-goog-api-key` header. [Create an interaction, v1](https://aistudio.google.com/api-reference/interactions-api/create-interaction?api-version=v1)
- `v1` is stable, `v1beta` may change. Structured output, thinking and system instructions are in both. [API versions](https://aistudio.google.com/api-reference/api-versions)
- `response_format` takes a JSON Schema and the reply follows it. `uniqueItems` and length limits are ignored, and Google says to always validate the values. [Structured output](https://aistudio.google.com/docs/structured-output)
- The text is in the `steps` of type `model_output`. A `thought` step can come before it. [Interactions API reference](https://aistudio.google.com/api-reference/interactions-api)
- `temperature`, `top_p` and `top_k` no longer do anything on Gemini 4 models. [Troubleshooting](https://aistudio.google.com/docs/troubleshooting)

## Errors

The body is `{"error": {"code": "...", "message": "..."}}`. [API errors](https://aistudio.google.com/docs/api-errors)

| Status | Code | Cause |
|---|---|---|
| 401 | `authentication` | The key is missing, wrong or expired. A new key can take a minute to work ([API keys](https://aistudio.google.com/docs/api-key)) |
| 402 | `payment_required` | Prepaid credit is used up |
| 403 | `permission_denied` | The key or its project is blocked, or needs verification |
| 429 | `rate_limit_exceeded`, `too_many_requests` | Too many requests per minute |
| 429 | `quota_exceeded` | The daily quota is used up. It resets at midnight Pacific time ([Rate limits](https://aistudio.google.com/docs/rate-limits)) |
| 500, 503, 504 | `api_error`, `service_unavailable`, `deadline_exceeded` | Google has a problem or is overloaded |

**A wrong key does not follow this table.** Measured on 2026-12-28 by sending a made-up key to `v1` and `v1beta`: the status is 400, not 401, and the body is a list with an older kind of error in it, `[{"error": {"code": 400, "status": "INVALID_ARGUMENT", "details": [{"reason": "API_KEY_INVALID", ...}]}}]`. A malformed request also gets 400, so the status alone does not tell the two apart.

## What Google does with the question

- `store` is `true` by default. `store: false` turns it off per request. [Data storage and retention](https://aistudio.google.com/docs/interactions-overview#data-storage-retention)
- On the paid tier, Google still logs prompts and answers for a limited time to detect misuse, whatever `store` says. [Zero data retention](https://aistudio.google.com/docs/zdr)
- On the free tier, Google uses prompts and answers to improve its products, and human reviewers may read them after the link to the key is removed. [Terms, Unpaid Services](https://aistudio.google.com/docs/terms#data-use-unpaid)

## Open points

1. **A 503 still happens**, in 5 of 98 requests. `/ask` then returns the search results and the cause.
2. **The free quota is not published.** Google shows it only in AI Studio. At one request every 1.3 seconds, the 19th got a 429.
3. **Terms to settle before the site is public (phase 5).** An app must not be directed at people under 18, and users in the EEA, Switzerland and the UK may only be served through the paid tier. [Terms](https://aistudio.google.com/docs/terms#use-restrictions)
