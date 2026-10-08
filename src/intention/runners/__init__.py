"""Stage runners: build, screen, calibrate, and pilot parts 1 to 3.

Runners are idempotent and resumable: each unit of work is keyed by a run ID derived from
the config hash, variant ID and seed, written atomically, and skipped when complete.
Planned modules: ``base``, ``build``, ``screen``, ``validate``, ``meter``, ``calibrate``,
``pilot_block``, ``pilot_push``, ``pilot_ramp``.
"""
