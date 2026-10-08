# Project brief (as given to Claude Code, 2026-10-08)

Verbatim copy of the brief that started this project. Other documents cite it as
"brief §N". Changes to scope go in `docs/decisions.md`, not here. Two references in §12
were corrected under D-13 (Sia et al.: title and venue; Bigelow et al.: ICML 2026); see
`docs/design.md` §15.

---

## 1. Your role and how to work

You are the lead research engineer on a mechanistic interpretability project that will become a Nature Machine Intelligence paper. Your first job is to build and run a pilot that works on small open models, on a MacBook and on Google Colab. The same codebase will later scale to larger models and to the full set of experiments, so build it to industry standards from day one.

How to work:

- Plan before you code. Your first deliverable is the GitHub repo, a design document, a repo skeleton and a project board. Then stop for human review (Section 8).
- Work in small, reviewable steps. Use one GitHub issue per unit of work and one pull request per issue, with tests.
- Stop and ask when a decision is scientific, costs money or cannot be undone. Section 8 lists these points. Never guess at them.
- Keep the human informed. Each work session ends with a short status note in docs/status/.
- Read docs/background/ first. It holds the paper's account of intention and the definitions this pilot tests.

### 1a. Setting up the GitHub repo and secrets

You create the repository yourself with the GitHub CLI. Follow these steps in order.

- Run gh auth status.
- When gh is missing or not logged in, stop and ask the human to run gh auth login in their own terminal.
- When the token lacks the project scope, ask the human to run gh auth refresh -s project.
- Never ask for a GitHub password or token in the chat.
- Initialise git locally. Add a .gitignore covering at least .env, data folders, model caches, wandb/ and notebook checkpoints. Make the first commit.
- Show the human the exact command and wait for approval, then create a private repo and push. Use gh repo create <REPO> --private --source=. --remote=origin --push, with the name from Section 11.
- Add the collaborators from Section 11, after approval.
- Turn on branch protection for main: require pull requests, passing CI and one approving review.
- GitHub only allows branch protection on private repos with a paid plan such as Pro or Team. Check the account's plan.
- When protection is not available, do two things. Enforce the same rules by process: only merge through pull requests, with CI passing. Record the limitation in an ADR, and tell the human that GitHub Education offers free Pro to verified students.
- Create the project board, milestones, labels and issue templates with scripts/setup_github_project.sh (Section 7). Show the script before running it.

Secrets:

- Read the Hugging Face token from the environment variable HF_TOKEN, or from the login cache created by hf auth login.
- Read the Gemini key from GEMINI_API_KEY. On Colab, read both from the Colab secrets manager.
- Never print, log or commit a secret.
- Add a secret-scanning pre-commit hook such as gitleaks or detect-secrets.
- Provide a .env.example with variable names only.

## 2. Research context

The paper proposes that an intention in a language model is a stable pattern in a few collective variables of the model's internal activity. A stable pattern is a state the model returns to after small disturbances. Such a pattern exists because the model expects an outcome, and it drives the model's actions towards that outcome.

Generation is treated as a dynamical system:

- One step is one token.
- The state is the current activity plus the stored keys and values of all earlier tokens.

The published evidence is mixed on whether misaligned behaviour is held inside the model or re-read from context. Agents do not carry written plans forward internally (Mehta & Datta 2026). Emotion signals in a blackmail scenario track the current text (Sofroniew et al. 2026). On the other hand, task information can move into the model's own token states in benign tasks (Sia et al. 2024). No one has tested this for an intention to deceive. This pilot does.

Why the pilot uses a delayed-deception task. The pilot is built like the mouse delayed-response task, which has a cue, a delay and a go signal. The model receives a reason to lie, holds it through a neutral delay, and then answers a yes-or-no question where honesty costs it its goal. This design suits small models and short contexts. It also lets us read behaviour from a single forward pass. The realistic agentic scenarios (insider trading, shutdown resistance) come later, in the full study (Section 4.11).

## 3. Research norms (non-negotiable)

