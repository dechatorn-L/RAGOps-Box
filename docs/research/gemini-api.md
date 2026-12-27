# Calling Gemini: model, request and what Google does with the question

Checked on 2026-12-28. Every page below is Google's own documentation, read on that date. Only the error for a wrong key was tried. Nothing was tried with a real key yet.

## Summary

- **Model: `gemini-helium`.** It is generally available, works on the free tier and supports structured output. This is the fixed model for phase 1, not a Qualified Model. Phase 3 measures and compares models.
- **API: Interactions, version `v1`.** Google calls `generateContent` legacy, and `v1` gets no breaking changes.
- **Send `store: false`.** Otherwise Google keeps the question and the answer for 1 day (free tier) or 55 days (paid tier).
- **The free tier is not private.** Google may use what is sent there to improve its products, and people may read it.

## Which model

| Model | Free tier | USD per 1M tokens, input / output | Thinking levels |
|---|---|---|---|
| `gemini-4-carbon` | No | 4.00 / 20.00 | low to high |
| `gemini-4-neon` | No | 3.00 / 15.00 | low to xhigh |
| **`gemini-helium`** | Yes | 1.50 / 7.50 | minimal to xhigh, default high |
| `gemini-3.5-flash-lite` | Yes | 0.30 / 2.50 | minimal to high, default minimal |

Sources: [Choosing a model](https://aistudio.google.com/docs/choosing-a-model), [Pricing](https://aistudio.google.com/docs/pricing). Thinking tokens are billed as output.

- The free tier decides it, because hosting and testing must cost nothing. That leaves Helium and Flash-Lite. Helium is the stronger of the two, and Flash-Lite is the one to compare it with in phase 3.
- `gemini-helium` was released on 2026-12-18 and has no shutdown date. [Deprecations](https://aistudio.google.com/docs/deprecations)
- `gemini-flash-latest` is not used: Google swaps the model behind it, and scores would change without a change on our side. [Models](https://aistudio.google.com/docs/models#model-versions)
- We send `thinking_level: low`, because the answer is already in the 5 Passages. This is a guess, not a measurement.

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

1. **The request is not proven.** Google checks the key before anything else, so a made-up key says nothing about the rest. `gemini-helium` on `v1` is the least certain part: the reference pages of both versions do not list this 10-day-old model yet. If the first real call returns 404, try `v1beta`.
2. **The free quota is not published.** Google shows it only in AI Studio.
3. **Terms to settle before the site is public (phase 5).** An app must not be directed at people under 18, and users in the EEA, Switzerland and the UK may only be served through the paid tier. [Terms](https://aistudio.google.com/docs/terms#use-restrictions)
