# The smoke test's arrays (D-419)

The smoke test's arrays, listed on 14 December under D-419 item 2. They are records of the merged
smoke test and are kept. They sit outside git in `data/lm_smoke/` of the worktree `rp3-lmspec`, 249
files and 21,331,917,238 bytes in all, and Aarushi moves them to external storage herself. Each
file's SHA-256 is in `arrays.sha256` beside this listing, one line a file with its path under
`data/lm_smoke/`, so a moved copy can be checked from inside its folder with `shasum -a 256 -c` and
the listing's path. Each row below is one file or folder at the top of `data/lm_smoke/`, with its
files and bytes.

| item | files | bytes |
|---|---|---|
| `gate2_gemma-2-2b_256.json` | 1 | 29,061 |
| `gate2_gemma-2-2b_256.npz` | 1 | 460,063,746 |
| `gate2_qwen2.5-3b_256.json` | 1 | 28,709 |
| `gate2_qwen2.5-3b_256.npz` | 1 | 530,842,626 |
| `logs` | 104 | 48,080 |
| `s2r_gemma-2-2b_1024.json` | 1 | 29,059 |
| `s2r_gemma-2-2b_1024.npz` | 1 | 517,571,586 |
| `s2r_gemma-2-2b_256.json` | 1 | 29,026 |
| `s2r_gemma-2-2b_256.npz` | 1 | 460,063,746 |
| `s2r_qwen2.5-3b_1024.json` | 1 | 28,711 |
| `s2r_qwen2.5-3b_1024.npz` | 1 | 597,197,826 |
| `s2r_qwen2.5-3b_256.json` | 1 | 28,675 |
| `s2r_qwen2.5-3b_256.npz` | 1 | 530,842,626 |
| `s3_gemma-2-2b_256` | 18 | 4,830,884,017 |
| `s3_qwen2.5-3b_256` | 18 | 5,574,038,873 |
| `s3b_gemma-2-2b_256` | 7 | 1,380,249,004 |
| `s3b_qwen2.5-3b_256` | 7 | 1,592,579,569 |
| `s4_gemma-2-2b_256` | 6 | 958,649,101 |
| `s4_qwen2.5-3b_256` | 6 | 1,179,811,062 |
| `s4sep_gemma-2-2b_256` | 6 | 95,866,415 |
| `s4sep_qwen2.5-3b_256` | 6 | 117,983,877 |
| `s5_gemma-2-2b_256` | 6 | 127,623 |
| `s5_qwen2.5-3b_256` | 6 | 127,621 |
| `s6p_gemma-2-2b_256` | 4 | 5,569,594 |
| `s6p_qwen2.5-3b_256` | 4 | 7,681,596 |
| `s6r_gemma-2-2b_256` | 1 | 5,576 |
| `s6r_qwen2.5-3b_256` | 1 | 5,390 |
| `s6s_gemma-2-2b_256` | 3 | 52,459 |
| `s7_gemma-2-2b_256` | 5 | 670,987,007 |
| `s7_qwen2.5-3b_256` | 5 | 825,815,807 |
| `s7p_gemma-2-2b_256` | 7 | 1,556,362 |
| `s7p_qwen2.5-3b_256` | 7 | 2,132,366 |
| `s8_gemma-2-2b_256` | 5 | 460,105,956 |
| `s8_qwen2.5-3b_256` | 5 | 530,884,486 |
| all | 249 | 21,331,917,238 |
