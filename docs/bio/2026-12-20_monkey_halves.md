# Soldado-Magraner 2025: the halves, and the check of size and format

Status: written on 20 December 2026 under D-494 item 5, before the archive or any file in it was
opened. The archive was being fetched from its public record while this was written.

## The data, from its public pages

The deposit is Zenodo 10.5281/zenodo.15640851, one zip of 7,224,146,016 bytes, under CC BY-NC-SA
4.0. Its paper is Soldado-Magraner, Minai, Yu and Smith 2025, DOI 10.1523/JNEUROSCI.2197-24.2025.
Two rhesus macaques, W and S, remember one of four places and look there after a delay. On some
trials a short train of current is passed through the recording array during the delay. Monkey W has
30 experiments in 10 sessions and Monkey S one session. The record does not say what the zip holds.

## The halves

1. The unit is the trial and not the session. Monkey S has one session, so a deal by session would
   leave one half without it.
2. Within each session, each target with each stimulation condition is a cell. A cell's trials are
   shuffled with seed 20261223 and dealt in turn to the read half and the held-out half. The exact
   rule is in `prereg/monkey_soldado_halves.json`.
3. Both halves then share sessions, electrodes and patterns. The held-out half can show that a
   result holds on new trials of the same recordings. It cannot show that it holds in new sessions
   or animals.
4. The held-out half opens when Aarushi writes "score". Nothing of the read half is scored before
   the rules are ruled on.

## The check of size and format

1. It reads the archive's list of names and sizes, any README or code in it, each file's variable
   names, types and shapes, and the units and sampling of the neural arrays as stated.
2. It reads the fields of the design: session, target, stimulation condition, pulse onset and
   delay length, and counts the trials by them.
3. It reads no outcome: no saccade landing, reaction time, precision or error field, and no value in
   the neural arrays. Where such a field exists its name, type and shape are listed and its values
   are not loaded. If files keep trials apart by outcome, the counts are not reported by outcome.
4. If the halves cannot be dealt by the rule, the work stops and the reason is reported.
