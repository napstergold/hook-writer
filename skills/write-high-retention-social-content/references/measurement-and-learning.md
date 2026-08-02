# Measurement, experimentation, and performance memory

A hook is not “good” because one upstream metric increased. Evaluate the whole value chain.

## 1. Measurement funnel

`impression → stop/select → retained consumption → response → qualified action → durable value`

Add guardrails at every stage:

- hides, negative feedback, unfollows;
- misleading-click comments;
- rejected leads;
- refunds, churn, or low activation;
- trust or policy risk.

## 2. Metric map

| Stage | Useful metrics |
|---|---|
| Packaging/attention | impressions, CTR/select rate, stayed-to-watch, early hold |
| Retention | timestamp checkpoints, quartiles, average view duration, average percentage viewed, watch time per impression |
| Satisfaction | completion, rewatches with context, saves, shares, substantive comments, survey/feedback where available |
| Response | profile visits, clicks, replies, DMs |
| Qualification | qualified actions per impression, qualified actions per click, sales-accepted leads, activation |
| Commercial | purchase, contribution margin, revenue, refunds, churn, LTV proxy |

Use the platform's current official metric definitions. Raw views may not use the same threshold across platforms or over time.

A useful cross-funnel metric:

`qualified actions per 1,000 impressions = qualified actions / impressions × 1,000`

This prevents a high-CTR hook from winning when it reduces post-click quality.

## 3. Test hierarchy

Test the largest unresolved cause first:

1. topic/value unit;
2. angle;
3. packaging and first frame;
4. disclosure architecture;
5. proof mode;
6. body progression;
7. payoff;
8. CTA/offer/message match;
9. cosmetic wording or editing.

Do not spend five variants testing punctuation when the premise is weak.

## 4. Controlled opening test

Hold stable when possible:

- body and payoff;
- audience/targeting;
- offer and landing page;
- placement and duration;
- production quality;
- posting window or paid allocation.

Change one meaningful information architecture:

- answer-first;
- evidence-first;
- contradiction-first;
- demonstration-first;
- scene/confession/problem-first.

Predeclare:

- hypothesis;
- control and variants;
- primary metric;
- business metric;
- two guardrails;
- minimum detectable effect (MDE);
- sample-size assumption;
- stopping rule;
- replication rule.

Use `scripts/calculate_ab_sample_size.py` for an approximate two-proportion planning calculation. It is not a substitute for experiment-specific statistical design.

## 5. Organic testing

Organic posts are usually not perfectly randomized. Treat comparisons as quasi-experimental unless the platform genuinely randomizes variants.

Match as closely as possible on:

- topic and value density;
- format and length;
- weekday and time block;
- audience condition;
- creator/account state;
- distribution and promotion;
- body, payoff, and CTA.

Replicate across several topics before turning a result into a general rule.

## 6. Paid testing

Use separate, equally treated cells where possible. Monitor delivery imbalance, frequency, audience overlap, auction volatility, and learning-phase effects.

Do not stop when the first variant takes an early lead. Use the predeclared stopping rule and preserve losers in the log.

## 7. YouTube packaging tests

When supported by the account, test title, thumbnail, or title–thumbnail combinations. Evaluate selection together with subsequent watch time and satisfaction; a packaging variant can win clicks and lose the promise match.

Store the exact combination. Do not attribute the result to the title alone when the thumbnail changed too.

## 8. Performance memory

For every creative, store:

### Identity

- creative ID and version;
- platform, placement, format, duration;
- date, objective, organic/paid;
- source material and topic.

### Hook design

- exact hook;
- angle;
- driver;
- disclosure mode;
- proof mode;
- visual, spoken, overlay, title, thumbnail;
- reveal–veil choice;
- SCOPE+ and gates.

### Audience and offer

- segment and awareness level;
- targeting or distribution context;
- product/offer and landing page;
- CTA and material terms.

### Outcomes

- impressions/reach/spend;
- stop/select and retention metrics;
- actions and qualified actions;
- revenue/activation/refunds/churn where available;
- guardrails.

### Experiment

- hypothesis;
- control;
- allocation;
- primary metric and MDE;
- result, uncertainty, and stopping reason;
- replication count;
- failure reason and reusable lesson.

Use `assets/content-performance-schema.csv` as a starting schema.

## 9. Learning statement

Write results in context:

> For [audience] on [platform/placement], with [objective/topic/proof/offer], [information structure] changed [qualified metric] from X to Y over [sample/time], while [guardrails] did/did not move. This is [exploratory/replicated] evidence.

Avoid:

- “questions always win”;
- “the algorithm loves negative hooks”;
- “this hook went viral, so copy it”;
- “retention proves business value.”

## 10. Monthly review

Aggregate by:

- platform and placement;
- audience/awareness;
- objective;
- angle and disclosure mode;
- proof type;
- modality pattern;
- duration;
- offer and landing page;
- qualified action and guardrails.

Promote a pattern to a working prior only after repeated, comparable evidence. Retire patterns that attract attention but degrade trust or customer quality.

## 11. Diagnostic decision tree

- **Low selection + normal post-click quality:** test packaging/first frame/angle.
- **High selection + early retention drop:** audit promise match and first proof.
- **Normal intro + mid-body drop:** add information-state changes and move proof.
- **High consumption + low qualified action:** narrow audience consequence or align offer.
- **High click + low conversion:** audit terms, landing-page match, and wrong curiosity.
- **High conversion + negative guardrails:** review pressure, qualification, and long-term value.
