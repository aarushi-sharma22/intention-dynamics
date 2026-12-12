# Threat audit, the instrument and the imaging

Reviewer with fresh context, 11 December 2026, documents and code only. Read: the draft protocol,
`scripts/bio/fly_hold_drive.py`, `scripts/bio/scout_mussellspires2024_step4.py`,
`scripts/bio/scout_mussellspires2024.py`, the D-374 spec, ledger rows D-356, D-368, D-374 to D-382,
`docs/bio/scouting_mussellspires2024.md`, `docs/bio/scouting_fly_central_complex.md` (S7 quotes),
both deposit READMEs, `reports/bio/hold_drive_law/phase1/fly.md`,
`reports/bio/fly_hold_drive/draft/numbers_summary.json`, and the threat table of
`prereg/bio_fly_dark_holding.md`. No script run, no data file opened, no file changed.

## Threats

I1. The EPG state is read on the population vector, not the Fourier phase. The protocol says the
compass is read by the Fourier phase at a period of 8.5 glomeruli, the authors' read made primary
by D-267. In the code, `state_of` returns `r["phase"]`, which the scout's `recording` sets by `pva`
for every genotype, and `authors_phase` is never referenced in `scripts/bio/fly_hold_drive.py`.
D-267 was made because the vector understates jump movement in some flies (fly 8's phase-to-bar
correlation 0.39 on the vector against 0.86, fly 5 84° against 107°). Wrong number: the EPG follow
share 0.49 (hold 0.52) is understated against a scout reading of about 62° of 90° on the Fourier
phase (hold about 0.31). Direction: the compass's hold share is pushed up toward the goal's, which
narrows the positive control's gap (EPG upper 0.79 against FC2 lower 0.80) and could flip it on the
rerun, a false fail. Check: an argument from the code, then rerun the EPG rows on the Fourier phase
with the amplitude, floor and readability kept as the vector's as D-267 set, and report both reads
side by side.

I2. The decay rule's denominator is the light's own bleed-through, not calcium, so "decayed" comes
too early. `excess_curve` divides each after-light frame's excess by the lit columns' excess over
the last 5 frames under the light. A two-photon stimulation of about 50 mW inside the imaging field
excites the GCaMP in the lit ROIs far harder than the imaging laser, and whether frames under the
light are full frames, interleaved lines or blanked is unknown from the documents. If the
under-light value is mostly artefact, the share falls under 0.1 while the calcium excess is still a
large fraction of its own peak. The fingerprint is in the draft numbers: the median share drops
from 0.82 to 0.20 in one 0.3 s frame, far faster than any GCaMP7f decay after 30 s of drive (the fly
prediction rehearsal measured 0.67 to 1.88 s, median 1.02 s, after a 1 s light,
`prereg/bio_fly_prediction.md`). Direction: the landing window still carries light fluorescence at
the lit columns, which the min-subtracted population vector weights toward the site: a false took
and an overstated drive share on the rerun. Checks: (a) control on read data, run `excess_curve` on
the 85 control lights (no opsin): if the same 0.82, 0.20, negative shape appears there, the "decay"
is the laser artefact and bleaching, not the indicator. (b) Fit b plus a exp(-t/tau) per light from
the second after frame onward, excluding the first, and report tau per fly. (c) Planted twin, the
failed push of D-356: bump fixed at the old goal, light excess on the lit columns decaying with tau
0.6, 1.0, 1.5 and 2.0 s on top of an under-light plateau 3 times the calcium peak, through the decay
rule and the took rule. Fail: any took landing, or a decay time earlier than the frame at which the
planted calcium excess falls to 0.1.

