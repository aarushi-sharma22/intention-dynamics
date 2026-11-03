# The MAP's spike pass: the disk and transfer estimate

Built by `scripts/bio/map2024_spike_estimate.py` at 24d1943 before any spike was read (D-203), on DANDI 000363 version 0.230822.0128. Every file was streamed for its light protocol from the light events and go cues, and the units table and spike index of the late-light sessions for their ALM units, the good units labelled secondary motor area on the probes that target ALM. Spike times are stored contiguous and uncompressed, 8 bytes each, so a unit's read is its spikes' bytes rounded out to the reader's 64 KiB blocks, and a processed spike holds 24 bytes before compression, so storage is at most that, less the spikes outside every trial.

| files by protocol | early 46, late 122, none 6 |
|---|---|
| this estimate's own transfer | 0.197 GB |
| sessions estimated | 122 |
| ALM units a session, median and range | 30, 0 to 196 |
| ALM spikes | 64,863,290 |
| ALM pass, transfer | 0.695 GB |
| ALM pass, disk at most | 1.557 GB |
| every good unit on the ALM probes, the section 10 sensitivity, transfer | 1.854 GB |
| the same, disk at most | 4.192 GB |
