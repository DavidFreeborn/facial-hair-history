# Prospective image-coding protocol (v1)

This is the standardized protocol for the next full batch. It documents intended procedures; the pilot in v0.4 used the category rules through interactive visual inspection, without an independently repeated blind run. Keep pilot and subsequent batch results separately versioned.

## Sampling and unit

Select date/region/medium strata and freeze candidate IDs, dates, image sources, eligibility metadata and selection seed before inspecting facial hair. Do not search for facial-hair keywords to form a denominator. Exclude copied, fictional, retrospective or divine depictions from a sitter-fashion sample; coin iconography must have a separate sampling frame. Assign one record per eligible artwork or card per wave, and specify whether each unique sitter receives equal weight. Retain all candidate records including failed downloads, uncertainty and exclusions.

## Fixed prompt for a multimodal model

Use the following exact prompt on a crop containing the whole visible face, with no name, date, historical period, artist, expected fashion, adjacent records or metadata supplied to the model. The metadata-based eligibility pass is separate. Do not ask the model to identify a person. Do not classify a beard on the basis of an expected historical convention.

```
Inspect the visible upper lip, chin, jawline, and cheeks in the supplied portrait.
Classify only distinguishable hair in the actual image, not what you expect a person or period to look like. Do not identify the sitter.
C: No distinct facial hair visible. Ordinary short sideburns are allowed. Use only if the relevant face regions are clearly visible.
W: Extended side-whiskers, with or without upper-lip hair, without a chin beard.
M: Distinct moustache only, no extended whiskers or chin beard.
B: Distinct chin beard, including goatee or partial beard, with or without moustache.
S: Visible diffuse short stubble, without a distinctly shaped beard.
X: Insufficient visibility; damage, shadow, grain, stylization, occlusion, ambiguous hair, or multiple indistinguishable categories.
Choose B before W, W before M when they coexist. Do not guess fine stubble from shading. If the face does not show the required details, select X.
Return only a JSON object: {"style":"C|W|M|B|S|X","reason":"brief visible evidence or uncertainty"}.
```

Use one crop per record, record the source image hash and crop coordinates/hash, the exact model identifier and immutable weight revision or digest, inference settings, prompt hash, UTC timestamp, raw response, validated parsed response, and any subsequent human adjudication. A malformed output is X until retried under a documented rule. Freeze versions and never silently replace codes.

## Validation before inference about fashions

Use stratified random held-out cases by medium, date, geography, and predicted class, including X. Two independent coders inspect the same cropped images without model output or dates. Report confusion matrices, agreement including X, class-level sensitivity and precision relative to adjudicated labels, and uncertainty. Sample size should be planned to obtain useful category-level error estimates, rather than using one overall accuracy figure. Check performance on monochrome, worn, painted, small and stylised faces separately; do not assume a model validated on modern photographs transfers to coins. Publish candidate counts, coverage, excluded proportions, style totals, sensitivity to uncertain classifications, and source-specific denominators. For a probability sample, calculate sampling uncertainty at the correct unit; for convenience samples, describe coverage and biases rather than reporting a spurious population margin of error.
