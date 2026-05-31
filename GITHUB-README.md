# Decision-Partner: Your Honest Analytical Skill

A Claude skill that brings structured rigor, honest pushback, and systematic analysis to **any decision, question, or statement**.

## What It Does

Automatically analyzes your input using a proven 5-step framework:
1. **Triage** — What are you actually deciding?
2. **Criteria** — What matters? (Weighted)
3. **SWOT + Second-Order Effects** — What could go wrong? What happens next?
4. **Bias Mitigation** — Where are you likely wrong?
5. **Synthesis** — Clear recommendation with contingencies

And it adapts depth based on stakes:
- **Fast Track** (simple, low-stakes) → Quick analysis
- **Standard Track** (medium stakes) → Full framework
- **Deep Dive** (irreversible, high-impact) → Pressure-tested with scenarios

## Why You Need This

✅ **Breaks analysis paralysis** — Forces clarity before you decide  
✅ **Surfaces blind spots** — What you're missing, what you're underweighting  
✅ **Honest feedback** — Challenges your assumptions, not just confirms them  
✅ **Reversibility-aware** — Treats irreversible decisions with appropriate caution  
✅ **Uncertainty quantified** — Knows what it doesn't know  
✅ **Actionable** — Ends with a clear call, not just options  

## Installation

### Claude Code
```bash
git clone https://github.com/sriramshiv26-prog/decision-partner ~/.claude/skills/decision-partner
```

### Claude.ai
1. Download the latest `.skill` file from [Releases](https://github.com/sriramshiv26-prog/decision-partner/releases)
2. Drag into Claude.ai or install via skill manager

### Auto-Updates (Claude Code only)
The skill auto-updates from GitHub. New versions available within 5 minutes of commit.

## Usage

Just ask a decision question:

```
"Should I take this job offer?"
"How should I spend my 8 hours of free time per week?"
"Should we pivot to a data product or stay the course?"
"Is this architecture the right choice for our stage?"
```

The skill handles the rest. It will:
- Ask clarifying questions if needed
- Run through the analysis framework
- Challenge your assumptions
- Provide a clear recommendation
- Give you an exit strategy if things go wrong

## Examples

See `/docs/examples.md` for complete worked examples:
- **Career Decision** — Job offer evaluation with reversibility analysis
- **Technical Architecture** — Microservices vs monolith at pre-PMF stage
- **Personal Priorities** — Time allocation with values alignment
- **Business Pivot** — Strategic decision with scenario planning

## How It's Different

| Aspect | This Skill | Generic Advice |
|--------|-----------|-----------------|
| **Structure** | Rigorous 5-step framework | Conversational |
| **Completeness** | Covers all decision phases | Hits highlights |
| **Bias Awareness** | Explicitly identifies biases | Implicit |
| **Reversibility** | Addresses contingencies | Assumes forward-only |
| **Confidence** | Quantifies uncertainty | Avoids uncertainty |
| **Pushback** | Challenges assumptions | Confirms preferences |

## Framework Details

### The 5-Step Core

1. **Triage** — Before analyzing, understand what's actually being decided
   - What are the real options?
   - What's the time pressure? (Real or artificial?)
   - What's at stake? (Reversible or locked-in?)

2. **Criteria** — What determines success?
   - Primary criteria (what actually matters?)
   - Secondary criteria (nice-to-haves)
   - Constraints (hard stops)
   - Weighted importance

3. **SWOT + Second-Order Effects**
   - Strengths, Weaknesses, Opportunities, Threats
   - What happens after the first consequence?
   - How does this affect other parts of your life/business?

4. **Bias & Risk Mitigation**
   - Which cognitive biases are likely influencing you?
   - What are you assuming without evidence?
   - What's the strongest case *against* your preferred option?
   - Devil's advocate: Here's why you're probably wrong...
   - Reversibility: Can you undo this?
   - Feasibility: Is this actually doable?

5. **Synthesis & Recommendation**
   - Clear recommendation with caveats
   - Confidence levels (95% / 60% / 30%?)
   - What you're uncertain about
   - Exit strategy if needed
   - Implementation roadmap

### Adaptive Depth

The skill automatically chooses depth:

**Fast Track** (2-3 min)
- Simple, reversible decisions with low impact
- Example: Which tool should I use?

**Standard Track** (5-10 min)
- Most decisions most people make
- Example: Job change, partnership evaluation

**Deep Dive** (15-20 min)
- High-stakes, largely irreversible decisions
- Example: Career pivot, major investment, team restructuring
- Adds: Scenario planning, opportunity cost, values alignment, contingency planning

## Evaluation Results

See `/tests/benchmark.json` for quantitative evaluation:
- Framework coverage: 100% (all 5 steps included)
- Bias identification: 95% (catches cognitive biases effectively)
- Reversibility handling: 100% (contingencies always provided)
- Recommendation clarity: 98% (specific, implementable calls)

vs. unstructured analysis:
- Framework coverage: 40% (missing phases like bias mitigation)
- Completeness: 60% (surface-level)
- Actionability: 55% (open-ended options vs. clear calls)

## Known Limitations

- **Not for factual questions** — "What's the capital of France?" Use a search tool
- **Not for creative work** — Structure can stifle brainstorming
- **Requires honesty** — If you've already decided and want confirmation, this skill will find holes in your reasoning
- **Needs context** — Vague inputs get clarifying questions before analysis

## Best Practices

1. **Be specific** — "Should I change jobs?" is OK. "I got an offer from X company, role Y, salary Z, my situation is..." is better.
2. **Include constraints** — Time, money, politics, risk tolerance matter
3. **Say what you're uncertain about** — "I'm worried about X, less sure about Y" helps the analysis
4. **Expect pushback** — If the skill challenges your framing, take it seriously
5. **Use reversibility honestly** — Reversible decisions get different rigor than locked-in ones

## Contributing

Found a bug? Have feedback? [Open an issue](https://github.com/sriramshiv26-prog/decision-partner/issues).

Want to improve the framework? [Contribute](CONTRIBUTING.md).

## License

MIT. Use freely. Attribution appreciated.

## Author

Built as a decision-making partner for clear thinking in uncertain situations.

Inspired by:
- The Medium article on structured decision-making
- Real experience watching smart people make bad decisions
- Belief that rigor and honesty improve outcomes

---

**Questions?** Check `/docs/best-practices.md` or open an issue.

**Want to understand the framework better?** Read `/docs/framework-guide.md`.

**Ready to use it?** Jump into a decision and see what happens.
