# Data Science Technical Review Checklist

This reviews an **analysis's scientific validity** — whether its conclusions are actually supported by its evidence. It is not a code review (`/review`) or an ML code review (`/ml-review`); an analysis can pass both of those and still reach an unsupported conclusion.

### Is the question well-posed?
- [ ] The analytical question maps to an actual decision someone will make — not just "interesting to know"
- [ ] The population/scope is defined (which users, which time range, which segment) and matches what the conclusion claims
- [ ] Success criteria were defined before looking at results, not fit to whatever the data showed (avoid post-hoc rationalization)

### Is the metric the right proxy?
- [ ] The chosen metric actually reflects the business/scientific question, not just what was easiest to compute
- [ ] If the metric is a proxy for a longer-term outcome (e.g. "clicks" for "revenue"), the proxy relationship is stated and justified, not assumed
- [ ] Aggregation level matches the decision level (e.g. per-user vs. per-session vs. per-event — averaging across the wrong unit can reverse a conclusion, à la Simpson's paradox)

### Statistical validity
- [ ] Sample size is adequate for the claimed effect size (a power calculation, or at minimum a sanity check on N vs. the effect being claimed)
- [ ] Confidence intervals or p-values reported alongside point estimates, not point estimates alone (run `/stat-test` to produce them with effect sizes)
- [ ] Test assumptions checked (normality, equal variance, independence); nonparametric used where they fail or weren't checked
- [ ] Multiple comparisons accounted for if many metrics/segments were tested (otherwise "significant" findings are likely noise)
- [ ] For A/B tests: randomization unit matches the analysis unit (no per-user test analyzed per-session)

### Confounds
- [ ] Alternative explanations for the observed effect are considered and ruled out, not just the preferred hypothesis
- [ ] Correlation is not presented as causation without a causal design (randomized experiment, instrumental variable, regression discontinuity, etc.) to support it
- [ ] Selection bias checked: did the population that ended up in the analysis differ systematically from the population the conclusion is about?
- [ ] Time-based confounds checked: did anything else change at the same time as the effect being attributed?

### Claim-vs-evidence
- [ ] The stated conclusion's strength matches the evidence's strength — "X causes Y" vs. "X is associated with Y" vs. "X and Y moved together in this one sample" are different claims
- [ ] Uncertainty is communicated, not hidden — a wide confidence interval should change how confidently the conclusion is stated
- [ ] Caveats and limitations are stated in the writeup itself, not left for someone else to discover
