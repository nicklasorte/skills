# Example patterns

These are worked patterns from tracing spectrum-study code, described without repo names or commits. Recheck any pattern against the code in front of you before relying on it.

## The analysis crosses repos through saved files

- The entry file builds receiver and study settings, saves them as `.mat` files in a revision folder, then calls a wrapper in a second repo whose `load_*` helpers read them back. Function-call tracing alone misses this handoff; `trace.md` lists it under "Data handoffs through saved files".
- The interference threshold can take different forms across entries: a noise-temperature form with polarization and frequency-dependent rejection added to the threshold, or a noise-figure form. Neither is a generic default. Report the form the entry's code uses, and check the constant's arithmetic.
- A propagation model hard-coded in a wrapper makes the other model branches inactive for that configuration.
- Seeds built as `seed+k`, `seed+k+1`, and `seed+k+2` can give independent draws within an iteration while adjacent iterations share draws: iteration k's second vector equals iteration k+1's first. A report that calls the iterations independent needs a qualifier. A small correlation check settles whether draws within one iteration are independent.
- Several function names can have different code in different repos. The trace follows search order; treat that as a candidate, not proof of what ran on the analyst's machine.

## Configured settings differ from repo capability, and a cache can bypass the run

- The active configuration may name one simulation revision, a set number of Monte Carlo draws, an output frame, and which outputs to produce. Many alternatives are commented out; they are not executed cases.
- With a recalculation flag set to 0, an existing results file is loaded instead of the calculation being called. A report about a supplied result must establish which path produced it.
- A function can sum per-beam power in linear units for one output but take a per-direction maximum across beams for another. Aggregate EIRP is a power sum; the gain map is an envelope. A report must not describe both the same way.

## Synthetic gap example

Draft: "All scenarios include traffic weighting and demonstrate that federal receivers are protected." Evidence: one antenna-face run with traffic weighting off and no receiver-level results.

Response: two separate gaps. The first is a mismatch (traffic weighting is off); the second is an unsupported conclusion (no receiver results exist). Draft only the supported method sentence, for example: "The analysis characterizes the direction-dependent radiated output of the modeled base-station sector under the selected antenna and beam-steering assumptions." List the traffic-weighted run and the receiver analysis as evidence still needed. Don't import results from another repo to fill the prose.