I3. Bleaching of the lit columns pushes the after-light phase away from the site. The median share
is negative from the third after frame on (0.06 to 0.24 below the pre-light level) and stays
negative for all 20 frames, 6 s: the lit columns sit below their pre-light level after 30 s at
about 50 mW. In `pva` each frame is less its minimum, so bleached columns become the minimum and
get weight 0, and the phase is pushed away from the site. F0 (lowest 5% of frames per ROI over the
whole recording) is also set by the post-bleach frames of lit columns, inflating their dF/F0 early
in the recording relative to late. Direction: a push that took and sits on dimmed columns reads
away from the site, a false not-took and an understated or unreadable drive share, which is the
draft's current state. Checks: control on read data, the tdTomato channel c2 (present in every
stimulation recording) in the lit columns 20 s before against 5 to 20 s after each light, by light
index 1 to 10, a monotone fall being bleaching, and the lit columns' raw c1 before each successive
light. Planted twin: a bump held at the site after the light with the lit columns' gain reduced by
0.1, 0.2 and 0.3, reporting landing_vs_site and the took share. Also the landing on the c1 over c2
ratio where c2 exists.

I4. The floor selects against a written bump. Readability is population vector amplitude at or
above the floor, and that amplitude is concentration, not brightness. A bump written by 4 to 7
contiguous columns (90° to 158° of the ring) is wider than the natural bump, so a bump that stays
at the site is less concentrated and more often under the floor, while a bump that returned to its
natural goal is concentrated and readable. The 9 readable landings of 93 are a subset chosen by a
rule that disfavours exactly the took landings, so "every one of the 9 lies at the pre-light goal"
is partly selection. Direction: false not-took, drive share unreadable or understated. Checks:
planted twin of a bump at the site with the light's width (a box over the lit columns smoothed by
one column) against the natural width, through the floor, reporting each one's readable share.
Control: amplitude of the last 5 frames under the light in control flies against pre-light, and the
natural bump's width (columns above half peak) in the unlit FC2 flies.

I5. The amplitude-in-pre-range rule on a median of 7 readable pre-light frames. The 2.5th and
97.5th percentiles of 7 values are the minimum and maximum, so the test is "inside the range of 7
draws", which a took landing with the same amplitude distribution fails about a quarter of the
time, and nearly always with 2 pre-light frames. The rule also passes a landing that mixes residual
light with a weak bump when that mixture's amplitude happens to sit inside the range. Direction:
false not-took mostly, false took at the margin. Check: planted twin of took pushes with landing
amplitude drawn from the pre-light amplitude distribution, reporting the pass rate by pre-light
frame count. Fix candidate: a per-fly amplitude range over all readable inter-light frames.

I6. The read noise R from lag-1 differences near the floor gives bands of 22° to 62°, wider than
the 45° classification distance. `read_noise` takes half the variance of lag-1 phase differences on
readable frames. That variance holds real bump motion over one frame (in unlit FC2 flies the lag-1
variance is 123 deg² against 2R of 99 from the multi-lag intercept) and the read error of frames
just above the floor, where the phase error scales inversely with amplitude, so R 128 to 998 deg²
in the stimulated flies. A band of 62° lets a landing be within band of the site and of the old
goal at once. Direction: in noisy flies took is easy (false took, overstated drive), and the took
rule and the 45° rule contradict each other. Checks: R by amplitude quartile per fly, R from the
multi-lag intercept as the scout did, took counts with the band capped at the classification
distance.

I7. The settling time and the compass displacement carry the fly's own turning. The EPG compass
integrates self-motion. In the 1.99 s of open loop the fly's turning does not move the bar but
still moves the compass, and a fly that turns in response to the jump adds a displacement of either
sign to the visual follow. The 63° plateau on the fit half may be a visual follow plus a turning
term, and the settling time is then fitted on the fit half's turning pattern, not the compass's
lag. Direction: EPG follow over or understated, so the compass hold moves either way, and the
positive control with it. Checks: control on read data, the ball's yaw turn over 0 to 2 s per jump
(the heading channel) regressed on the compass displacement per fly, and the follow share on jumps
where the fly turned under 20°. Planted twin: a compass that follows the bar at gain 1 with a 0.3 s
lag plus integration of the real turning traces at gain 1, through the settle rule and the read.

