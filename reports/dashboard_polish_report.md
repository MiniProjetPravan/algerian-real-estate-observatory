# Dashboard polish

## Interface changes

Four primary sections remain: Vue d’ensemble, Analyse du marché, Hypothèses, Estimation du prix. The property explorer, source/methodology section and their navigation routes were removed from the rendered SPA; old hashes redirect to the overview. Property list, detail, export, source and context REST endpoints remain available, along with original data and mandatory source documentation. Existing filters, charts, centime formatting, Terrain integration and residential estimation are preserved.

The visual polish uses shared colours, larger text, consistent controls and short French labels. Charts and hypothesis cards omit visible sample-size annotations while retaining internal counts, dataset totals and frequency charts. CSS transitions and card entrance animations respect reduced-motion preferences. Technical limitations and model performance remain accessible.

## Hypothesis selection and statistical results

Retained H1 and H3 because they directly assess geographic and property-type differences in total asking sale prices. Replaced the general surface/total-price test by historical H1-alt, now H2, because it addresses the surface component specifically for land, a distinct property type whose advertised rate per square metre may vary with plot size. Unlike the two rental alternatives, the test remains within the confirmed sale market.

The source population and two-sided Spearman method of historical H1-alt were reused, including its original complete-case rule. The raw historical p-value and rho reproduce exactly from MySQL. Holm correction remains at 5% across the three active tests; its adjusted values change only because the active family changed. The original four-test-family adjusted p-value for H1-alt (0.3047619048) is also retained in the JSON and technical record.

| Active hypothesis | Population | n | Effect | Raw p | Active Holm p | Statistical decision |
|---|---|---:|---:|---:|---:|---|
| H1 Wilaya | Confirmed total sale prices | 6997 | ε² 0.019328 | 4.302827e-29 | 8.605654e-29 | Reject H0 |
| H2 Land surface / advertised rate | Confirmed land sales with advertised DZD/m² | 37 | ρ −0.273375 | 0.101598 | 0.101598 | Do not reject H0 |
| H3 Property type | Confirmed total sale prices | 7067 | ε² 0.422486 | <0.0001 | <0.0001 | Reject H0 |

H3's asymptotic p underflows floating point. H1 and H3 provide evidence for the respective research hypotheses; these are associations, not causal effects. H2 has an observed negative correlation but insufficient evidence to confirm the research hypothesis. Failure to reject H0 does not demonstrate absence of a relationship. Of 45 advertised land-rate sales, 37 have both variables available; the limited sample and undocumented sampling prevent generalization. The previous general surface test remains archived, not displayed. All 20,393 cleaned properties and 2,105 Terrain entries remain preserved.

Reproduce the current active artifact and figures using python -m analysis.active_hypotheses. Historical tests are reproducible through the existing analysis pipeline.

## Verification

Affected Chrome and MySQL API tests: 15 passed, 40 deselected (67.02 seconds). Browser checks covered retained navigation and legacy hashes, sample-size annotation removal, all three statistical decisions, charts, maps, price conversion, Terrain filtering, mobile, reduced motion, estimation and console errors. REST list/search/CSV export, sources and context were verified independently. Desktop screenshots were inspected. No data or trained models were modified. Phase 8 remains paused.
