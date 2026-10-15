"""Write the synthetic Inagaki 2019 fixtures under tests/bio/fixtures/inagaki2019/.

The files copy the structure of the real ``*_units.mat`` files and SI tables: the same
field paths, MATLAB classes and label grammar. Every value is invented and means nothing.

    uv run python tests/bio/fixtures/make_fixtures.py
"""

from __future__ import annotations

import zipfile
from pathlib import Path
from typing import Any

import numpy as np
from scipy.io import savemat

HERE = Path(__file__).resolve().parent
ROOT = HERE / "inagaki2019" / "SiliconProbeData"
NAN = float("nan")

UNIT_FIELDS = (
    "SpikeTimes", "Trial_idx_of_spike", "Depth", "SpikeWidth", "FA", "SNR", "Trial_info",
    "Behavior", "Spike_shpe_info", "Meta_data", "channel", "shank",
)  # fmt: skip


def cell(items: list[str]) -> np.ndarray:
    out = np.empty((1, len(items)), dtype=object)
    for i, item in enumerate(items):
        out[0, i] = item if item else np.zeros((0, 0))
    return out


def row(values: list[float]) -> np.ndarray:
    return np.asarray(values, dtype=float).reshape(1, -1)


def parameters(session: str, behav_type: str) -> dict[str, Any]:
    return {
        "Data_foldername": f"{session}_trial1_9",
        "Good_ch_shank1": row([3, 7]),
        "Good_ch_shank2": row([3, 9]),
        "Behav_type": behav_type,
        "PSTH_StartTime": 0.0,
        "PSTH_EndTime": 6.0,
        "Depth_dir": 1.0,
        "Probe_name": "",
        "Probe_type": "",
        "N_rig": 0.0,
        "Sample_Rate": 25000.0,
        "Voltage_Gain": 200.0,
        "JRC": {"feature": "pca 2", "dc": 0.5, "cut": "regression", "cut_thr": 0.125},
        "base_folder_name": "Z:\\synthetic\\Sorted",
        "save_matfile_name": f"{session}_JRC_units.mat",
        "save_figfile_name": f"data\\units_figs\\{session}",
        "Scale_In_uv": 0.4,
        "T_Axis_Spike": row([4e-05, 8e-05]),
        "T_Axis_PSTH": row([0.0, 0.001]),
    }


