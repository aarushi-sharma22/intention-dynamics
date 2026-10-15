# Cross-dataset page: Inagaki 2019 and Li 2016

This page is being built under issue #67. It will set the two datasets side by side once
the Li data card exists. The part below is recorded now, by Aarushi's ruling D-56.

## How each dataset silenced ALM, and where its files say so

The two datasets use different silencing methods.

Inagaki's session files name the stimulus in each trial-type label, such as
`Bstim_ALM_half_delay_03mW_dur1000_8spots`. They do not name the opsin. The opsin comes
from the authors' SI tables, which give each mouse's genotype: PV-ires-Cre x Ai32 for 14
mice, and PV-ires-cre without Ai32 for HI107 (trap T-I28). Each processed Inagaki session
records it as `opsin_status`.

Li's NWB files state each mouse's genotype in the file itself
(`general/subject/genotype`). DANDI lists two genotypes across the dandiset,
PV-ires-Cre x rosa-Cag-lsl-ReaChR-mCitrine and VGAT-ChR2-EYFP (trap T-L06). The three
files opened so far name one stimulation site, "left ALM", with excitation at 594 nm.
They hold no per-trial silencing record (trap T-L02), so the per-trial labels will come
from the CRCNS alm-3 copy (D-53).
