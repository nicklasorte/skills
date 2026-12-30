# Configuration and evidence

Read this before writing any sentence that describes what the analysis does or found.

## Five questions, answered separately

1. What does the repository implement?
2. What does the entry file configure for a fresh calculation?
3. What functions and data would that calculation require?
4. Which branch or cached path would the available runtime state select?
5. Which execution produced the results being reported?

Answer each only as far as the evidence supports. If the user wants a general methodology rather than one run, say that scope; don't merge several configurations into one fictional analysis. Commented-out alternatives in an entry file are not executed cases.

## Parameter provenance

Record where each value comes from: hardcoded in the entry, a function default, an override, a file input, a derived quantity, or runtime state. Follow reassignment and default-merge rules into the function that does the calculation. A header comment or example value is not the effective value.

Watch for values set twice. For example, an entry may set a percentile in its configuration block and again in a receiver parameter row. Report the value the calculation reads, and check that the two agree.

## Caches and results

`trace.md` lists every cache check. For each one that guards a calculation the report describes:

- Name the flag that forces recalculation (for example `tf_recalc_eirp`, `tf_recalculate`, `tf_repull_*`) and its configured value.
- Say what the cache key encodes. Many cache names key on a revision number or `sim_number` only, not on the settings, so a file match doesn't show the settings matched.
- Distinguish the configured fresh-run method from a saved result the entry may load instead.

Label a result whose producing run you can't identify as provenance-unverified. Don't call it stale or invalid, and don't regenerate or delete it.

Check what each output represents before describing it: a maximum envelope, a linear power sum, an empirical percentile, a probability mass, a histogram density, or a time-weighted value need different sentences. Plot interpolation and color scaling are not part of the engineering calculation.

## Method versus results

"The model calculates..." describes an implemented operation, and code inspection supports it. "The analysis found..." describes a result, and needs a result artifact from an identified run. Code alone never supports a finding about interference levels, zone sizes, population counts, or protection.

## Evidence levels

| Evidence | Establishes | Doesn't establish by itself |
| --- | --- | --- |
| Static inspection | Implemented operations, configured settings, reachable branches | That it ran, any numeric finding, physical validity |
| A code comment, tagged or not | A lead to confirm, or what the author intended | What the code does, any number, any source |
| Successful execution | That a stated run completed with identified inputs | Scientific validity beyond that run |
| Software tests | The behaviors those tests check | Validation of other scenarios |
| Hand calculations, limiting cases | The specific check performed | Whole-model correctness |
| Reference or measurement comparison | Agreement under the documented conditions | Compatibility, regulatory acceptance, field performance |
| Prior reports, historical PASS labels | A dated account and leads to verify | Current test success, provenance of another result |

Say which level backs each claim. Code that implements a recommendation is not evidence of conformance with it.

## Execution

Inspect by default. Run code only when the user asks or a small check settles a specific question, as with the seed-overlap test in the example cases. Never run a full simulation, overwrite a cache, or change code to explain a method.
