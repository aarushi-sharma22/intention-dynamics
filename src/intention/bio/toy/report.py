"""Fixed text of the toy mouse report: its opening, its known limits and its notes on the
laser threshold sweep. The report builder of a later pull request adds the tables and
figures from runs."""

from __future__ import annotations

OPENING = (
    "Nothing in this report is a result about mice. It describes a simulated brain whose "
    "landscape was chosen, run to test the fitting code against a known answer."
)

#: What the toy does not model, each stated as a limit (Stage 1 brief, section 5).
KNOWN_LIMITS = (
    "The cells carry no non-selective ramp. A cell's rate depends on the ball's position "
    "and on nothing that grows through the delay on its own.",
    "There is no sequential activity. Every cell's rate depends on the ball's position at "
    "the same moment, so no cell fires in a sequence tied to time in the trial.",
    "Spikes are independent given the ball's position, so there is no correlated noise "
    "across cells.",
    "The store is a single variable, z.",
    "The fake sinusoid is a raised cosine, which stays below the 10% line about 5.1 ms per "
    "cycle. Li's real waveform stays below it about 9.4 ms per cycle (T-L25, D-84).",
    "The true rise count is a definition: the number of cycles whose noiseless crest "
    "reaches the 10% line. Near the end of the ramp the crests fade through that line, so a "
    "measured count that differs there is a property of the definition, not an error of "
    "rule C6 (D-88).",
    "The laser noise grows linearly with power, from Li's median before light onset to its "
    "plateau median at the 12 mW peak (D-87). Li's noise was measured only before onset "
    "and on constant-light plateaus, so the line between them is assumed.",
)

#: Notes printed with the laser threshold sweep.
SWEEP_NOTES = (
    "The rise-wait grid, 0, 1, 2, 4, 6, 8, 10 and 12 ms, brackets the toy's 5.1 ms and Li's "
    "9.4 ms below the 10% line per cycle (D-86).",
    "The stress level applies Li's plateau 95th percentile in the same way as the default: "
    "the noise grows with power and reaches it at the 12 mW peak (D-87).",
)


def known_limits_markdown() -> str:
    return "\n".join(f"- {limit}" for limit in KNOWN_LIMITS) + "\n"
