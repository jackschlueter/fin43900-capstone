# Decision Memo

**To:** Investment Committee  
**From:** Jack Schlueter  
**Decision Date:** October 16, 2026  
**Memo Date:** December 9, 2026  
**Subject:** Meridian Portfolio and Integrated System Evaluation

I used Claude Code (Claude Opus 5.5) to build and test the code and draft documentation. I also used Claude chat to help explain concepts, review my drafts, and provide feedback throughout the project. I used GenAI Studio's `gemma4:26b-a4b` to identify items in Costco's 10-K excerpt that could explain the FCFF gap, with a code-based guard checking each item before use. The analysis, judgments, and committee decision are mine.

Education, not investment advice. This is an academic project using course-provided and dated public inputs. Its results are for educational purposes only and should not be relied upon for actual investment decisions.

**Portfolio action: PILOT.** I recommend moving forward with a simulated portfolio as long as it meets the 6.50% return hurdle, maintains a minimum liquidity reserve of 3%, and stays within the proposed 10% loss limit. Committee ask: I am asking the committee to approve a 90-day simulated portfolio pilot, including the proposed risk limits, monitoring requirements, and review checkpoints. This approval does not authorize the allocation of live capital or any actual trades, and the results must be brought back to the committee before full implementation is considered.

**System verdict: REVISE.** Before approving the system, I need to address the remaining FCFF gap, verify the availability of the Treasury yield on the original decision date, and validate the portfolio's expected return assumptions. Committee ask: I am asking the committee to withhold approval of the integrated system and return it to the analyst for revision. I would resubmit the system for approval once at least 90% of the FCFF gap is explained using filing evidence, a Treasury data vintage dated on or before October 16, 2026 confirms the 5.09% yield, Meridian's expected return assumptions are independently validated, and the analyst review of the AI-generated items is completed.

## 1. Action and Conditions

I recommend piloting the Meridian portfolio rather than moving directly to a full rollout. The base portfolio meets all three constraints, but its expected return is barely above the required minimum.

| Asset Class | Allocation |
|---|---:|
| Treasury bills | 0% |
| 10-year Treasuries | 20% |
| Investment-grade bonds | 25% |
| Global equity | 55% |
| **Total** | **100%** |

| Constraint | Portfolio Result | Requirement |
|---|---:|---:|
| Expected return | 6.51% | Minimum 6.50% |
| Liquidity reserve | 20% | Minimum 3% |
| Modeled 95% loss | 9.02% | Proposed maximum 10% |

My biggest concern is how little room the portfolio has before it falls below the return hurdle. Its expected return is only one basis point above the minimum. To put this into perspective, moving one percentage point from global equity to investment-grade bonds would reduce the expected return by:

0.01 × (8.00% − 5.00%) = 0.03 percentage points

This would bring the portfolio's expected return down to 6.48%, below the required 6.50%. Moving that same percentage point into either of the other two asset classes would also cause the portfolio to fail the return requirement. I calculated this manually because the optimizer works in 5% allocation increments.

I would run a 90-day simulated pilot and review the results at days 30, 60, and 90. During this period, I would track simulated portfolio performance using observed asset-class returns and update the expected return and risk assumptions when independently sourced estimates become available. At each checkpoint, I would reassess the portfolio against all three constraints and present the final results to the committee at day 90.

I chose three checkpoints because running the same model every week with unchanged assumptions would not provide much additional information. The purpose of the pilot is to see how the portfolio responds to new information before committing actual capital. No live capital should be allocated until the assumptions are validated and the committee approves a full rollout.

Costco is not part of Meridian's investment mandate, so I am not recommending that the committee invest in the company. Instead, the Costco DCF is used to demonstrate how the same economic input can affect both company valuation and portfolio allocation.

## 2. System Verdict

I recommend revising the system before approving it for investment decisions. Although both components work and the existing validation checks pass, there are three main issues that still need to be addressed.

### FCFF Reconciliation

The difference between Costco's FY2026 actual FCFF and FY2027 forecast FCFF was originally $3,486.62M. After reviewing and correcting the AI's attribution, $1,662.87M remains unexplained, which is approximately 47.69% of the original gap.