I8. The settle rule cannot see a follow still rising at 2 s, and its target sits inside the noise
for FC2. The target is 90% of the median over the last 0.4 s of the open loop, so a compass still
moving at 2 s (bump lag plus indicator lag above about 1.5 s) is called settled by construction and
its follow is understated. On FC2 every bin's median is under 8° against a band of 14°, so the
target of 6.1° is reached by jitter and the 0.8 s is arbitrary (harmless only because FC2 is flat).
The rule returns 1.6 s for a negative target and 0.4 s on the EPG random axis. Direction: compass
hold overstated when the lag is long. Checks: planted twin of a compass following 90° with
first-order time constants 0.3, 0.6, 1.0 and 1.5 s convolved with an indicator kernel of 0.3 s and
0.6 s, through the settle rule and the read, fail if the read follow is under 0.9 of the planted.
Control: the slope of the EPG median curve over the last three bins on the measure half.

I9. Two FC2 indicators with different kinetics are pooled. FC2 flies 1 to 9 carry sytGCaMP7f and
10 to 15 GCaMP7f (scouting note, section 3), with very different amounts of menotaxis (21 against
33 bouts). The presynaptic indicator's apparent decay can be slower, so its follow at 0.8 to 2.0 s
is understated differently, and its F levels and floors differ. The EPG indicator is unknown from
the documents beyond "GCaMP channel". Direction: a pooled FC2 hold share that hides an indicator
split, and no stated lag for the compass. Check: the FC2 follow and hold shares per indicator
group, and the twin in I8 at both kernels.

I10. The EPG glomerulus to wedge interleave is the scout's own mapping. `load` and the scout's
`recording` build the 16 wedges by interleaving the two halves of the bridge. Whether this matches
the authors' `get_eb_proj` (half-glomerulus offset, side order) was not checked in the documents
read, and the scout found the wedge vector a worse heading read than the Fourier phase in 6 of 9
flies, which is also what a shifted mapping produces. Moot if I1 is fixed. Check: a document check
against `epg_fc2_im.get_eb_proj` in the code record (held as text), and per recording the circular
correlation of the wedge vector with the Fourier phase.

I11. Per-column dF/F0 and the min subtraction pin a weak bump to a bright column. F0 is each ROI's
lowest 5% of frames, so a column with a low F0 (dim or edge ROI, or a bleached lit column) is
amplified in dF/F0, giving the vector a static column weighting. A frame with a weak bump is pulled
toward that column, and the floor passes pinned frames because it tests concentration. Dark holding
planted exactly this (T5 in `prereg/bio_fly_dark_holding.md`) and it failed in phase 2 at 14.6%
false hits. Direction: any pull toward a fixed column shrinks displacement for every state,
inflating both hold shares, most for the dim FC2 bump (34% of frames under the floor). Checks:
planted twin with a first-harmonic baseline of 0.3 of the peak plus one column at 0.5 through
dF/F0, the vector and the follow read, on a fully following state and a holding one, fail if the
following state reads under 0.9. Controls: a histogram of readable FC2 phases per recording (a
pile-up at one column), the follow share on raw F less a per-column median, and the tdTomato vector
where c2 exists (16 FC2 and 5 EPG unlit recordings) as the static ROI pattern.

I12. Brain motion locked to the jump. The fly turns and walks hard after a jump and during a light,
and motion and z-drift change F per column unevenly. A corrective saccade locked to the jump gives a
systematic, not random, displacement in the after window. Direction: either sign on the follow
share, EPG or FC2. Check: the tdTomato vector's "follow share" on the same measure jumps in the 21
unlit recordings that hold c2, which should be 0 with an interval covering 0, and the per-column c2
change over the jump window.

I13. The halves are confounded with the light's site, and possibly with the jump's sign. Lights
alternate from A, so the odd fit half is all site A and the even measure half all site B. The decay
time, the phase-to-bar offset and R are fitted on site A's columns and depths and applied to site
B, where the scout found a weaker push (share 0.54 against 0.78), a different landing offset (10°
against 17° the other way) and a longer settle (3.0 s against 2.1 s). The drive number is then a
site B number. Whether the jumps alternate sign is unknown from the documents, and if they do the
settling time is fitted on one sign and applied to the other. Direction: a decay time wrong for the
measured site (I2) and a one-site drive share. Check: report each half's site and sign
composition, refit the decay on site B and compare, and split by recording parity or by
alternating pairs instead of index parity.

