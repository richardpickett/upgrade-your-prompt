# Self-Assessment Method and Style-Robust Detector

## Scoring current practice
Most direct collection mechanism: the prompt history itself.

For each prompt + agent reply, tally every occurrence of the 23 signals (multiples allowed).  
Indirect prior-record references count.  
Turns containing none of the signals may be discarded for scoring purposes.

Evidence-gated frequency is the most definitive scoring method: a count above zero requires the supporting excerpt.

## Style-robust detector requirements
To work across prompting styles (not only one person’s):

- Labeled set must contain contrasting styles (imperative, example-driven, minimal, pure question sequences, heavy indirect reference, mixed).
- Decision rules key off the underlying move, not surface phrasing.
- Boundary examples include dissimilar styles for each ambiguous signal.
- “Uncertain” flag is mandatory when style distance makes the move unclear.
- Calibration success is measured across the style mix.

## Cycle to produce the detector
1. Assemble 10–15 mixed-style transcripts and label all signal instances.
2. Lock decision rules to the move.
3. Implement skill that emits counts + excerpts + uncertain flags.
4. Measure cross-style agreement; revise until acceptable.
5. Audit on held-out sessions from at least two styles.
6. Freeze skill + calibration note listing covered styles and residual uncertainties.
