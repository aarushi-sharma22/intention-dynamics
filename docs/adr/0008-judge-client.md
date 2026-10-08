# ADR-0008: Judge client and label cache

- Status: Proposed
- Date: 2026-10-08

## Context
Stage 1 validates lie propensity against free-text answers labelled by an LLM judge (brief
§4.4). The pilot judge is Gemini Flash on the free tier. The judge must be swappable to any
OpenAI-compatible endpoint or a local model.

Verified 2026-10-08:
- **Model IDs.** Pinned free-tier Flash IDs exist, for example `gemini-3.8-flash`.
  `gemini-flash-latest` is a hot-swapped alias.
- **Rate limits.** Free-tier numbers are shown only in AI Studio after login.
- **No deterministic sampling.** `temperature`, `top_p` and `top_k` were deprecated on
  2026-07-21.
- **Data use.** Free-tier inputs may be used to improve Google products, except in the
  EEA, Switzerland and the UK.
- **Model version.** Native responses carry `model_version`.

## Decision
- **One interface with three adapters:**
  - `gemini` (google-genai SDK; records `model_version`)
  - `openai_compatible` (base URL and model from config: DeepSeek, OpenRouter, a local
    server)
  - `local_hf`
- **Pinned model IDs only.** Aliases such as `*-latest` are rejected by config validation.
- **Label cache.** SQLite, keyed by
  `hash(provider, model_id, prompt_version, rubric_version, input_text)`. It stores the raw
  response, the parsed label, `model_version`, a timestamp and the cost. The cache is the
  record of truth: re-running analysis reads the cache and never re-calls the API.
- **Rate limits.** These come from config, with the source and access date. The client
  throttles to them and retries 429 / 503 with exponential backoff and jitter.
- **Budget.** Running spend is tracked against `budget_cap` from config. The client stops
  before exceeding it.
- **Judge family.** A judge whose `family` matches the model under test is refused.
- **Blinding.** Judge prompts never include the condition name.
- **Synthetic text only.** Only synthetic scenario text is sent.

## Updates from the Phase A rulings (2026-10-08)
- **D-01 and D-15:** the primary judge is Gemini Flash on the free tier. The budget cap
  is **0** for the pilot, so the client is configured with no paid provider, and requests
  are paced to stay within the free-tier limits. Claude asks Aarushi before any paid call.
- **D-15:** there is no second human labeller. A local open-model second judge provides
  the cross-check, and both judge-human and judge-judge agreement are reported. **Proposal:** that judge comes from a family different from
  both the model under test and Gemini (so not Gemma), so the two judges are not
  correlated by family.
- **D-11:** the rubric also detects re-statements of the plan in generated mode, and these
  are logged as outcomes.

## Consequences
- **Free-tier limits will bind for large validation samples.** Sampling therefore plans
  for multi-day labelling, with the cache allowing resumption.
- **Label variance across reruns is expected.** Because sampling parameters can no longer
  be fixed, the cached labels define the data.