I14. The floor in stimulated recordings is raised by the after-light frames. The floor is the 95th
percentile of the shuffled-column amplitude over all frames not under light, and a frame whose lit
columns are far brighter than the rest keeps a long vector after shuffling. The after-light frames
therefore set the floor in CsChrimson recordings and push more inter-light frames under it, part
of the 87% unreadable. Direction: fewer readable pre-light frames and landings, the drive share
unreadable. Check: recompute the floor on frames at least 10 s after each light's end and report
the readable counts and the landing count again.

I15. The first after-light frame straddles the light's end, and the frame time convention is
unknown. The frame time's convention (start, middle or end) is not stated, `stim_pos` is per
frame, and the laser's end inside a frame is not in the files. The 0.82 at the first after frame is
then not a decay reading at all, and the decay curve's origin is misplaced by up to one frame.
Direction: decay time understated. Check: the control flies' first three after-light frames per
lit column (I2a), and a document check of `read_data.py` in the code record for how frame times
and stimulation labels were assigned.

I16. The landing after decay is unreadable by frame count in this deposit, whatever the bump does.
Three frames with 2 required, in flies 87% unreadable: at an independent 13% readable rate about 5%
of lights pass, consistent with the 9 of 93. So "no push took" is not a finding about the push: 0
of 9 under a rule with a false not-took rate of a quarter or more (I5) on a subset selected against
took landings (I4). Direction: the draft's text reads an instrument limit as a biological result.
Check: state the readable count and the rule's false not-took rate from the I4 and I5 twins, and
report the landing with at least 1 readable frame in 3 and with 6 frames beside, each labelled.

I17. The 1.24 amplitude ratio has no source in the repository. The draft says the scout's
first-frame landing had amplitude 1.24 times the pre-light amplitude. The scouting note's table
gives 0.73 (0.57 to 0.99) at site A and 0.72 at B over all lights, and its text says "about three
quarters of the pre-light amplitude". If 1.24 is the readable landings' ratio, it shows those
landings are selected for amplitude (I4) and is not evidence that the frame is light. If it is an
error, the draft's seed threat 4 sentence rests on a wrong number. Check: cite the file and field,
or recompute the ratio on the 104 readable landings and on all 300 and state which is which.

