# Facial hair in Western European historical records

Exploratory version 0.6, 2026-11-28. This release reconstructs the published figures offline from archived source counts and pilot annotations. It is not a validated population-prevalence reconstruction. See `methods/v0.5_methodology.md` and earlier archived methods for original sources and coding decisions. `build_v6.py` is the current entry point.

## Reproduction

```bash
python -m pip install -r requirements.txt
python build_v6.py
```

The script generates PNG (350 dpi), PDF and SVG figures and derived CSVs. No remote API or new LLM call is required. Source images are linked, not redistributed. Underlying image annotations are single-pass, unblinded GPT-6.2 assessments of web-rendered images or published descriptions, with an explicit distinction between these bases of evidence. They have not been validated by a second independent coder. No image hashes or original image bytes are archived. Older provisional classifications remain explicitly marked.

## What's new in 0.6

* Main chart has three equal 700-year axes, no superimposed comparison markers, and no interpolation. It uses disjoint source intervals; the Roman comparison and modern YouGov waves have their own figures. Main chart ends with the 2022 football wave; survey detail continues to 2023. Roman coin series is split at 450 and 476 rather than continuing a pooled bin to 500. The historical title describes source records rather than claiming representative population data.
* New opportunistic European ruler pilot: 17 candidate records, 13 accepted; 4 excluded (Theodebert, Reccared and Coenwulf for insufficient clarity, Lothair I because already represented in the manuscript pilot and a suitable additional obverse was not inspected). `data/raw/european_coin_pilot_v6.csv` provides names, polity, source URLs, image links where inspected, date intervals, style, coding basis, and notes. The 13 are distinct from the existing named historical and Roman coin samples by normalized key and manual alias review. Dates refer to issue windows where available, otherwise approximate reign ranges; bin assignment uses date midpoint. These are representative *selected depictions of named rulers*, not a randomly sampled set of circulating coins or a population of men. Theodoric is represented by a medallion. Ratchis has two disjoint possible issue periods; the midpoint of their envelope is a binning convention, not a coin date. Alternate date assignment may change the result in adjacent bins. C means no distinguishable hair; not certain literal clean shaving. Images rendered at variable resolution; no claim of full-resolution reinspection.
* Three new accepted historical artworks: Met 25.120.201 (a knight of the d'Aluye family, uncertain identity, counted once); the bronze effigy of Konrad von Hochstaden, deliberately idealised and clerical; and the Valdinievole plate with bearded figure attributed to King Agilulf (Bargello 681). These appear in `data/raw/medieval_art_pilot_v6.csv`, including four rejected effigy candidates. Agilulf is classified from Vollono's scholarly description; the consulted photograph is of a copy, and no second record is counted. The effigy dates are approximate production windows, not death years where more precise evidence exists.
* Four earlier provisional portrait entries were rechecked from photos: John of England, Henry III and Edward III are confirmed as bearded; the Black Prince is now excluded from the mutually exclusive style count, because although moustache is visible, mail obscures the chin. Updates are keyed by prior ID, never appended as new people. `portrait_verifications_v6.csv` preserves the change; `portrait_included_v6.csv` is the accepted table. Of 202 historical artworks (200 - 1 + 3), 26 are image or description checked and 176 remain provisional (167 catalogue leads, 9 gallery/provisional). This is still the largest methodological weakness of the premodern reconstruction.
* New ancillary object evidence: nine Lombard seal-ring depictions described as bearded in Giulia Vollono, *Constructing Identity in Lombard Italy* (2017), pp. 180–183, figs. 4.9–4.11. Recorded separately by ring designation in `data/raw/lombard_seal_rings_v6.csv`. The ring owner's inscription need not identify the depicted person; the same king might appear repeatedly. Seven rings have broad uncertain dates; the graphic uses an approximate group envelope of 625–800 rather than treating the midpoint as an exact archaeological date. This is an illustrative scholarly group discussed in relation to gender imagery, not a probability sample. It is not pooled with named rulers or used to infer a 100% beard prevalence.
* Five readable types in Hill's *Saxon Sceattas and Their Problems* are relabelled Anglo-Saxon and continental sceatta designs. These are anonymous design types, often based on earlier iconography, and are preserved in the early-medieval supplement only, rather than pooling with distinct named sitters. The earlier broad type dates and codes are unchanged. Provenance is not asserted to be definitely English.
* Early medieval detail has a shared linear 475–1100 axis, 25–50-year bins for named ruler and artwork samples (first ruler bin starts 475 in detail, 476 in main). Sceatta and seal-ring groups have wider approximate dates. Sample sizes shown above bars. All nonempty bins shown even n=1; their widths express date intervals, not statistical precision. Empty intervals reflect lack of accepted observations, not lack of hair. Main chart uses mixed coin and non-coin named depictions in 476–899, then historical artwork pilot from 900 onwards. Main and supplementary figures repeat some observations for display only; never add their sample counts.

## Current data

| Source | Observation unit | Accepted | Use |
|---|---|---:|---|
| Roman imperial montage | Named imperial figure | 70 | Main and Roman comparison |
| RIPD | Distinct sculpture ID | 639 | Binary Roman comparison only |
| European early medieval coin/medallion pilot | Named ruler | 13 | Main and early medieval detail |
| Historical portrait and artwork pilot | Named sitter or unidentified work | 202 | Main, subset in early medieval detail |
| Sceatta designs | Distinct readable design | 5 | Early medieval detail only |
| Lombard seal rings | Distinct catalogued object | 9 | Early medieval detail only |
| Illustrated London News | Published appearances | 24,808 | Main |
| German football cards | Player-edition appearance | 200 | Main (13 waves) and detail (14 waves) |
| YouGov | Weighted survey wave | 3 | Modern detail only |

These units are incompatible with a combined individual sample size. Roman coin and sculpture samples are distinct data sources, not necessarily statistically independent: many depict the same emperor. RIPD binary categories cannot be interpreted as beard subtypes. Repeated football appearances across editions are not independent men. ILN cannot be deduplicated by person. The identity of unidentified artworks is uncertain. No new large-scale portrait corpus has been retrieved or annotated; historical retrieval limits and date uncertainty remain. Small selected samples can demonstrate the existence of a style, but do not establish relative frequency in the broader population. Cross-source differences may reflect source selection and depictions rather than changes in actual grooming.

## Key files

* `figures/facial_hair_history_v6.{png,pdf,svg}`: headline chronology
* `figures/early_medieval_detail_v6.{png,pdf,svg}`: coins, sceattas, seal rings, artworks on a shared axis
* `figures/roman_comparison_v6.{png,pdf,svg}`: binary coin and sculpture comparisons, n above bins
* `figures/modern_detail_v5.{png,pdf,svg}`: unchanged football and YouGov detail
* `data/derived/figure_bins_v6.csv`: plotted composition, counts, denominator and display boundaries, main-stack flag
* `data/derived/independent_any_hair_v6.csv`: Roman binary observations and survey comparisons; the historical filename does not imply statistical independence
* `data/derived/portrait_included_v6.csv`: accepted artworks, verification status
* `data/raw/european_coin_pilot_v6.csv`, `medieval_art_pilot_v6.csv`, `lombard_seal_rings_v6.csv`, `portrait_verifications_v6.csv`: new source-specific annotations and exclusions

Roman comparison plots preserve the original RIPD bin boundaries; widths differ from the coin bins. YouGov composition is conditional on the five classified styles as documented in v0.5; the original residual remains in raw data. See archived documentation for ILN, football, survey and RIPD provenance and rights. Code MIT-licensed. GitHub publication has not occurred because of the previously encountered repository-creation authentication problem.