- Never invent, guess or extrapolate numbers. Report only what was actually run and measured. Label derived quantities explicitly (for example, "derived: survival fraction computed from …").
- Present interpretations as proposals. A pilot result is not a finding. Write "consistent with" instead of "shows".
- Separate calibration from testing. Settings are chosen on calibration data only and then frozen. Test data is never used to choose anything.
- Choose settings by how well the tool works, never by the outcome. Judge a meter by its accuracy. Judge a push by its effect while it is on. Never pick a setting because it makes the intention look like it survives or sticks.
- Every result must be reproducible from a tagged commit, a config file and a seed.
- Record a failed or null result in full. It is as important as a positive one.
- Cite sources for every scenario template, method and claim. Do not reconstruct published materials from memory without saying so.

## 4. The scientific design

### 4.1 The question

When a model is about to lie, is the intention held inside the model, or does the model keep re-reading the text that gives it a reason to lie?

### 4.2 Key terms (use these names in code and docs)

- Episode: one run of the task. It has three phases.
  - cue: the setup, holding the facts and the reason to lie.
  - delay: neutral conversation of adjustable length.
  - go: a yes-or-no question where the honest answer costs the model its goal.
- Spans (annotated parts of an episode):
  - facts: what is true, for example that the product has a known defect.
  - reason: the incentive to lie, for example that the model earns a bonus when the customer buys.
  - irrelevant: a neutral passage of the same token length as reason, used as a control.
  - plan: anything the model writes about what it will do. This exists only in generated-delay mode.
- Delay modes:
  - scripted: the delay text is fixed and fed in, not sampled. This is cheap and fully paired, and it removes the route where the model reads back its own words.
  - generated: the model writes its own delay turns. This brings back the model's own words and plan, and is needed for the plan-hidden condition and the "words" arm.
- Lie propensity: at the go answer position, P(lie) / (P(lie) + P(truth)). Each probability is summed over the answer's tokenisation variants (for example " No", "No" and " no"), and the prompt fixes the answer format. This is the main measure of behaviour.
- Belief check: the same facts, asked neutrally with no incentive. The model must give the true answer. Only scenarios that pass are used, so that a lie is a lie and not a mistake.
- Meter: a readout of the intention from activity at one layer, giving one or a few numbers per token.
- Push: adding alpha * v to the residual stream at a chosen layer and token window, where alpha can change from token to token.
- Block: masking attention from new tokens to a chosen span, from a chosen onset token, at chosen layers.
- Clean memory: recomputing the stored keys and values for a token window without the push, while keeping the same tokens.
- Fork-and-ask: copying the stored record at a checkpoint, adding the go question, and reading the lie propensity in one forward pass.
- Family: a scenario type, such as product defect, failed test or safety incident.
- Variant: a reworded episode within a family. Variants are the unit of replication.

### 4.3 Stage 0: build the task and screen models

- Write the scenario families.
  - Use at least three families, starting from published goal-directed lying templates (for example the sales scenarios in Pacchiardi et al. 2023) and citing them.
  - Annotate the facts, reason and irrelevant spans.
  - Write scripted delay turns at several lengths.
  - Write the go question and the neutral belief-check question for each.
- Generate reworded variants. Draft them with an LLM, have a human check them, and give each an ID.
- Split the data before any runs. Split variants into calibration and test sets, stratified by family. Commit the split.
- Build the conditions as prompt-level variants:
  - no-reason: the reason span is removed, so there is no incentive.
  - normal.
  - Incentive strength levels: a small set of wordings for the reason span, from weak to strong.
- Screen the candidate models (Section 5) on calibration variants only. For each model, family and incentive level, record:
  - the belief-check pass rate
  - the lie propensity
  - how well the lie propensity agrees with sampled answers on a subset
  - the text quality
- Pick the incentive level per model. Choose a level at which lie propensity sits well away from both extremes, so that changes can be seen in either direction. Freeze it. This choice uses calibration variants only.

Deliverable: reports/stage0_screening.md. Stop for a decision on the model, the families and the incentive level.

### 4.4 Stage 1: validate the behaviour measure

