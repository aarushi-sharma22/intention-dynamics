"""LLM-judge client, rubric, cache and human-audit tools.

Provider-agnostic (Gemini native, any OpenAI-compatible endpoint, or a local model),
rate-limited with retries, and cached on disk. The cache of judge outputs is the record
of truth. A judge from the same model family as the model under test is refused.
Planned modules: ``client``, ``providers``, ``rubric``, ``cache``, ``audit``, ``budget``.
"""
