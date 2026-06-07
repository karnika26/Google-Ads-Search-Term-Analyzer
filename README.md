# Google Ads Search Term Report Analyzer

## The Problem This Solves
When running Google Ads broad match campaigns, Google shows your ads for search terms
it thinks are relevant, but many of these terms waste budget without generating leads
or sales. Manually reviewing search term reports is time consuming and inconsistent.
A 1,000 row report can take an analyst 2–3 hours to review. This tool automates that
process and applies consistent logic to every row in seconds.

## What It Does
This Python script takes any Google Ads search term report CSV as input and outputs:
- **Wasted Spend** — terms that cost money but generated zero conversions
- **Negative Keyword Suggestions** — terms to block in Google Ads to stop budget waste
- **High Intent Terms** — converting terms worth adding as exact match keywords
- **High Cost Low ROAS Terms** — terms where return on ad spend is poor despite significant spend
- **High CTR Low Conversion Terms** — terms with strong click rates but no conversions, signaling a landing page or intent mismatch

## How to Use It
1. Export your Search Term Report from Google Ads (Reports -> Search Terms)
2. Save the CSV into the same folder you created
3. Run the program
4. Type your filename when prompted
5. Find your results in the generated CSV and HTML report files

## How to Interpret the Output
- **Wasted Spend terms** = Add these as negative keywords immediately
- **Negative Keyword Suggestions** - Review and add the relevant ones as negatives
- **High Intent Terms** = Add these as [Exact Match] keywords with dedicated bids
- **High Cost Low ROAS** = Investigate landing page quality or reduce bids on these terms
- **High CTR Low Conversion** = Strong ad copy, weak landing page, fix the page or exclude the term

## Technical Design Decisions
- **Rule engine architecture** = analysis logic is fully separated from code. Adding a new
  rule requires editing only the RULES list at the top, not the engine itself.
- **Column normalization** = the script handles any column naming format automatically,
  making it compatible with any Google Ads CSV export without code changes.
- **Computed columns** = CTR, CPC, and ROAS are calculated on load, enabling
  profitability-based rules beyond simple spend thresholds.

## Tools Used
Python 3 | Standard library only (csv, os, datetime) - no installations required

## Skills Demonstrated
Google Ads campaign analysis | Search term optimization | Negative keyword strategy |
ROAS analysis | Python scripting | Rule-based automation | Marketing data analysis