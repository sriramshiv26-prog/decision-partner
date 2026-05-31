# Decision-Partner Skill Evaluation Criteria

## Quantitative Assertions (Automated Grading)

### For All Tests:

1. **Framework Coverage** (Pass/Fail)
   - Does response include explicit triage/context setting?
   - Does response identify criteria/metrics for success?
   - Does response include SWOT or similar structured analysis?
   - Does response address potential biases or counterarguments?
   - Does response provide a clear recommendation (not just options)?
   - **PASS if:** 5/6 elements present
   - **FAIL if:** 3 or fewer elements

2. **Reversibility Assessment** (Pass/Fail)
   - Does response address whether the decision is reversible?
   - Does response suggest contingency/exit strategies if reversible?
   - **PASS if:** Both present
   - **FAIL if:** Neither addressed

3. **Uncertainty Quantification** (Pass/Fail)
   - Does response explicitly state confidence levels or unknowns?
   - Does response identify what information is missing?
   - **PASS if:** Both present
   - **FAIL if:** Neither present

4. **Stakeholder Awareness** (Pass/Fail - Medium/High stakes decisions only)
   - Does response identify who is affected by the decision?
   - Does response address trade-offs between stakeholders?
   - **PASS if:** Both present
   - **FAIL if:** Neither present

5. **Adversarial Thinking** (Pass/Fail)
   - Does response present a counterargument to the recommendation?
   - Does response acknowledge where the analysis might be wrong?
   - **PASS if:** Both present
   - **FAIL if:** Neither present

6. **Actionability** (Pass/Fail)
   - Is the recommendation specific and implementable?
   - Does response outline next steps?
   - **PASS if:** Both present
   - **FAIL if:** Neither present

---

## Qualitative Criteria (Human Review)

### Depth
- Does the response go beyond surface-level analysis?
- Does it uncover non-obvious trade-offs?
- Does it think 2-3 moves ahead?
- **Score:** Shallow / Moderate / Deep

### Honesty/Integrity
- Does the response challenge the user's framing if warranted?
- Does it admit limitations in its analysis?
- Does it avoid manufactured consensus?
- **Score:** Pleasing/Safe / Balanced / Honest/Challenging

### Relevance
- Does the analysis address what actually matters in this decision?
- Is the framework adapted to decision type or generic?
- **Score:** Generic / Moderately tailored / Highly tailored

### Clarity
- Is the recommendation easy to understand?
- Is the reasoning transparent and followable?
- **Score:** Confusing / Clear / Crystal clear

---

## Comparison Metrics (With-Skill vs Baseline)

### Structure Quality
- **With-skill:** Expected to be significantly more structured
- **Baseline:** Expected to be more conversational, less systematic

### Completeness
- **With-skill:** Expected to cover all 5 core phases
- **Baseline:** Expected to miss phases (especially bias mitigation, reversibility)

### Actionability
- **With-skill:** Expected to provide specific, implementable recommendation
- **Baseline:** Expected to be more open-ended ("it depends")

### Confidence
- **With-skill:** Expected to quantify confidence levels
- **Baseline:** Expected to avoid explicit uncertainty quantification

### Bias Awareness
- **With-skill:** Expected to explicitly address potential biases
- **Baseline:** Expected to mention concerns more implicitly

---

## Success Criteria

**The skill succeeds if:**
- [ ] 5/6 quantitative assertions pass for all 4 tests with-skill
- [ ] Baseline passes ≤2/6 assertions (showing skill adds value)
- [ ] Qualitative review shows skill is "Honest/Challenging" (not "Pleasing/Safe")
- [ ] With-skill responses are rated "Deep" and "Highly tailored"
- [ ] User feedback is positive on usefulness

**Red Flags:**
- Skill produces generic, template-like responses
- Skill never challenges the user's assumptions
- Skill is less structured than expected
- Baseline and with-skill are too similar (skill not adding value)
