# Validation and AI Use

I used Claude Code (Claude Opus 5.5) to build and test the code and draft documentation. I also used Claude chat to help explain concepts, review my drafts, and provide feedback throughout the project. I used GenAI Studio's `gemma4:26b-a4b` to identify items in Costco's 10-K excerpt that could explain the FCFF gap, with a code-based guard checking each item before use. The analysis, judgments, and committee decision are mine.

Education, not investment advice. This is an academic project using course-provided and dated public inputs. Its results are for educational purposes only and should not be relied upon for actual investment decisions.

## Cross-Component Test

My cross-component test demonstrates a failure of a shared input by checking whether the decision date, rate observation date, data vintage, and 10-year Treasury yield used by Costco and Meridian match the system's shared configuration. The check returned PASS on the final integrated inputs but returned FAIL on the original projects' inputs for five reasons: Costco read the yield directly from the U.S. Treasury without an ALFRED vintage to match, while Meridian used a different decision date, rate observation date, vintage, and Treasury yield. I inferred Meridian's original decision date of October 31, 2026, from its vintage date because the original application labels it as the decision-date vintage.

The check reports only one mismatch at a time, so I used the failure demonstration script to correct each reported mismatch in a copy of the original inputs and rerun the same check until all five reasons were identified, without running either financial model or modifying the check itself.

Demonstrating that the check can fail makes the PASS more meaningful because it shows that the system can detect actual inconsistencies between the original projects. However, the PASS only confirms that both components agree with the shared configuration and does not establish that the November 3, 2026, vintage was available on the October 16 decision date, that the inputs are financially appropriate, or that the models' results are accurate.

### Supporting Evidence