This is too large of a difference for me to ignore. I need to determine how much of the remaining gap comes from legitimate changes in the business, differences in accounting definitions, or assumptions within my forecast. I also need to make sure that each item identified by the AI actually contributes to explaining the gap, rather than simply appearing in the filing.

### Data Vintage

The baseline uses a November 3 data vintage, even though the original decision date was October 16, 2026. The October 16 Treasury yield of 5.09% is identical in both saved vintages, and the data card found no revisions.

Although this means the numerical results are unaffected by the difference between the saved vintages, I cannot prove that the system used information that was available at the time of the original decision. I would need a vintage dated on or before October 16 to resolve this issue.

### Portfolio Assumptions

The expected returns used in Meridian's portfolio are training assumptions. While they are useful for demonstrating how the optimizer works, they have not been independently validated as realistic forward-looking estimates.

Given that the portfolio only exceeds its return hurdle by one basis point, even a small change in these assumptions could change my recommendation.

I chose REVISE rather than REJECT because both components run, the existing checks pass, and the problems are documented and appear fixable. REVISE means I can work on these issues and resubmit the system. DEFER would be more appropriate if I could not obtain the external evidence necessary to resolve them.

The system is useful for analysis and sensitivity testing, but I do not believe it is ready to support live capital allocation.

## 3. What the System Can't Establish

Although the system provides useful information, there are several conclusions I cannot confidently make based on its results.

The 6.51% expected return is before costs, and the comparison against the 6.50% hurdle assumes zero costs. Since Meridian's mandate requires returns net of costs, the one-basis-point margin leaves very little room for expenses and does not establish that the portfolio meets its net return objective.


- **Costco's actual intrinsic value.** My DCF produces a value of $365.52 per share, which is approximately 37% of the October 16 market price of $989.11. The reverse DCF requires a perpetual terminal growth rate of 6.91% to justify that market price while holding the other assumptions constant. This shows a significant difference between my model's assumptions and what would be required to justify the market price. It does not prove that Costco is overvalued or that the market is wrong.

- **The accuracy of my forecast.** I cannot establish whether Costco's future FCFF, terminal growth rate, or return on new invested capital will match my assumptions.

- **The completeness of the AI's analysis.** The AI reviewed an excerpt of Costco's 10-K rather than the entire filing. I also used one model and one documented run for the FCFF review. I cannot conclude that the AI identified every relevant item or that another run would produce the same results. Passing the guard confirms certain source-related checks, but it does not establish that every item is financially relevant.

- **Future Treasury yields.** The 5.09% and 4.91% Treasury yields are observed inputs used in the system. Neither is a forecast, and the system cannot predict where interest rates will move from either level.

- **Future portfolio performance.** The 6.51% expected return is based on the model's assumptions. It does not guarantee that Meridian will achieve that return or that the assumed volatility and correlations will remain accurate.

- **Actual portfolio losses.** The modeled 95% loss of 9.02% does not guarantee that actual losses will remain below the proposed 10% limit.

- **Long-term performance based on the pilot.** A 90-day simulated pilot can provide additional information about the portfolio's behavior, but it is not long enough to establish whether the portfolio can consistently achieve its long-term return objective.

## 4. Reversal Triggers

### PILOT to Full Rollout

I would reconsider a full rollout if the following conditions were met:

- The 90-day simulated pilot is completed and the results are reviewed by the committee.
- The sleeve return assumptions are validated using dated capital market assumptions from an independent institutional source covering comparable asset classes and investment horizons.
- Expected return, volatility, and modeled loss are recalculated using independently validated inputs.
- The portfolio's expected return exceeds the 6.50% hurdle by enough to withstand the largest expected return reduction from moving one percentage point out of equity. This buffer must be calculated using whichever sleeve return assumptions survive independent validation.
- The portfolio maintains a liquidity reserve of at least 3% and stays within the proposed 10% modeled loss limit, both before and after the one-percentage-point equity stress test.

Under the current training assumptions, the largest reduction in expected return from moving one percentage point out of equity is 0.045 percentage points. This means the portfolio would need an expected return of at least 6.545%, before rounding, to withstand that reduction and still meet the 6.50% hurdle.

