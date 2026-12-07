# Figure captions

## Figure 1, the mouse and the fly as one account

Figure 1 is drawn by `scripts/paper/build_figures.py` from committed tables and engine records
only. Every value it draws is listed with its source in `docs/paper/figures/figures_manifest.json`,
33 values. Aarushi looked at the figure on its look page on 7 December 2026, after the results
were redrawn as the engine stands after D-253, and wrote "fig 1 seen". The captions below are the
ones she saw beside it, word for word.

The build draws the figure twice. `fig1_account` carries short explanatory text inside its panels.
`fig1_account_lean` is the same drawing with that text left to the captions. The build stops if
the two draw different values.

### Captions as seen

a. The mouse's task and the model. A cue sets a plan to lick left or right, held through a 1.7 s
delay. Later inputs pass a gate whose gain falls from ×1.82 to ×0.18. A light pushes the store
directly. At go a comparator reads which side of the ridge the plan rests on.

b. The store's landscape with 32 engine runs under Chen's two-sided light, 16 cued each way, each
coloured by the valley it ends in. Three of the drawn runs cross the ridge. Over 4,000 runs the
engine ends on the wrong side 17.1% of the time with the light and 15.2% without.

c. The engine's predictions against the mice, as the engine stands after D-253. Undisturbed errors
in Chen 2021, a hit as registered, are now a miss. On the late light of DANDI 000363, registered
before scoring, 1 cell of 6 is a hit, and in the 5 misses the mice err more than the engine.

d. The fly's task and the model. The bar moves the compass, which reaches the held goal only
through a gate of gain 0.18. A light on the goal ring pushes the goal directly. A comparator turns
the fly by K sin(goal − heading), and the turning moves the compass.

e. The goal ring laid flat, with the valley where each run starts. In three engine runs of a 30 s
light at 111° the bump climbs toward the light. Goal changes move the valley, dotted, in two runs,
so after the light one bump returns to the old goal and two settle where the goal moved.

f. The engine's readings against the flies. The light's landing was fitted. After the light the
engine's goal returns far less often than the flies'. At bar jumps and sham onsets it moves less
often, Test A's open miss. Outside a trained span the signed change is a weak hit and its size a
miss.

### Files and how to check them

The PNGs, at 300 dpi, are 1,219,625 and 1,101,057 bytes. That passes the repository's 1024 KB
file limit, so they are not committed and `.gitignore` keeps them out. The PDFs, with vector text,
are committed. The PNG hashes below are those of the images on the look page. The PDFs carry no
creation date, so a rebuild matches them byte for byte too.

| File | Committed | SHA-256 |
| --- | --- | --- |
| `fig1_account.pdf` | yes | `23749b23db5785338d3c82917a646095f1c4cab021fa6b2ac6c0654d27fb9427` |
| `fig1_account_lean.pdf` | yes | `9a325c760e1a0001ac2a1dbcd6aae36f38f6f910211ff1a619e46c92ccf6f38c` |
| `figures_manifest.json` | yes | `a9d78c983a02278a2a6a57a4f2fcffed35f6d4b6ece7411fb0e72725dd76c962` |
| `fig1_account.png` | no | `68dcaaf6a9e5e690e04fdd26dcbb040d9496d863c9422005318ec3eeb606c2d9` |
| `fig1_account_lean.png` | no | `251472785384a66fc7c25d179a1c628c1be1dfc20e5a3a515412da1eed37d59a` |

To check, rebuild into an empty folder and compare:

    uv run python scripts/paper/build_figures.py OUT_DIR
    shasum -a 256 OUT_DIR/*

The hashes hold for matplotlib 3.11.2 as `uv.lock` pins it. Another matplotlib version may draw
the same figure with different bytes.

Figure 2 is not drawn yet. Its captions join this file when it is, and the figures go to one
paper-figures pull request once Figure 2 can be drawn and the Extended Data split is decided.
