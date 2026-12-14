# A plan for a larger language model, for Aarushi's approval

Written under D-427 item 4, after the task audit's finding (D-428). It is a plan and rents nothing.
Nothing is rented, downloaded or run from this plan until Aarushi writes her approval with the
quoted price.

## Why a larger model

The task audit's selection rule was written before its run: below 10 points everywhere, the finding
is that these models hold nothing worth testing, and the next step is a larger model under the same
rule (D-407 item 1). On 14 December no cell in Qwen2.5-3B-Instruct or gemma-2-2b-it qualified
(D-428). The audit in full is in `docs/lm_task_audit_finding.md`.

## The stop rule

The larger model runs the audit under the same selection rule and nothing else until a cell passes.
The same rule means the same two tasks, the same three gaps and blocks, 400 episodes a cell, the
accuracy gate at 0.90, the margin at 0.10 and the readability condition at 3,200 episodes. No lens,
existence test or other reading runs on the larger model before a cell passes, and if none passes,
work on it stops and is reported.

## The candidates

Parameter counts are from the models' Hugging Face records, read on 14 December 2026. Memory for the
audit's cells is the 16-bit weights plus about 1.5 GB for one forward pass of the longest cell,
under 400 tokens, with the logits kept in 32 bits.

| model | parameters | layers, width | licence | 16-bit weights | memory for the audit | published lens |
|---|---|---|---|---|---|---|
| Qwen2.5-7B-Instruct | 7,615,616,512 | 28, 3,584 | Apache 2.0 | 15.2 GB | about 17 GB | yes, fitted on 485 prompts, 694 MB |
| gemma-2-9b-it | 9,241,705,984 | 42, 3,584 | Gemma terms, gated | 18.5 GB | about 20 GB | yes, fitted on 453 prompts, 1.05 GB |
| Qwen2.5-14B-Instruct | 14,770,033,664 | 48, 5,120 | Apache 2.0 | 29.5 GB | about 31 GB | no |

None fits on the Mac, which has 16 GB in all. The published lenses are in the Hugging Face
repository neuronpedia/jacobian-lens at revision 2ae64b40, the same set as Gemma's lens already
used, each fitted on wikitext-103 with the code of arXiv 2607.15495 and the same settings as that
lens. That repository has no lens for Qwen2.5-14B in either form. It does hold lenses for other
models near these sizes, such as Llama 3.1 8B and the Qwen3 models at 8B and 14B, which are not
candidates here.

## Two candidates are held out

Qwen2.5-7B-Instruct and Qwen2.5-14B-Instruct are on the list of models held out under L-06 in the
smoke test (D-285), set aside never to be loaded there. Running the audit on either would load a
held-out model. gemma-2-9b-it is not on that list. Both Qwen models are costed below as asked, and
either needs Aarushi's ruling on the holdout before it could run.

## The audit's timings on the Mac

Each model made 11,200 single forward passes on an Apple M4 with 16 GB, in 16-bit weights. Before
the run, a timing check gave the seconds a pass at each gap.

| model | wall time | time computing | load beside it | seconds a pass at gaps 16, 64 and 256 |
|---|---|---|---|---|
| Qwen2.5-3B-Instruct | 15:23:46 to 17:53:04, 2.49 h | 1.91 h, less a 35 minute pause off mains | load average near 58 | 0.279, 0.315, 0.651 |
| gemma-2-2b-it | 17:53:05 to 18:49:29, 0.94 h | 0.94 h | load average near 6 | 0.256, 0.233, 0.503 |

Qwen's time was lengthened by another project's jobs running beside it, so estimates scaled from it
are on the long side.

## Estimated hours on one rented GPU

Hours on a card are the Mac's hours for the model of the same family, times the ratio of parameter
counts, divided by the card's speed over the Mac on this script. Qwen candidates scale from
Qwen2.5-3B and gemma-2-9b-it from gemma-2-2b. The speed is not measured. On the Mac each pass is
limited by compute: the timing check's 0.28 to 0.65 s a pass fits a 3 billion parameter model over a
few hundred tokens at the M4's few TFLOPS. On a rented card the compute of a pass takes
milliseconds, and the fixed cost of a pass with a mask on every layer, run one episode at a time,
limits the gain. I take an A100 with 40 GB at 15 times the Mac and an H100 SXM with 80 GB at 25
times, and give each time with a range of half to twice. A rental adds about half an hour to start
the machine, install the environment, download the model and copy and check the episodes.

| candidate | ratio to its small model | Mac hours, scaled | A100 40 GB, audit | A100, with setup | H100 80 GB, audit | H100, with setup |
|---|---|---|---|---|---|---|
| Qwen2.5-7B-Instruct | 2.47 | 4.7 | 19 min (9 to 38) | 0.81 h (0.66 to 1.13) | 11 min (6 to 23) | 0.69 h (0.59 to 0.88) |
| gemma-2-9b-it | 3.54 | 3.3 | 13 min (7 to 27) | 0.72 h (0.61 to 0.94) | 8 min (4 to 16) | 0.63 h (0.57 to 0.77) |
| Qwen2.5-14B-Instruct | 4.79 | 9.1 | 36 min (18 to 73) | 1.11 h (0.80 to 1.72) | 22 min (11 to 44) | 0.86 h (0.68 to 1.23) |

