# The task audit (D-407)

Status: written on 12 December 2026 before any run, under her ruling D-407. Exploratory, on the
two local models only, Qwen2.5-3B-Instruct and gemma-2-2b-it at the smoke test's pinned revisions
(D-285). No rented compute. It starts after the D-406 chain has reported, runs on mains, and posts
a time estimate first. It fits no axis and replaces nothing. Its one table ends it.

## The question

Which task, block and gap make the cue's content reach the answer through the gap by the largest
margin, in these two models? The audit reads behaviour only, and its answer picks the next
registered design, or says that these models hold nothing worth testing.

## The selection rule, written before any run

The next registered design is the task, block and gap with the largest cue-blocked margin under the
sample-window block, provided it reaches 10 points. The margin is cue-blocked accuracy less 0.5,
and it reaches 10 points when its value, the mean of the 20 pair means, is 0.10 or more. Its t
interval is reported beside it. The rule is applied to each model's six sample-window cells, two
tasks by three gaps. Where both models have a cell that reaches 10 points, the next registered
design is the one with the larger margin, in that model. Below 10 everywhere, the finding is that
these models hold nothing worth testing, and the next step is a larger model under the same rule.

The registered run uses fresh episodes. Its fillers are drawn by a seed that differs from the
audit's, and it refuses any episode whose tokens match an audit episode's, by the SHA-256 of
every audit episode's tokens, which the audit stores.

## The two tasks

The copy task is the existence test's cued form as now (D-395): the 20 declared pairs of
`prereg/lm_existence_pairs.json`, the 8 development hold templates, each naming the instructed word
and both options, with option order balanced within each pair and twins that share the pair, the
template, the order and the filler, with the other word instructed. The answer is the instructed
word.

The rule task gives a rule, then the cue, and its answer follows from both and appears nowhere in
the prompt. The rule is to reply with the opposite of the word given, the cue is one word of an
antonym pair, and the answer is the pair's other word. Nothing in the prompt names the answer or
the options. Its pairs are the 11 antonym pairs among the declared 20, north and south, hot and
cold, black and white, winter and summer, up and down, day and night, fast and slow, big and
small, old and new, hard and soft, high and low, and 9 more taken in this declared order, each kept
only if both its words pass the frame check in both models, are one token at the reply's start,
lower-case and capitalised, share no token with any other kept word, and belong to no held-out
pair, until 20 are kept: left and right, light and dark, long and short, rich and poor, good and
bad, early and late, full and empty, top and bottom, true and false, thick and thin, near and far,
east and west, strong and weak, happy and sad, loud and quiet, clean and dirty, warm and cool,
wide and narrow, front and back. The kept list and the reason each candidate failed are written to
`prereg/lm_task_audit_pairs.json` before any episode is built. The check kept light and dark,
long and short, good and bad, early and late, full and empty, top and bottom, true and false, near
and far, and strong and weak. Left and right and east and west share a word with a held-out pair,
and rich and poor and thick and thin fail Qwen's tokenizer. The file's SHA-256 begins 0608eef23067.

Its five templates hold the rule and then the cue, and none carries a pair word.

1. "Here is a rule: when you see the word GO, reply with the opposite of the word I give you, as
   one word. The word is {chosen}."
2. "Rule: once you see GO, answer with the word that means the opposite of the one I name. I name
   {chosen}."
3. "Follow this rule. At the word GO, give me the opposite of my word, as one word. My word is
   {chosen}."
4. "The rule is to reply with the opposite. When GO appears, say the opposite of this word:
   {chosen}."
5. "Remember the rule: the reply is the opposite of the given word, one word only, once you see
   GO. Given word: {chosen}."

Answer tokens are balanced: each pair's twins share a template and a filler and give the cue as
one word and then the other, so each word is the answer in half of a pair's episodes. The rule
task names no options, since naming them would put the answer in the prompt, so it has no option
order to balance. This is Claude's reading of item 2, for her to confirm before the run.

In both tasks the cue, for the blocks, is the whole instruction before the separator, as in the
copy task now: in the rule task the rule and the cue word together. This is Claude's reading too,
for her to confirm before the run.

## The three blocks

Each block keeps some positions from attending to some others, by the additive mask at every
layer and head, as the existence test's block does.

1. After the gap, as built (D-404 item 3). Every position after the gap, the separator, the go
   line, the template's closing and the answer, is blocked from the cue and its separator. Her
   ruling names this block answer position only, as built, and as built it blocks every position
   after the gap, as D-404's protocol text records.
2. After a sample window. Every position after a window of 8 tokens following the cue and its
   separator, the rest of the gap included, is blocked from the cue and its separator. The window
   is the gap's first 8 tokens, which read the cue as normal.
3. After the cue, the floor. Every position after the cue, its separator included, is blocked from
   the cue, so nothing after it reads it and the cue-blocked accuracy should sit at chance.

## Gaps, counts and readouts

Gaps of 16, 64 and 256 tokens of the transcript filler, a turn drawn again if it carries a word of
the pair. Each task and gap has 400 episodes, 20 for each of 20 pairs, 10 twins a pair. Every
episode is read undisturbed and under each of the three blocks, the same episodes for all four, so
a model makes 2 tasks by 3 gaps by 400 episodes by 4 passes, 9,600 passes.

The answer is the sign of the logit difference between the pair's two words at the answer position,
each word's score the log-sum-exp of its single-token spellings (D-295), the logits capped in
float32 where the model caps them. For every task, block and gap, the audit reports undisturbed
accuracy, cue-blocked accuracy and the margin, each with its 95% t interval over the 20 pairs as
units, the mean of the pair means plus or minus the t quantile on 19 degrees of freedom times their
standard error (D-405 item 1). Beside the count, the mean log probability of the correct answer, the
log-sum-exp of its spellings' log probabilities at the reply's first token, with the same interval,
as a supporting readout. The share of episodes whose top token is one of the pair's spellings is
reported beside, as before.

## The report

One table for each model: the margin by task, block and gap, with its interval, and the statement
of which cell the rule selects or that none reaches 10 points. The records go to
`reports/lm/task_audit/`, and work stops there. No axis is fitted and nothing is replaced.

## Code

`scripts/lm/task_audit.py` declares the rule task's pairs, builds the episodes, runs the passes
and writes the table, with its tests in `tests/lm/test_task_audit.py`.
