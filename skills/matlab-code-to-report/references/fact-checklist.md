# Fact checklist

The function and variable names below are examples of common patterns in one family of spectrum-study codebases; adapt the grep patterns to the code you are reading. What to extract from each category of function, with grep patterns that find it. Record each fact as: name, value or form, units, `repo/file.m:line`, and whether it is fixed or randomized.

## Contents

- [Study configuration](#study-configuration)
- [Link budget and threshold](#link-budget-and-threshold)
- [Propagation](#propagation)
- [Clutter](#clutter)
- [Transmitter: EIRP and antennas](#transmitter-eirp-and-antennas)
- [Receiver: antenna, noise, selectivity](#receiver-antenna-noise-selectivity)
- [FDR and OOBE](#fdr-and-oobe)
- [Monte Carlo](#monte-carlo)
- [Move list and turnoff](#move-list-and-turnoff)
- [Zone search](#zone-search)
- [Population impact](#population-impact)
- [Inputs and provenance](#inputs-and-provenance)
- [Reproducibility](#reproducibility)
- [Output meaning](#output-meaning)
- [Boilerplate to skip](#boilerplate-to-skip)

## Study configuration

Usually in the entry file's configuration block, before the first `save(`.

- Frequency (`FreqMHz`), bandwidths, protection criteria (`in_ratio`, `second_in_ratio`), percentiles (`mc_percentile`, `second_mc_percentile`), Monte Carlo size (`mc_size`), margins, mitigation steps, simulation radius, search resolution (`min_binaray_spacing`).
- Every `tf_*` flag and the branch it selects.
- Federal receiver rows in `cell_sim_data`: read the `cell_data_header` list to map column numbers to names, then read each `cell_compiled_data{1,N}` assignment.

```bash
grep -nE "^\s*(tf_\w+|\w+_(km|mhz|MHz|dB|db|percentile|size|margin))\s*=" ENTRY.m
grep -nE "cell_compiled_data\{1,[0-9]+\}\s*=" ENTRY.m
```

## Link budget and threshold

- The threshold equation, verbatim, and every term in it. Note whether losses (polarization, FDR) are added to the threshold or subtracted from the interference; both are valid, but the report must match the code.
- Noise form: noise temperature (`10*log10(T)`), noise figure (`-174 + NF`), or a given value. Check the constant arithmetic.
- The per-transmitter received-power equation in the Monte Carlo worker.

```bash
grep -rnE "threshold\s*=|Pr_dBm\s*=|10\*log10\(|-174|-138\.|-228\.|db2pow|pow2db" FILES
```

## Propagation

- Model and how it's selected (`string_prop_model`), the worker that calls it, and every model input: polarization (`Tpol`), dielectric constant, conductivity, climate, refractivity source, reliability array, confidence, terrain source, and antenna heights.
- What reliability represents (time variability in ITM) and how it is randomized.

```bash
grep -rnE "string_prop_model|ITMP2P|reliability|confidence|Tpol|eps|sgm|refrac|climate|tropo" FILES
```

## Clutter

- Recommendation and section (for example ITU-R P.2108 Section 3.2), which ends it applies to, which morphologies get clutter and which get 0 dB, the percentage-of-locations randomization, and the `tf_clutter` value that selects all this.
- Building loss, if any, and where it applies.

## Transmitter: EIRP and antennas

- EIRP value, units, and reference bandwidth; the EIRP distribution source file and how it is normalized and interpolated (note `'spline'` versus `'linear'`).
- Sectorization, azimuths, antenna pattern function and parameters (`hor_beamwidth`, `min_ant_loss`), downtilt, AAS data.
- Deployment source file, columns, and how morphology is assigned (for example height 20 m = urban, 25 m = suburban, 35 m = rural).

## Receiver: antenna, noise, selectivity

- Location, height, antenna pattern function (for example `itu_antenna_appendix8_annex3`, ITU-R S.465, F.1245), diameter, gain, beamwidth, azimuth range and step, elevation (for satellite earth stations, how the pointing is computed).
- Noise temperature or noise figure, IF bandwidth, polarization loss.

## FDR and OOBE

- Transmitter mask segments and conducted power; receiver selectivity points; extrapolation slopes; frequency separation; the FDR function and the recommendation it implements (ITU-R SM.337 Annex 1).

## Monte Carlo

- Which variables are randomized, the distribution of each draw (uniform 0 to 100 percent mapped through a CDF), whether draws are independent per transmitter and per iteration, and the seed scheme.
- How aggregate is formed (linear sum per iteration) and which statistic is compared with the threshold: percentile of the maximum over azimuths, or maximum of percentiles. These differ; the first is stronger.

```bash
grep -rnE "rand\(|randi\(|rng\(|RandStream|prctile|max\(.*prctile|seed" FILES
```

## Move list and turnoff

- The ordering algorithm (for example `near_opt_sort_idx_man_azi_rev*`): greedy, which metric it minimizes, how ties break, which transmitters are eligible.
- How per-point lists combine (union), the margin, and whether full turnoff is an option.

## Zone search

- Search type (binary or stepped), bounds, resolution, the pass/fail statistic, the convergence and final-distance rule, and the iteration cap.

## Population impact

- Census vintage, geography (tracts, PEAs, Urban Areas), the inside/outside rule (centroid in zone), and the files that supply it.

## Inputs and provenance

From `trace.md`'s data-files table, plus every `load_full_excel_rev1`, `readcell`, `readtable`, and `load` call:

- File name, what it supplies, where it comes from, and whether it is in a repo. A file referenced but not in any repo is an input gap.

## Reproducibility

- Cache file names and what they key on, `tf_recalculate` and `tf_recalc_*` flags, chunking, and parallel settings. Report these in the body when they affect which result the report describes; otherwise put them in the appendix.
- Seeds: how each Monte Carlo variable is seeded, and whether seeds for different variables or iterations overlap (`rng(seed+k)` alongside `rng(seed+k+1)` reuses draws across iterations).

## Output meaning

For each output the report describes, record what it represents: a linear power sum, a maximum envelope, an empirical percentile, a probability mass, a histogram density, or a time-weighted value, plus its normalization, bandwidth, and units. For example, `imtAasSectorEirpGridFromBeams.m` sums EIRP in milliwatts (line 279) but takes a maximum for the gain map (line 316).

## Boilerplate to skip

Traced but never described in the report body:

- Progress and UI: `disp_*`, `ParForWaitbar*`, `waitbar`, `server_status*`, `check_parallel_toolbox`, `start_parpool*`.
- File plumbing: `persistent_var_exist*`, `persistent_delete*`, `load_data_*`, `initialize_or_load_*`, `load_full_excel*`, `checkout_cell_status*`, `finish_cell_status*`, `check_rev_folders`, `get_rev_folder_number`, `loadWithRetry`.
- Helpers: `nearestpoint_app`, `extractNumbers*`, `findTextInCell`, `interpRows`.
- Output: `excel_print_*`, `plot_*`, `geo_plot_*`, `map_*`, `plasma`, `scrap_*` (unless the scrap step computes population impact).
