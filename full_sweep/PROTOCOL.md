# Frozen audit protocol

## 1. Scope and unit of judgment

The unit of judgment is a paper version, not a title, abstract, research program, or citation cluster. A paper must concern a trained neural system and explicitly claim at least one form of emergence that can be mapped to the five criteria below. Prompt-only or instruction-only elicitation from a fixed pretrained model is not emergence unless the study directly analyzes how training produced the relevant internal organization.

For every claimed criterion the audit records `SUPPORTED`, `NOT_SUPPORTED`, or `NOT_CLAIMED`. Only `SUPPORTED` claims count toward inclusion. Ambiguity is resolved to the lower bound.

## 2. Criterion tests

### Scaling

Required together:

1. An explicit scaling/control variable such as parameters, data, compute, architectural depth, or training time.
2. Measurements across that variable.
3. A qualitative change in internal organization, not performance improvement alone.
4. Evidence tying that organizational change to the claimed behavior.

### Compression

Required together:

1. A learned representation demonstrably simpler than the unreduced alternative.
2. Selective retention of task-relevant information.
3. Functional use of the reduced representation that improves or preserves accuracy, robustness, efficiency, memory, or another task-relevant outcome.

Sparsity, a small ablation set, a short algorithm description, or probe-decodable variables do not pass without evidence that the system uses a faithful reduced representation.

### Criticality

Required together:

1. An identified control variable.
2. A rapid transition in an internal organizational quantity.
3. Replication across seeds, environments, or appropriate controls.
4. A direct relationship between the internal transition and the behavioral transition.

A sharp metric jump without a paired organizational transition is not criticality.

### Novel basis or manifold

Required together:

1. The representational structure is learned without direct architectural or methodological prescription.
2. It is qualitatively different from the prior/default representation.
3. It is formally characterizable.
4. The model itself uses it to infer, update, or act on new data.

Analyst-defined probes, PCA/SVD axes, residual directions, or externally prescribed coordinates do not pass merely because they decode or steer behavior.

### Strict generalisation

Required together:

1. Training and evaluation task families are genuinely separated.
2. The same learned abstraction or internal mechanism is documented as being reused.
3. Shortcut, memorization, contamination, and close-analogue explanations are controlled.
4. The effect is robust across relevant tasks, environments, and seeds.

Held-out examples, new templates, nuisance variation, new items, or transfer within a predefined domain are same-family transfer, not strict generalisation.

## 3. Global causal requirement

The claimed global behavior must be produced by the identified local internal mechanism. Causal intervention is preferred. Where intervention is impossible, the audit requires a predictive effective model plus strong alternative controls; a correlational probe alone is insufficient.

## 4. Study-level flags

- `stats-missing`: missing multi-seed or sweep evidence, metric sensitivity without robustness analysis, or experiments diverging materially from the claim.
- `version-conflict`: materially conflicting preprint and published evidence; record dates and use the published version as citation anchor.
- `no-full-text`: no usable published or preprint full text after documented attempts.
- `disagreement`: the current judgment differs from a named historical prior or independent audit.
- `theoretical-synthetic-scope`: exact theory or synthetic experiments only; this does not itself imply exclusion.

## 5. Exclusion codes

- `OUT_OF_SCOPE`
- `CLAIM_THRESHOLD_NOT_MET`
- `INSUFFICIENT_EVIDENCE`
- `METHODS_OR_STATS_MISSING`
- `NO_FULL_TEXT`
- `CONFLICTING_VERSIONS`

Multiple codes may apply. `CLAIM_THRESHOLD_NOT_MET` is required for an in-scope full-text paper with fewer than two supported claims.

## 6. Screening levels

- `LEVEL_1`: explicit emergence claim plus internal-mechanism evidence; obtain and audit full text first.
- `LEVEL_2`: plausible criterion-bearing claim or close mechanistic lineage, but title/abstract evidence is incomplete; obtain full text and resolve.
- `LEVEL_3`: contextual, control, counterclaim, benchmark-only, or weakly adjacent record retained for lineage.
- `OUT_OF_SCOPE`: no relevant trained-neural-system emergence claim.

Screening level is not a verdict.

## 7. Final tiers

- `TIER_1`: included with at least three supported criteria and unusually strong causal, replicated, and claim-aligned evidence.
- `TIER_2`: included at the two-criterion threshold or included with material scope/robustness limitations.
- `TIER_3`: in-scope but excluded after full-text audit.
- No tier is forced onto out-of-scope or no-full-text records.

## 8. Version policy

Identifiers, dates, and available versions are recorded before audit. The published/accepted version is the citation anchor when it exists. A later preprint may be inspected for supplementary evidence, but material differences are flagged and cannot be silently merged into the published decision source.

## 9. Citation expansion and maximum-depth stopping rule

All named golden and exploratory seeds are depth 0 and are re-evaluated. For every `LEVEL_1` or unresolved `LEVEL_2` frontier paper, the sweep retrieves backward references and forward citations from Semantic Scholar when usable, otherwise OpenAlex, with Crossref and ordinary search used for identity/version repair.

Expansion continues without a preset depth cap until graph closure: every screen-positive frontier record has been expanded and the next frontier contains zero previously unseen `LEVEL_1` or `LEVEL_2` records. A second independent source check is then run on every included paper and every terminal frontier paper. The sweep is called saturated only if that check adds no new screen-positive record. API failures, result caps, inaccessible sources, or an unexpanded frontier prevent a saturation claim and must be reported as limitations.

Keyword discovery is run independently of the seed graph so graph isolation cannot hide candidate papers.
