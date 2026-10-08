# Judge configs

Added in M3 (issue `m3-judge`, ADR-0008). Each judge config pins an exact model ID (aliases
such as `*-latest` are rejected), the provider, the prompt and rubric versions, the budget
cap, and the rate limits. **Free-tier Gemini rate limits are not on the public docs page**
(verified 2026-10-08); copy them from Google AI Studio and record the access date in the config.