def write_session(
    path: Path,
    *,
    session: str,
    behav_date: str,
    behav_type: str,
    trial_info: dict[str, Any],
    behavior: dict[str, Any],
    spikes: list[tuple[list[float], list[int]]],
) -> None:
    units = np.empty((1, len(spikes)), dtype=[(f, object) for f in UNIT_FIELDS])
    for k, (times, trials) in enumerate(spikes):
        lo, hi = min(trials), max(trials)
        units[0, k] = (
            np.asarray(times, dtype=float).reshape(-1, 1),
            np.asarray(trials, dtype=float).reshape(-1, 1),
            400.0 + 100 * k,
            0.6,
            0.0,
            12.0,
            {**trial_info, "Trial_range_to_analyze": row([lo, hi])},
            behavior,
            {
                "SpikeShape": np.ones((2, 1)),
                "SpikeShape_Per_Depth": np.ones((2, 3)),
                "T_Axis_SpikeShape": row([4e-05, 8e-05]),
            },
            {
                "parameters": parameters(session, behav_type),
                "data_matfile_name": f"Z:\\synthetic\\{session}.mat",
                "behav_matfile_name": f"data_@sound_delay_taskobj_{behav_date}a.mat",
            },
            3.0 + 4 * k,
            1.0 + k,
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    savemat(path, {"unit": units}, format="5", oned_as="row")


def fixed_session() -> None:
    types = ["l_n", "r_n", "r_s_Bstim_ALM_half_delay_03mW_dur1000_8spots",
             "l_s_Bstim_ALM_half_delay_02mW_dur1000_8spots", "",
             "l_s_Bstim_ALM_half_delay_005mW_dur1000_8spots"]  # fmt: skip
    responses = ["CL", "CR", "IR", "EL_CL", "", "NL"]
    behavior = {
        "Trial_types_of_response": cell(responses),
        "Trial_types_of_response_vector": row([2, 1, 3, 8, 0, 6]),
        "stim_trial_vector": row([0, 0, 4, 3, 0, 1]),
        "Delay_start": row([2.35, 2.35, 2.35, 2.35, 0, 2.35]),
        "Cue_start": row([4.35, 4.35, 4.35, 5.10, 0, 4.35]),
        "First_lick": row([4.6, 4.5, 4.7, 5.3, 0, NAN]),
        "Sample_start": row([1.2, 1.2, 1.2, 1.2, 0, 1.2]),
    }
    spikes = [
        ([0.5, 2.5, 4.4, 4.2, 4.3, 1.0, 3.0, 0.2], [1, 1, 1, 2, 2, 4, 5, 6]),
        ([4.1, 4.2, 2.0], [2, 3, 4]),
    ]
    write_session(
        ROOT / "FixedDelayTask" / "TS001_010120_units.mat",
        session="TS001_010120", behav_date="TS001_200102", behav_type="ALM_8spots_inact2",
        trial_info={"Trial_types": cell(types)}, behavior=behavior, spikes=spikes,
    )  # fmt: skip


def random_session() -> None:
    types = ["l_n_dd_50", "r_n_dd_200", "r_s_Bstim_ALM_half_delay_01mW_dur1000_8spots_dd_200",
             "l_s_Lstim_ALM_tag_dd_200", "r_s__no_sound_dd_60",
             "l_s__no_soundL_Lstim_ALM_sample_dur600_10mW_dd_60",
             "l_s_Bstim_ALM_half_delay_latter_15mW_dur1000_8spots_dd_200",
             "r_s_Bstim_ALM_half_delay_05mW_dur800_dd_180"]  # fmt: skip
    behavior = {
        "Trial_types_of_response": cell(["CL", "CR", "CR", "", "CR", "CL", "CL", "CR"]),
        "Trial_types_of_response_vector": row([2, 1, 1, 0, 1, 2, 2, 1]),
        "stim_trial_vector": row([0, 0, 1, 10, 2, 1, NAN, 2]),
        "Delay_start": row([2.6] * 8),
        "Cue_start": row([3.1, 4.6, 4.6, NAN, 3.2, 3.2, 4.6, 4.4]),
        "First_lick": row([3.3, 4.8, 4.9, NAN, 3.4, 3.5, 4.8, 4.6]),
        "delay_dur": row([0.5, 2.0, 2.0, 2.0, 0.6, 0.6, 2.0, 1.8]),
        "delay_dur_id": row([2, 6, 6, 6, 3, 3, 6, 5]),
        "Sample_start": row([1.47] * 8),
    }
    trial_info = {
        "Trial_types": cell(types),
        "Trial_onset_vector_original": np.arange(9, dtype=float).reshape(-1, 1) * 200 + 10,
    }
    spikes = [
        ([0.3, 2.9, 3.0, 4.0, 1.2, 2.2, 3.3, 0.9], [1, 1, 2, 3, 5, 6, 7, 8]),
        ([1.0, 1.1, 2.0], [2, 4, 7]),
    ]
    write_session(
        ROOT / "RandomDelayTask" / "withPerturbation" / "TS002_010220_units.mat",
        session="TS002_010220", behav_date="TS002_200102", behav_type="random_long_delay_bi_inact",
        trial_info=trial_info, behavior=behavior, spikes=spikes,
    )  # fmt: skip


def write_xlsx(path: Path, rows: list[list[str | float]]) -> None:
    """A minimal workbook: shared strings for text, plain values for numbers."""
    strings: list[str] = []
    cells = []
    for r, values in enumerate(rows, start=1):
        out = []
        for c, value in enumerate(values):
            ref = f"{chr(ord('A') + c)}{r}"
            if isinstance(value, str):
                strings.append(value)
                out.append(f'<c r="{ref}" t="s"><v>{len(strings) - 1}</v></c>')
            else:
                out.append(f'<c r="{ref}"><v>{value}</v></c>')
        cells.append(f'<row r="{r}">{"".join(out)}</row>')
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    rel = 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
    sst = "".join(f"<si><t>{s}</t></si>" for s in strings)
    types = 'xmlns="http://schemas.openxmlformats.org/package/2006/content-types"'
    sheet = '<sheet name="s" sheetId="1" r:id="rId1"/>'
    files = {
        "[Content_Types].xml": (
            f'<?xml version="1.0"?><Types {types}>'
            '<Default Extension="xml" ContentType="application/xml"/></Types>'
        ),
        "xl/workbook.xml": f"<workbook {ns} {rel}><sheets>{sheet}</sheets></workbook>",
        "xl/sharedStrings.xml": f"<sst {ns}>{sst}</sst>",
        "xl/worksheets/sheet1.xml": (
            f"<worksheet {ns}><sheetData>{''.join(cells)}</sheetData></worksheet>"
        ),
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, text in files.items():
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            zf.writestr(info, text)


def main() -> None:
    fixed_session()
    random_session()
    write_xlsx(
        ROOT / "FixedDelayTask" / "SI_table_2_bialteral_perturb.xlsx",
        [
            ["Session name", "Number of total units", "Genotype"],
            ["TS001_010120", 2, "PV-ires-Cre x Ai32"],
        ],
    )
    write_xlsx(
        ROOT / "RandomDelayTask" / "SI_table_3_random_delay_perturb.xlsx",
        [
            ["Session name", "Number of total units", "Genotype"],
            ["TS002_010220", 2, "PV-ires-cre"],
        ],
    )


if __name__ == "__main__":
    main()