The rented run would start with the same timing check as the Mac's, which replaces these estimates
within its first minutes.

## The lens, needed only after a cell passes

For Qwen2.5-7B-Instruct and gemma-2-9b-it the lens is published, and the vectors come from it by a
matrix product with the model's own final norm and output weights, as for gemma-2-2b. That is a
download of under 1.1 GB and a few minutes, taken here as 0.1 h.

For Qwen2.5-14B-Instruct the lens would be computed by the route of D-416 and D-417, each answer
word's vector from the model's own Jacobians over the 337 wikitext prompts. D-416 estimated the
route for Qwen2.5-3B on the Mac at about 5 hours per 1,000 prompts, by arithmetic and unmeasured, so
about 1.7 h for 337. Scaled by parameters, that is about 8.1 h at the Mac's speed and about 19
minutes on an H100 (10 to 39). The backward pass's graph, about 3 GB for Qwen2.5-3B, grows to about
10 GB with the 14B model's layers and width, so the route needs about 40 GB and does not fit on a 40
GB card. The route has not yet passed its own check: D-417 item 2 compares Gemma's route with
Gemma's published lens on the Mac, a median cosine of at least 0.9 in every third of the layers,
estimated at about 1.4 h on the Mac, unmeasured and not yet run.

## The price

Lambda's public price page, https://lambda.ai/pricing, read on 14 December 2026 at 22:24:12 UTC,
on-demand instances with one GPU, plus applicable sales tax:

| card | memory | price per hour |
|---|---|---|
| NVIDIA A100 SXM | 40 GB | $1.99 |
| NVIDIA H100 PCIe | 80 GB | $3.79 |
| NVIDIA H100 SXM | 80 GB | $4.89 |

The totals use the A100 SXM at $1.99 and the H100 SXM at $4.89. On-demand cards are offered first
come, first served, so a card may not be free when wanted, and the price is read again at approval.

| candidate | card | audit alone | audit and lens |
|---|---|---|---|
| Qwen2.5-7B-Instruct | A100 40 GB | $1.62 ($1.31 to $2.24) | $1.82 ($1.51 to $2.44) |
| Qwen2.5-7B-Instruct | H100 80 GB | $3.36 ($2.90 to $4.28) | $3.85 ($3.39 to $4.77) |
| gemma-2-9b-it | A100 40 GB | $1.44 ($1.22 to $1.88) | $1.63 ($1.41 to $2.08) |
| gemma-2-9b-it | H100 80 GB | $3.09 ($2.77 to $3.74) | $3.58 ($3.26 to $4.23) |
| Qwen2.5-14B-Instruct | A100 40 GB | $2.20 ($1.60 to $3.41) | the route does not fit |
| Qwen2.5-14B-Instruct | H100 80 GB | $4.23 ($3.34 to $6.01) | $5.81 ($4.13 to $9.17) |

## The cheapest and the fastest

The cheapest route that fits in memory is gemma-2-9b-it on one A100 with 40 GB: about 0.7 h and
$1.44 for the audit, and $1.63 with its published lens. It is also the only candidate not held out.
The fastest is gemma-2-9b-it on one H100 SXM with 80 GB: about 8 minutes of audit and 0.63 h with
setup, for $3.09.

For each candidate the A100 is the cheaper card for the audit, since every candidate's audit fits in
40 GB. For Qwen2.5-14B-Instruct with its lens, the H100 is the cheaper route, $5.81, against $6.22
for the audit on an A100 and a second rental of an H100 for the route. Under the stop rule the lens
is computed only after a cell passes, so the audit would come first in any case.

## If the small models failed on accuracy, or on the margin

A failure on accuracy means the model does not do the task reliably even with the cue in view, so
the audit cannot ask whether the cue is carried through the gap. A larger model that does the task
well is then the natural next step, and passing the gate with scale is likely. Qwen2.5-3B failed
partly in this way: its accuracy with the cue in view fell with the gap, from 0.915 to 0.785.

A failure on the margin, with accuracy in hand, means the model does the task when it can see the
cue, but almost none of the cue reaches the answer once the answer and the rest of the gap are
blocked from it. That is gemma-2-2b's case in all three cells that passed the gate, with window
margins of 0.008 or less. A larger model may carry more through the gap, but scale is not known to
change this. If a larger model passes the gate and still fails the margin, the finding would be
about this task in this kind of model rather than about size, and a change of task would need a new
ruling.

## What a rental would carry

1. The repository's code and the episodes. The held-out list file goes with them and is read only
   for its hash, as on the Mac, and nothing in it is printed.
2. The Hugging Face token, from the rented machine's environment only. gemma-2-9b-it is gated, and
   its access under Aarushi's account has not been checked.
3. The records come back to the Mac and into the repository as the audit's records do now.

## What Aarushi decides

1. Whether to approve a candidate, a card and the quoted price, or none.
2. Whether Qwen2.5-7B-Instruct and Qwen2.5-14B-Instruct leave the L-06 holdout, or stay out of this
   plan.
