"""The intention meter: per-layer linear readouts, their validation and loading.

Readouts (logistic regression or difference of means) are trained on calibration
episodes only, then frozen and loaded by name in later stages.
Planned modules: ``readout``, ``train``, ``validate``, ``store``.
"""
