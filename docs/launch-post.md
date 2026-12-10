I used Claude Code (Claude Opus 5.5) to build and test the code and draft documentation. I also used Claude chat to help explain concepts, review my drafts, and provide feedback throughout the project. I used GenAI Studio's `gemma4:26b-a4b` to identify items in Costco's 10-K excerpt that could explain the FCFF gap, with a code-based guard checking each item before use. The analysis, judgments, and committee decision are mine.

Education, not investment advice. This is an academic project using course-provided and dated public inputs. Its results are for educational purposes only and should not be relied upon for actual investment decisions.

# Building an Investment Decision System with AI

This semester at Purdue, I built a discounted cash flow model to value Costco and a portfolio management application for the Meridian Foundation, a hypothetical foundation with a $100 million reserve. For my final project, I combined them into one system through a shared financial input: the 10-year Treasury yield. The purpose was not to include Costco in Meridian's portfolio, but to demonstrate how a change in one economic variable can affect two different financial decisions while exploring how AI can support financial analysis.

## What the System Told the Committee

My final decisions were Portfolio action: PILOT and System verdict: REVISE. A system can be useful enough to continue testing without being ready for full implementation.

Meridian's base portfolio consists of 20% 10-year Treasuries, 25% investment-grade bonds, and 55% global equities. Under the course-provided assumptions, this allocation produces an expected return of 6.51%, just above the required 6.50%. It also satisfies the minimum reserve requirement and falls within my proposed downside risk limit.

What concerned me was how little room there was for error. A relatively small change in expected returns could make the portfolio fail its requirements. Because of this, I proposed a 90-day simulated pilot rather than authorizing the use of actual capital.

## One Input, Two Different Outcomes

I wanted to see whether I could predict how a change in interest rates would affect both models before running the system.

I wrote down my predictions for what would happen if the 10-year Treasury yield decreased from 5.09% to 4.91% and committed them to GitHub before running the experiment. This created a record of my expectations that I could compare against the actual results.

Costco's estimated value increased from $365.52 to $377.29 per share because the lower interest rate reduced its weighted average cost of capital, which is the rate used to discount future cash flows. The market price recorded in my system was $989.11 per share at the close on October 16, 2026. My valuations are model outputs based on stated assumptions, not price targets or conclusions that Costco is overvalued.

Meanwhile, Meridian's interest-rate stress scenario, which uses a separate allocation from the base portfolio, reduced its allocation to 10-year Treasuries from 50% to 40%, increased its equity exposure from 50% to 55%, and increased its Treasury bill allocation from 0% to 5%. The base portfolio remained unchanged.

All eight of my prediction criteria were met. However, this was only one experiment, and my Meridian prediction was not blind because I had already seen the optimizer produce the same allocation at a Treasury yield of 4.98%.

## Where AI Helped and Where I Had to Step In

Beyond building and testing the application, I used AI to examine an excerpt from Costco's annual report and identify potential explanations for the difference between its FY2026 actual free cash flow to the firm (FCFF) and my FY2027 forecast. FCFF represents the cash available to a company's debt and equity investors after accounting for operating expenses, taxes, and reinvestment.

One item the AI identified was what I interpreted as an $83 million R&D tax benefit. Although the response passed my automated verification checks, I noticed that it left out a separate $72 million stock compensation tax benefit.

After reviewing the filing and comparing Costco's actual tax provision with the tax rate used in my forecast, I replaced the $83 million figure with $37.75 million. I determined that the net tax provision difference was more comparable to my forecast, although it did not necessarily represent an equivalent cash flow difference.

My correction increased the unexplained portion of the FCFF gap to $1,662.87 million. Improving the analysis did not make the results look better, but it made them more defensible.

## What the System Cannot Establish

There are three main reasons I gave the system a REVISE verdict. Approximately 47.7% of the FCFF gap remains unexplained, Meridian's expected return assumptions have not been independently validated, and the Treasury data vintage used in the system is dated after the original decision date.

Passing automated tests does not eliminate these limitations. The tests demonstrate that the system behaves as specified, but they cannot establish that the underlying financial assumptions are correct or that the portfolio will achieve its long-term objectives.

## My Biggest Takeaway

The moment that stood out to me was when the AI's response passed the guard, but I still found something it had missed. Before this project, I might have been more comfortable accepting an AI-generated result if it passed an automated verification check. Now I understand the difference between verifying that a number appears in a financial statement and determining whether it is the right number to use in an analysis. That second responsibility still belongs to me as the analyst.
