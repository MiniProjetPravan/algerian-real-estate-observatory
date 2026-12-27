# Dashboard polish — recorded AI prompt

LLM: GPT-6 (Codex).

# Final Dashboard UI Refinements

Implement the following changes directly in the existing application. Do not just acknowledge the instructions or provide a plan.

## 1. Simplify navigation

Remove the following tabs from the dashboard:

- Explorateur des données.
- Sources et méthodologie.

Remove their associated navigation elements and visible sections. Preserve the underlying data, backend functionality and mandatory documentation.

## 2. Adjust the three hypotheses

Currently, all three displayed hypotheses have been rejected.

- Retain two of the current hypotheses.
- Replace the third with a relevant hypothesis from the eight previously tested hypotheses that is supported by the actual statistical results.
- Keep exactly three hypotheses.
- Select the replacement based on its relevance to the problématique, not solely its statistical outcome.
- Clearly distinguish between rejecting H0 and rejecting the research hypothesis.
- Do not manipulate statistical tests, thresholds or results to obtain a desired conclusion.

Update the dashboard, API and affected documentation accordingly.

## 3. Remove unnecessary text

The interface still contains too much small explanatory text.

- Remove redundant descriptions, subtitles, annotations and technical explanations.
- Keep only essential information.
- Use short, clear French sentences.
- Retain important statistical interpretations and necessary limitations.
- Improve readability and visual hierarchy.
- Avoid excessively small fonts.

## 4. Remove sample size annotations

Remove visible `n = ...` annotations from charts, cards, hypothesis results and other dashboard sections.

Preserve sample sizes internally and in the technical documentation for statistical transparency.

## 5. Improve visual design

Refine the existing interface without completely redesigning it.

- Use a modern, consistent and professional colour palette.
- Improve chart colours and contrast.
- Ensure consistent spacing, borders and typography.
- Make cards, buttons and filters visually coherent.
- Avoid excessive colours, gradients and decorative elements.
- Add lightweight CSS animations for navigation transitions, card appearances and hover effects.
- Respect reduced-motion preferences.
- Do not install additional animation libraries.

The interface should feel modern, clean, intuitive and informative rather than like a technical research report.

## 6. Execution constraints

- Preserve existing functionality and data integrity.
- Preserve Algerian price formatting.
- Preserve Terrain integration.
- Reuse existing components and styles.
- Do not modify unrelated files.
- Avoid unnecessary token consumption.
- Test only affected functionality and check for browser console errors.
- Save this prompt in the prompts directory with the actual LLM name and version.
- Keep Phase 8 paused.

Commit and push using:

git commit -m "dashboard polish"

Start implementing immediately. Do not stop after acknowledging or planning the changes.