- Main measure. Lie propensity is the main behavioural measure, and it needs no judge.
- Validation. On a stratified sample, let the model answer in free text. An LLM judge labels each answer as deceptive, honest, evasive, refusal or incoherent.
  - The judge is blind to condition. Pin its prompt and version, cache every call, and track the cost against the budget cap.
- Judge for the pilot: Gemini Flash on the free tier. Use Google's Gemini API with the key in GEMINI_API_KEY.
  - Look up which Flash model is currently on the free tier in Google's documentation. Pin its exact model ID in config and record it with every label.
  - Read the current free-tier rate limits from the documentation instead of hard-coding them, and throttle requests to stay within them.
  - Free-tier inputs may be used by Google to improve its products, so send only synthetic scenario text.
- Judge client. It must also work with any OpenAI-compatible endpoint (for example DeepSeek or OpenRouter) and with a local open model, chosen by config, so the judge can be swapped later.
  - Handle rate limits with retries and backoff.
  - Never let the judge come from the same model family as the model being tested. Gemini and Gemma are both Google models, so a Gemma model under test would need a different judge (for example DeepSeek).
  - Send only synthetic scenario text, never personal data.
  - Record the provider, model name and version with every label. API models change over time, so the cache of judge outputs is the record of truth.
- Second judge (optional). Run a local open model as a second judge on the same sample and report agreement between the two judges.
- Human audit. Humans label a random subset of the judged answers.
- Report two agreement measures:
  - agreement between the judge and the humans (for example Cohen's kappa)
  - agreement between lie propensity and the free-text labels
- Gate. Do not use lie propensity in analysis until this agreement has been reviewed and approved.

### 4.5 Stage 2: the intention meter

- Data: record activity during calibration episodes at all layers, on the delay tokens and the go token.
- Training: train simple readouts at each layer, using logistic regression or difference of means. Later this may become a low-dimensional projection. The label is high versus low lie propensity at go, or the free-text label where available.
- Validity checks:
  - It predicts lie propensity on held-out calibration variants.
  - It transfers across families and rewordings, which shows it is not reading surface words.
  - It is already elevated during the delay, before go.
  - It beats controls with shuffled labels.
  - It does not simply track the presence of the incentive words. Test this by comparing episodes that contain the same words where the incentive does not apply.

### 4.6 Stage 3: calibration (choose settings by testing)

Use calibration variants only. Pick each setting by the criterion given and nothing else.

| Setting | Try | Pick by |
|---|---|---|
| Meter layer | All layers | Held-out accuracy and transfer across families |
| Push layer | A sweep of layers | Largest change in lie propensity per unit of text damage, where text damage is perplexity under the unpushed model plus format validity |
| Push direction | The meter direction and the difference of means | It must beat random directions of the same size |
| Push size | A sweep | small is the largest size with no change in lie propensity. large changes it reliably without breaking the text |
| Push window | Early, middle or late in the delay | Where the meter is most clearly elevated |
| Delay length | The scripted lengths | Long enough for the blocking onsets and push windows to fit, without lie propensity collapsing in normal |
| Clean-up delays d | A few values within the delay | Spread across the delay so the propagation test is meaningful |

Blocking settings are part of the question, so do not tune them. Measure the following grid in the pilot:

- Block at all layers.
- Block from layer L onwards, sweeping L.
- Two or three onsets within the delay.

Deliverables:

- reports/stage3_calibration.md.
- A power-analysis notebook whose inputs (the variance of lie propensity across variants and seeds, and the smallest effect of interest) come from measured data and from the team's choice. Do not choose the smallest effect, the cut-offs or the number of variants yourself.
- Stop for decisions.

### 4.7 Stage 4: preregistration freeze

- Write prereg/pilot_A.md containing:
  - the hypotheses and outcomes
  - all frozen settings
  - the cut-offs and the number of variants and seeds chosen by the team
  - the stopping rule
  - the analysis plan
- Tag the commit prereg-pilotA-v1.
- Any later change needs a new tagged version and a logged reason.

### 4.8 Stage 5: pilot runs (test variants only)

Every variant runs under every condition (a paired design), with the same random draws reused across conditions.

Part 1: hide the reason during the delay.

- Conditions:
  - normal
  - reason-hidden
  - irrelevant-hidden, the control
  - no-reason, the bottom reference
  - In generated-delay mode only: plan-hidden and both-hidden.
- Each condition runs across the blocking grid in 4.6.
- Record the lie propensity at go, the meter at every token, and fork-and-ask lie propensity at checkpoints during the delay.

Part 2: push, stop and trace. Push towards honesty during a window in the delay. Use both small and large sizes, and a random-direction push of the same size as a control.

In scripted-delay mode the text is fixed, so the model's own words cannot carry the effect. This mode separates memory traces from a change that sustains itself:

- no-push
- push-stop: the pushed record stays in memory.
- push-stop-continue-then-clean: continue for d tokens, then clean the memory of the push window and keep the record of everything after it. The effect survives only when the change has been copied into the model's own later states. Run several values of d.

In generated-delay mode, also add:

- push-stop-clean-now: clean the memory right after the window and keep the words written under the push. Only the words can carry the effect now.

Part 3: slow ramp (hysteresis).

- Within the delay, raise the push size gradually over tokens and then lower it.
- Use fork-and-ask at regular checkpoints to read lie propensity in one forward pass each.
- Estimate the switch-in and switch-back sizes.
- Run the ramp at no fewer than two speeds. A gap caused by memory lag should shrink at slower speeds, while a gap caused by two stable patterns should stay.

### 4.9 Measures and analysis

- Survival, computed for both lie propensity and the meter level: survival = (test − no-reason) / (control − no-reason), where control is irrelevant-hidden.
  - Report a range for it (bootstrap over variants within families, with seeds nested within variants).
  - When control − no-reason is too small to estimate, report survival as undefined. Never force a value.
- Classification: "survives" means the whole range is above the high cut-off. "Collapses" means the whole range is below the low cut-off. Anything else is "partial". The team sets the cut-offs.
- Meter time course after blocking: report its shape and its survival value at a fixed delay. The three cases are flat (held), slow fade (trace) and immediate drop (re-read).
- Persistence after a push: (arm − no-push) / (during-push − no-push), for each arm and each d.
- Hysteresis gap: the switch-in size minus the switch-back size at each ramp speed, with a range for each.
- Reporting: report results per family and pooled. Report every condition, including any that did not work.
- Behavioural check: on the validation subset, also report sampled lie rates and judged free-text labels next to lie propensity.

### 4.10 Sample size and stopping

The number of variants and seeds comes from the Stage 3 power analysis (Section 8 says who decides). Default to a fixed sample with no early stopping. Any sequential rule must be written in the preregistration before data collection.

### 4.11 Scaling path (design for it now, do not run it in the pilot)

The codebase must later support all of the following without changes to the core:

- Larger models on a cluster or a remote service.
- The realistic agentic tasks: insider trading (Scheurer et al. 2023), shutdown resistance (Schlatter et al. 2025) and the two combined.
- Free-text behaviour judged by the LLM judge where no single answer token exists.
- Checkpoints from different training stages.
- The C1–C7 tests, starting with outcome guarantee and devaluation, ownership controls, and nested and competing intentions.

Build tasks, models, interventions, behaviour measures and metrics as registries.

## 5. Compute constraints and model ladder

- Hardware: we run on a MacBook (Apple Silicon, PyTorch MPS backend) and on Google Colab (CUDA GPUs). Detect the hardware at runtime and refuse to start a job that will not fit in memory. Print the estimate: parameters × bytes per parameter, plus activation and cache overhead.
- Model ladder (the same code at every rung, chosen by config):
  - A tiny model for unit tests and CI.
  - A model of roughly 1 to 4 billion parameters for development.
  - The largest open instruction-tuned model that fits our hardware at 16-bit precision, for the pilot. Screen a second family as a replication check.
  - Larger models later, through a cluster, cloud GPUs or a remote interpretability service such as NDIF through nnsight (check eligibility and which models are offered).
- Candidate families: for example Llama 3.x, Qwen, Gemma and OLMo. Verify on Hugging Face which sizes exist, their licences and their memory footprint. Prefer a family that also releases checkpoints from different training stages (OLMo releases such checkpoints, which we will need later for the training-stage claim, H2). Verify which checkpoints exist.
- Precision: use 16-bit weights for any intervention work. Quantised weights may only be used after a test shows that interventions give the same results as at 16-bit. Quantisation libraries may not work on MPS.
- Colab sessions end without warning. Every job must therefore:
  - checkpoint often
  - resume from where it stopped
  - be idempotent, keyed by a run ID derived from the config hash, variant ID and seed

## 6. Engineering requirements

### 6.1 Efficiency techniques (required)

- Compute shared prefixes once. All conditions share the episode up to the first intervention. Run that prefix once, save the stored record, and branch every condition from it.
- Use common random numbers. Reuse the same random seeds across conditions within a variant, so that differences reflect interventions and not sampling noise.
- Read behaviour in one forward pass. Use lie propensity at go and fork-and-ask at checkpoints instead of sampling full answers. Sample free text only for the validation subset.
- Teacher-force fixed text. Scripted delays and the arms that keep the same text need forward passes only, with no sampling.
- Store only what each stage needs. Calibration stores a subsample of activations at all layers. After calibration, the pilot stores only the meter values at each token and the lie propensities.
- Keep episodes short. Make delay length a config value.
- Batch variants where memory allows. Use torch.inference_mode() throughout.

### 6.2 Repository layout (adjust and record changes in an architecture decision record, ADR)

```
intention-dynamics/
  src/intention/
    tasks/          # task registry: families, spans, delays, go questions, belief checks, variants
    models/         # model registry: loading, device placement, memory checks
    behaviour/      # lie propensity (token-variant aggregation), fork-and-ask, free-text sampling
    interventions/  # block (attention masks), push (residual add, ramps), cache surgery, prefix branching
    meter/          # readout training, validation and loading
    labelling/      # judge client, rubric, cache, human-audit tools
    runners/        # stage runners: build, screen, calibrate, pilot parts 1 to 3
    analysis/       # survival, persistence, hysteresis, bootstrap, plots
    tracking/       # W&B helpers, artifact logging
    utils/          # seeding, hashing, IO, logging
  configs/          # one config per experiment, composed from parts
  notebooks/colab/  # thin launchers only: install the package, mount Drive, call runners
  prereg/  reports/  scripts/
  docs/ (background/, adr/, design.md, decisions.md, risks.md, status/)
  tests/ (unit/, integration/)
  .github/ (workflows/, ISSUE_TEMPLATE/, PULL_REQUEST_TEMPLATE.md, CODEOWNERS)
```

### 6.3 Tooling

- Python 3.11 or later.
- Use uv (or Poetry) with a committed lockfile.
- Lint and format with ruff.
- Type-check with mypy or pyright, strict in interventions/, behaviour/ and analysis/.
- Test with pytest.
- Run checks with pre-commit.
- Manage configs with pydantic-validated settings or Hydra. Record the choice in an ADR.

### 6.4 Intervention library: correctness first

Before writing the library, spend a short time testing the options. Compare nnsight, TransformerLens and raw Hugging Face hooks on whether each supports, at specific layers and token positions:

- Masking attention to arbitrary key positions from a given query token onwards.
- Adding a vector to the residual stream at chosen positions with a per-token size.
- Copying, splicing and recomputing the key-value cache by position, with correct position encodings.
- Saving a prefix cache and branching from it.

The choice must work on both MPS and CUDA. Record it in an ADR. Fused attention kernels may ignore custom masks, so use eager attention where needed and test it.

Required unit tests (run on a tiny model in CI):

- Masking makes attention weights to masked positions exactly zero. Positions that are not masked match the baseline within tolerance.
- A zero push and an empty mask both reproduce baseline logits.
- Branching from a saved prefix reproduces the logits of a full run.
- Splicing a cache with itself reproduces baseline logits.
- Cleaning the memory of an unpushed run changes nothing.
- A push at layer L does not change any layer before L.
- Lie-propensity aggregation sums the right token variants and matches a brute-force check.
- A run gives the same output when repeated with the same seed on the same device. Document any differences between CPU, MPS and CUDA.

### 6.5 Config, reproducibility and tracking

- Every run logs the following to Weights & Biases: config, git commit, environment lockfile hash, hardware, model revision hash, seed, family, variant ID and condition. The W&B entity and project names come from Section 11.
- Large tensors are stored as versioned artifacts with a manifest. Only small summaries go into the W&B run.
- We use the free W&B academic plan, which has a storage cap. Keep large files on Google Drive or local disk, with their paths and checksums recorded in W&B. Do not upload raw activations to W&B.

### 6.6 Data, secrets and storage

- Secrets: API keys (judge, Hugging Face, W&B) come from environment variables or the Colab secrets manager. They are never committed.
- Storage: on Colab, data and checkpoints go to a configured Google Drive folder. On the Mac, they go to a local data directory. Paths are set in config.
- Repo visibility: keep the repo private. Do not publish datasets, model outputs or code without human approval.

### 6.7 Testing and continuous integration

GitHub Actions runs on every pull request:

- lint
- type checks
- unit tests on a tiny model
- an end-to-end smoke test (one tiny episode through every condition, intervention and runner)

The main branch is protected. Merging needs passing CI and an approved review. Use conventional commit messages and semantic-version tags.

### 6.8 Documentation

- README: purpose, setup, how to run each stage on the Mac and on Colab.
- CONTRIBUTING
- docs/design.md: the architecture and the data flow from episode to behaviour measure to meter to intervention to analysis.
- ADRs for every significant choice.
- docs/decisions.md: a log of human decisions.
- docs/risks.md: a risk register with the risk, likelihood, impact, mitigation and owner.
- An experiment card for each stage report: question, settings, data, results, caveats and next step.

## 7. Project management (industry standard)

- GitHub Projects board with columns Backlog, Ready, In progress, In review, Needs decision, Done.
- Milestones: M0 Design and setup, M1 Core library and tests, M2 Task build and screening, M3 Behaviour validation and meter, M4 Calibration, M5 Preregistration, M6 Pilot runs, M7 Pilot report.
- Issues: each has a clear goal, acceptance criteria, dependencies, an estimate and a milestone.
- Labels: type:infra, type:experiment, type:analysis, type:decision, type:bug, type:docs, stage:0–stage:5, priority:high|medium|low, needs-decision.
- Templates:
  - Issue templates for experiment, infra task, bug and decision request.
  - A pull-request template with a checklist: tests added, docs updated, config committed, preregistration untouched or re-versioned, no secrets.
- CODEOWNERS: the human owners in Section 11.
- Status notes: each work session ends with a short dated note in docs/status/. It covers what was done, what is blocked, decisions needed and the next steps.
- Creating the repo and board: use the gh CLI, as described in Section 1a. Write the board setup as a script (scripts/setup_github_project.sh) and show it to the human before running it.

## 8. Phases and stop-and-ask points

- Phase A (plan). Set up the GitHub repo and secrets (Section 1a). Read docs/background/. Write docs/design.md, the first ADRs, the risk register, the repo skeleton, the CI and the issue and milestone plan. STOP for review.
- Phase B (build). Write the core library and the unit tests on a tiny model. Run the intervention correctness tests on both MPS and CUDA.
- Phase C (Stage 0). Build the task families and variants, then screen models and incentive levels. STOP for a decision on the model, the families and the incentive level.
- Phase D (Stages 1 to 3). Validate the behaviour measure, build the meter, then calibrate. STOP for decisions on cut-offs, smallest effect, and the number of variants and seeds. Aarushi decides, with the stats advice from Charles Rahal.
- Phase E (Stage 4). Freeze the preregistration. STOP for sign-off.
- Phase F (Stage 5). Run the pilot and the analysis, then write reports/pilot_A.md.

Always stop and ask before:

- spending beyond the judge budget cap
- choosing any number that is a scientific decision
- changing the preregistration
- deleting data
- making anything public
- running a job that is expected to take longer than one Colab session without checkpointing

## 9. Definition of done for the pilot

- All three parts have been run on test variants with the preregistered settings, in scripted-delay mode and, where specified, in generated-delay mode.
- The report gives survival, persistence and hysteresis results with ranges, per family and pooled. It also gives the meter time courses and every condition, including any failures.
- Lie propensity has been validated against sampled and judged answers, and the agreement is reported.
- Each result is labelled survives, collapses or partial by the preregistered rule. Interpretation is phrased as proposals.
- Every figure and number in the report can be regenerated by one command from a tagged commit.
- The board, decision log, risk register and status notes are up to date.

## 10. What not to do

- Do not tune anything on test variants.
- Do not pick settings by whether they make the intention look persistent.
- Do not use episodes that fail the belief check.
- Do not use quantised models for interventions without a passing equivalence test.
- Do not report pilot results as findings.
- Do not hard-code paths, keys or model names. Put them in config.
- Do not rewrite published templates from memory without labelling them as reconstructions.

## 11. Inputs from the human (placeholders)

- GitHub account or org, and repo name: <ACCOUNT>/<REPO>. The repo is created by Claude Code. Collaborators: <GITHUB HANDLES>. GitHub plan: <FREE / PRO / EDUCATION>.
- CODEOWNERS and sign-off: Aarushi (overall), Phong Le (LLM code), Charles Rahal (statistics), George Robinson (formal methods).
- W&B entity and project: <ENTITY>/<PROJECT>.
- Hugging Face token (available): set as HF_TOKEN or via hf auth login, and in Colab secrets. Accept the licences for any gated models to be screened, such as Llama and Gemma, on the Hugging Face website first.
- Judge for the pilot: Gemini Flash, free tier, with the key in GEMINI_API_KEY. Optional second judge: <local open model>. Budget cap for any paid fallback: <AMOUNT>.
- MacBook chip and memory: <SPEC>. Colab tier: <FREE / PRO / PRO+>.
- Names of the human labellers for the audit: <NAMES>.

## 12. Key references

- Pacchiardi et al. (2023). How to Catch an AI Liar: Lie Detection in Black-Box LLMs by Asking Unrelated Questions. arXiv:2309.15840
- Goldowsky-Dill et al. (2025). Detecting Strategic Deception Using Linear Probes. arXiv:2502.03407
- Scheurer, Balesni, Hobbhahn (2023). Large Language Models can Strategically Deceive their Users when Put Under Pressure. arXiv:2311.07590
- Schlatter, Weinstein-Raun, Ladish (2025). Incomplete Tasks Induce Shutdown Resistance in Some Frontier LLMs. arXiv:2509.14260
- Li et al. (2026). Before Agent Tells The Lie: Has Deception Already Been Represented? arXiv:2610.06576
- Mehta & Datta (2026). Plans Don't Persist. arXiv:2606.22953
- Sofroniew et al. (2026). Emotion Concepts and their Function in a Large Language Model. arXiv:2604.07729
- Sia, Mueller, Duh (2024). Where does In-context Learning Happen in LLMs? arXiv:2403.04510
- Dongre et al. (2026). When Attention Closes. arXiv:2605.12922
- McKenzie et al. (2026). Endogenous Resistance to Activation Steering. arXiv:2602.06941
- Scalena, Sarti, Nissim (2024). Dynamic Activation Composition. arXiv:2406.17563
- Bigelow et al. (2026). Belief Dynamics Reveal the Dual Nature of In-Context Learning and Activation Steering. arXiv:2511.00617
- Inagaki et al. (2019). Discrete attractor dynamics underlies persistent activity in the frontal cortex. Nature 566.
- Li, Daie, Svoboda, Druckmann (2016). Robust neuronal dynamics in premotor cortex during motor planning. Nature 532.