This additional return buffer is my own proposed requirement, not part of Meridian's original mandate. I chose it because I do not think a portfolio that fails its return requirement after such a small allocation change is ready for a full rollout.

The final buffer will depend on whichever sleeve return assumptions survive independent validation. If those assumptions differ from the current training assumptions, I will recalculate the required buffer. Any additional return would need to come from credible updated assumptions or a feasible change in the allocation, rather than increasing the expected returns simply to make the portfolio pass.

### Stop or Hold the Pilot

At each of the three pilot checkpoints, or whenever the system is rerun with updated inputs, I would hold or stop the pilot if:

- Expected return falls below 6.50%.
- The liquidity reserve falls below 3%.
- The modeled 95% loss exceeds the proposed 10% limit.
- Replacing the training assumptions with independently sourced estimates causes the portfolio to fail any of these constraints.

### REVISE to APPROVE

I would change my system verdict to APPROVE if the following issues were resolved:

- At least 90% of the original $3,486.62M FCFF gap is explained, leaving no more than $348.66M unexplained. Each explanation must be supported by filing evidence, consistent accounting definitions, and calculations that can be reproduced without double-counting or treating historical cash flow levels as changes.
- A data vintage dated on or before October 16, 2026, is obtained and confirms the 5.09% Treasury yield.
- Meridian's sleeve return assumptions are validated against independent, dated capital market assumptions.
- I complete and document a review of the financial relevance of each quantitative item identified by the AI.

The 90% reconciliation threshold is another requirement I chose myself, rather than an existing mandate requirement. I believe substantially all of the FCFF gap should be explained before approving the system, although I recognize that a small residual difference may remain.

In addition to resolving these issues, the existing validation checks must continue to pass:

- All system tests.
- The documented cold run.
- The cross-component check.
- The `config.py` guard.

These checks already pass, so they are not reasons to change my verdict today. They are conditions that must remain satisfied after I make the necessary revisions.

### REVISE to DEFER

I would change my verdict to DEFER if I could not obtain the external evidence needed to complete the revisions. Specifically:

- The unexplained FCFF gap remains above $348.66M after reviewing the available filing evidence, and further reconciliation requires information that is unavailable.
- I cannot obtain a data vintage dated on or before October 16, 2026.
- Suitable independent capital market assumptions are unavailable.

The difference between REVISE and DEFER is whether I can resolve the remaining issues myself and resubmit the system or whether I need to wait for additional external evidence before proceeding.

### REVISE to REJECT

I would reject the current system if further investigation revealed a more fundamental problem rather than something that could be fixed through targeted revisions. Examples include:

- The FCFF reconciliation reveals a fundamental error in the forecast model that invalidates the valuation and requires rebuilding the model.
- Independent validation shows that the portfolio methodology is fundamentally unsuitable for Meridian's mandate.
- A fundamental calculation or integration error invalidates the system's results and requires rebuilding the affected methodology.

## 5. What the Integration Changed

The integration showed me that the same change in interest rates can have very different effects on company valuation and portfolio allocation. When the 10-year Treasury yield decreased by 18 basis points from 5.09% to 4.91%, Costco's WACC decreased and its modeled intrinsic value increased from $365.52 to $377.29, an increase of approximately 3.22%.

However, in Meridian's Signal stress row, the original allocation of 0% Treasury bills, 50% 10-year Treasuries, 0% investment-grade bonds, and 50% global equity would have produced an expected return of 6.455% at the lower yield. This falls below the 6.50% return hurdle. The optimizer responded by finding a new feasible allocation of 5% Treasury bills, 40% 10-year Treasuries, 0% investment-grade bonds, and 55% global equity.

Meridian's base portfolio remained unchanged because it uses the 4.30% training return for 10-year Treasuries rather than the shared yield. The shared rate only enters Meridian through the Signal stress row. As a result, my PILOT recommendation did not change.

What I gained from integrating the two projects was a better understanding of how a single economic input can increase a company's modeled valuation while also forcing a portfolio to change its allocation to remain within its constraints. Had I completed the two projects separately, I would have understood each effect individually but would not have seen the relationship between them as clearly.