- Recorded failure demonstration: [`records/cross_component_failure_demo.md`](https://github.com/jackschlueter/fin43900-capstone/blob/main/records/cross_component_failure_demo.md)
- Failure demonstration script: [`failure_demo.py`](https://github.com/jackschlueter/fin43900-capstone/blob/main/failure_demo.py)
- Cross-component check: [`system.py`](https://github.com/jackschlueter/fin43900-capstone/blob/main/system.py), specifically `check_consistency()`
- Automated failure demonstration test: [`test_failure_demo.py`](https://github.com/jackschlueter/fin43900-capstone/blob/main/test_failure_demo.py)
- Failure demonstration commit: [`e6ce5f1`](https://github.com/jackschlueter/fin43900-capstone/commit/e6ce5f1)
- Visual results: Rate link and cross-check tab in the integrated application.

## Locked Changed-Input Record

### 1. What did I predict, and when did I commit it?

I committed my prediction on December 8, 2026, at 4:40:24 PM EST (commit 2f8c8d1), before running the experiment. I made my predictions and performed the calculations myself without AI, although I later used Claude to review my arithmetic and format the document.

The only input I changed was the Treasury rate observation date from October 16 to November 2, which lowered the 10-year yield from 5.09% to 4.91%. I predicted that Costco's WACC would decrease from 8.5101% to approximately 8.3307% and that its intrinsic value would increase to between $376 and $379, with a central estimate of $377.50.

For Meridian, I predicted that the Signal allocation would change from 0/50/0/50 to 5/40/0/55, with the 10-year Treasury allocation falling somewhere between 35% and 45%. I also expected the base portfolio to remain unchanged because it uses the fixed 4.30% training return rather than the dated Treasury yield.

### 2. What did the run produce?

I ran the experiment once and committed the results at 4:42:23 PM EST (commit 3e91a01), approximately two minutes after committing my prediction. Costco's WACC decreased to 8.3307%, matching my prediction at the reported precision, and its intrinsic value increased from $365.52 to $377.29. This was within my predicted range of $376 to $379 and only $0.21 below my central estimate.

Meridian's Signal allocation changed to 5/40/0/55, which exactly matched my predicted allocation. The 10-year Treasury weight fell from 50% to 40%, while the base portfolio remained unchanged at 0/20/25/55 with an expected return of 6.51%, as I expected.

The new Signal allocation produced an expected return of 6.539%, a liquidity reserve of 45%, and a modeled 95% loss of 8.208%. It also satisfied the long-only requirement, and the portfolio weights added up to 100%. When the results were scored mechanically against the hit/miss criteria I established before the experiment, I got eight out of eight hits.

### 3. Which hits were meaningful tests?

Although I got eight out of eight, I do not think all eight hits were equally meaningful. Predicting Costco's WACC was mostly arithmetic because I already knew the formula and could calculate how the lower Treasury yield would affect it. Getting this right showed that I understood how the model worked rather than that I predicted something particularly uncertain.

Predicting Costco's intrinsic value involved more judgment because I had to estimate how the lower WACC would affect both the terminal value and the present value of the forecast cash flows.

The prediction I was least confident in was Meridian's exact Signal allocation. Since the optimizer works in 5% increments, even a small change in the Treasury yield could cause it to select a different allocation. I understood why the allocation needed to change, but I was less certain about exactly how much it would change. Correctly predicting the 5/40/0/55 allocation was my most meaningful hit, but it was not a blind prediction because I had already seen the optimizer produce that same allocation at a nearby yield of 4.98%.

The unchanged base portfolio was also an important system check because it confirmed that the shared rate change did not unintentionally affect the base-case assumptions.

### 4. What does this experiment not prove?

Even though I got eight out of eight hits, I only ran the experiment once and changed one input. I cannot assume that the system would respond as expected to larger interest rate changes or changes in multiple inputs at the same time.

I also wrote the hit/miss criteria myself, had already reviewed the model's code, and had access to previous model outputs, including the allocation produced at the 4.98% yield. Although I committed my prediction before running the experiment, this was not a completely independent test. Some of the eight criteria were also related to each other, so I would not treat them as eight independent experiments.

Another limitation is that the November 3, 2026, data vintage postdates the original October 16 decision date. As I disclosed elsewhere in the project, I cannot fully establish that the baseline data was available at the time of the original decision.

Overall, the experiment showed me that I understood how the shared Treasury yield would affect both components and that the system behaved as expected under this specific change. It does not prove that Costco's intrinsic value is accurate, that Meridian's expected returns will be achieved, or that the system is ready for actual investment decisions.

### Supporting Evidence

- Pre-run prediction: [records/locked_changed_input_prediction.md](https://github.com/jackschlueter/fin43900-capstone/blob/main/records/locked_changed_input_prediction.md)
- Prediction commit: [2f8c8d1](https://github.com/jackschlueter/fin43900-capstone/commit/2f8c8d1)
- Experiment commit: [3e91a01](https://github.com/jackschlueter/fin43900-capstone/commit/3e91a01)
- Mechanical scoring: [records/experiment_rate_2026-11-02/score.md](https://github.com/jackschlueter/fin43900-capstone/blob/main/records/experiment_rate_2026-11-02/score.md)
- Saved experiment output: [records/experiment_rate_2026-11-02/system_output.json](https://github.com/jackschlueter/fin43900-capstone/blob/main/records/experiment_rate_2026-11-02/system_output.json)
- Input configuration: [config.json](https://github.com/jackschlueter/fin43900-capstone/blob/main/config.json) and [config.py](https://github.com/jackschlueter/fin43900-capstone/blob/main/config.py)
- Visual results: Locked Experiment tab in the integrated application.

## Challenge and Correction Case

The AI identified an $83 million tax benefit on page 28 of Costco's 10-K as a possible explanation for why FY2026 FCFF was higher than my FY2027 forecast. When I reviewed page 28 myself, I noticed that the AI only included what I interpreted as the $83 million R&D tax benefit and left out the $72 million stock compensation tax benefit, which I confirmed in Note 8 on page 58.

Instead of simply adding the two amounts together, I compared Costco's actual tax rate of 24.69% to the 25% rate used in my forecast, which suggested that other tax items partially offset the $155 million in discrete tax benefits. I replaced the AI's $83 million figure with $37.75 million by applying my forecast's 25% tax rate to FY2026 pretax income of $12,251 million and subtracting the actual tax provision of $3,025 million, because the net difference in the tax provision is more comparable to my forecast, although it does not necessarily represent an equivalent difference in cash flow.

This correction reduced the net amount of the guard-verified candidate items from $1,869 million to $1,823.75 million and increased the unexplained portion of the FCFF gap from $1,617.62 million to $1,662.87 million, meaning the adjusted analysis accounted for less of the gap. The guard passed the original response because the quote, page number, and dollar amount were supported by the filing excerpt, which showed me that the guard can check whether information is supported by the source but cannot determine whether the AI missed relevant information or interpreted it correctly from a financial perspective.

### Supporting Evidence

- Original AI response: [records/ai_runs/20261209T214254Z_attempt1_raw.txt](https://github.com/jackschlueter/fin43900-capstone/blob/main/records/ai_runs/20261209T214254Z_attempt1_raw.txt)
- Guard result: [records/ai_runs/20261209T214254Z_attempt1_guard.json](https://github.com/jackschlueter/fin43900-capstone/blob/main/records/ai_runs/20261209T214254Z_attempt1_guard.json)
- Recorded analyst correction: [records/analyst_adjustments.json](https://github.com/jackschlueter/fin43900-capstone/blob/main/records/analyst_adjustments.json)
- Guard implementation: [ai/fcff_gap.py](https://github.com/jackschlueter/fin43900-capstone/blob/main/ai/fcff_gap.py)
- Filing evidence: [project1/data/COST_2026_10-K.md](https://github.com/jackschlueter/fin43900-capstone/blob/main/project1/data/COST_2026_10-K.md)
- Before-and-after results: FCFF reconciliation tab in the integrated application.

## What AI Did Well

AI saved me a significant amount of time by helping integrate my two projects into one application, troubleshoot coding issues, and develop automated tests. It also helped me identify potential explanations for the FCFF gap in Costco's 10-K excerpt, giving me a starting point for my own financial analysis rather than having to search through the filing from scratch.

