# The MAP's spike pass: the disk and transfer estimate

Built by `scripts/bio/map2024_spike_estimate.py` at 65557b7 before any spike was read (D-203), on DANDI 000363 version 0.230822.0128. Every file was streamed for its light protocol from the light events and go cues, and the units table and spike index of the early-light sessions for their ALM units, the good units labelled secondary motor area on the probes that target ALM. Spike times are stored contiguous and uncompressed, 8 bytes each, so a unit's read is its spikes' bytes rounded out to the reader's 64 KiB blocks, and a processed spike holds 24 bytes before compression, so storage is at most that, less the spikes outside every trial.

| files by protocol | early 46, late 122, none 6 |
|---|---|
| this estimate's own transfer | 0.127 GB |
| sessions estimated | 46 |
| ALM units a session, median and range | 47, 0 to 152 |
| ALM spikes | 24,518,584 |
| ALM pass, transfer | 0.275 GB |
| ALM pass, disk at most | 0.588 GB |
| every good unit on the ALM probes, the section 10 sensitivity, transfer | 1.168 GB |
| the same, disk at most | 2.601 GB |