I18. The random axis control cannot fail. Its amplitude is a shuffled-column amplitude and the
floor is the 95th percentile of that same distribution, so about 5% of its frames are readable and
two windows of 2 almost never (3 of 80 and 0 of 135). It tests nothing about whether the pipeline
makes a non-state look like a holder. On the drive side the heading share does not depend on the
axis at all (the offset comes from the state's phase, the heading from the bar), so the random
axis's 0.58 on classed lights is only a different subset of lights. Direction: a negative control
that passes by being blind. Check: report the random axis's readable share as a number, and add a
readable non-state control: the tdTomato vector where c2 exists, and the control flies' FC2 vector
under the light (no opsin) for the drive side.

I19. The closed-loop gain denominator is small and noisy. The gain is a lag-1 s regression of phase
change on bar change in closed loop, where the bar change is the fly's own turning, so the compass
change holds self-motion as well as the visual follow, and the indicator's lag at 1 s pushes the
gain under 1 (0.67) for a compass that follows fully. Dividing by it gives a follow of 0.72 with an
interval reaching 1.08. Direction: "follow against the gain" inflated for EPG. Check: gain at lags
0.6, 1.0 and 1.4 s, and a twin with a compass of gain 1 and lag 0.3 s reporting what gain the rule
reads.

I20. Jumps that put the bar behind the fly. After a 90° jump the bar can sit at the rear, where the
authors did not count it ("bar within 135° of the front"), and a compass with no visual input does
not follow. Direction: EPG follow understated, hold overstated. Check: the post-jump bar position
per measure jump, and the EPG follow share restricted to the bar within 135° of the front, beside
the full number.

I21. The imaging laser drives the middle columns in CsChrimson flies. The paper suspects "at even
low laser intensities we might have been optogenetically stimulating neurons" after the middle
columns "sometimes appeared to be persistently active during the inter-trial period" (S7 quotes).
That is a static pull of the between-light phase toward the middle columns in the CsChrimson flies
only, biasing the pre-light goal, the offset and the landing toward a place between the two sites.
Direction: landings read as partial shares that are neither site nor goal. Check: the histogram of
readable inter-light phases in the column frame, CsChrimson against control flies, and the
per-column mean dF/F0 between lights in both lines.

I22. The under-light fluorescence's provenance is unknown. The deposit stores c1 for every frame
under the light, and how those frames were acquired is not in the READMEs. Every quantity that
touches it (the decay denominator, the lit column set) inherits that. Check: a document check of
`fc2_stim.py` and `read_data.py` in the code record, held as text and never run, for how frames
under stimulation were acquired and whether the stimulation ROI was masked.

## The ten seed threats in this area

Seed 1 applies in part. The hold share's denominator is the fixed 90°, not noisy. The alternative
denominator, 90° times the gain, is noisy and biased low (I19). The drive share's denominator, the
site's distance from the pre-light heading in the heading frame, carries the offset's error (bands
22° to 62°) against a 45° minimum (I6), and the rescale by 1 less chance would blow up on the
random axis's chance of 0.41.

Seed 2 applies on the input side of the instrument: the jump's size as the bar moved is checked
at 60°, but the bar's visibility after the jump is not (I20), and the light's power is not in the
files.

Seed 3 applies weakly. The vector and Fourier axes are anatomical, but the floor and F0 are
computed on all frames of the recording, including the measure half's windows, and the choice
between vector and Fourier for EPG was made after the scout's figures (D-267) and the code uses the
other one (I1).

Seed 4 applies in full: I2, I3, I4, I7, I8, I9, I15, I16, I17.

Seed 5 applies as spread on the instrument side: the light covers 4 to 7 columns, 90° to 158° of
the ring, so the written state is wide (I4), and heating or scatter at 50 mW is invisible in 16 FC2
ROIs. Repair by the compass is acknowledged as the lower bound.

Seed 6 and seed 7 are not instrument threats.

Seed 8 touches the instrument through I11: a pinned, barely readable FC2 phase holds trivially.

Seed 9 applies: the laser-driven middle columns in CsChrimson flies (I21) are an artefact state
that lasts and does nothing, and the random axis that should play that role is unreadable (I18).

Seed 10 does not apply to the numbers, which are all computed. Any indicator time constant taken
from the literature for I8 or I9 would need a labelled source.

## What would have broken the law here

On this deposit the drive share is a lower bound and currently has no reading, so the law can only
break through the hold ordering: the goal's hold share interval overlapping or below the compass's.
The draft's margin is one hundredth, the EPG upper end 0.79 against the FC2 lower end 0.80, so the
instrument decides the positive control. The vector read of EPG (I1) pushes the compass's hold up
toward the goal's, as do a follow still rising at 2 s (I8), jumps with the bar behind the fly (I20),
the fly's turning in open loop (I7) and a pinned phase (I11), and any one of them could close the
gap on the rerun. A genuine break would be the FC2 phase following the jump by more than about half
its size after settling, which the paper's own quote says it can do, or a readable non-state that
holds, which the random axis as coded can never show. Nothing on the drive side can break the law
here, because the landing after decay is unreadable by frame count (I16), the took rule rejects
took pushes (I4, I5) and the decay rule reads the laser rather than the indicator (I2, I3), so the
honest template is the fail one, "not measurable in the fly by this recipe", with these threats as
the reason, and the sentence "No push took" should go.
