# Threadline: connected risk intelligence

**[Open the live prototype](https://shrikanth-nagarajan.github.io/threadline/)**

Threadline is a product concept I built in my own time to work through one question: how does a cross-border money app catch criminal networks earlier, without making life harder for good customers?

Most fraud and AML controls still look at one payment or one account at a time. Criminals don't work that way. A mule account or a layering loop often looks normal on its own and only stands out once you see who it's connected to. Threadline turns those connections into signals that fraud, AML, onboarding and credit teams can all use.

The repo has two parts:

- **A clickable prototype** (`index.html`): an investigator console, the measured results, a "which method should we ship" lab and a platform view.
- **A measured test** on IBM's public synthetic anti-money-laundering dataset, comparing four methods at the same alert volume.

## Headline result

At a 1% review rate, network signals caught **34% of laundering accounts**. Standard rules caught **3.5%**.

| Method | What it adds | Caught at 1% review | Alerts per true case |
| --- | --- | --- | --- |
| Four standard rules | Thresholds on payers, payees, large payments, pass-through | 3.5% | 294 |
| Behaviour model | Each account's own payments: amounts, formats, currencies, counts | 16% | 64 |
| **Graph features** | **Links to confirmed cases, short loops, counterparty reach, PageRank** | **34% (28% to 41%)** | **31** |
| Neighbourhood aggregation | Average behaviour of each account's neighbours (GraphSAGE-style) | 35% | 30 |

The big jump comes from adding the network. Neighbourhood aggregation adds about a point, within the margin of error. So I'd ship graph features and keep the heavier method in shadow mode until it earns its place.

The range in brackets is a 90% bootstrap interval.

## What the prototype shows

- **Investigate**: five real laundering patterns from the IBM data, scored by the model, including one it missed. There are also four illustrative scenarios for signals the IBM data doesn't include: shared devices, documents, addresses and directors. You can switch between Threadline's view and what rules would have flagged, reveal the dataset's answer, and draft a case summary.
- **Results on real data**: the catch-rate curve, the method ladder, results by laundering pattern, what drove the model, and what the results don't show.
- **Signal lab**: pick an alert budget and an explainability requirement, and it recommends a method using the measured catch rates.
- **Platform**: how one shared graph would serve four teams. Figures on this page are illustrative targets.

To run it, open `index.html` in a browser. To host it, turn on GitHub Pages for this repo (Settings > Pages > deploy from the `main` branch, root folder).

## How I tested it

- **Data**: the first 1,048,575 rows of IBM's HI-Small set, which is about one simulated day.
- **No look-ahead**: accounts confirmed as laundering between 00:00 and 06:00 act as known cases. Models train on accounts active from 06:00 to 13:00 (166,436 accounts, 141 laundering). They are tested on accounts active from 13:00 onwards (175,804 accounts, 173 laundering). Known cases for the test come only from before 13:00, and accounts already known are not scored.
- **Fair comparison**: every method is compared at the same share of innocent accounts flagged.
- **Models**: gradient-boosted trees with class weighting. Rules are ranked by money moved.

## What these results don't show

- The data is synthetic. IBM planted the laundering patterns, and every label is correct, so real-world catch rates would be lower. The gap between methods is the point, not the absolute numbers.
- This run covers about one simulated day, not the full 5 million transactions.
- The model leans on payment format because IBM's simulated launderers mostly use ACH. That's a quirk of the simulation, and I'd remove it before using the model on real data.
- The neighbourhood method is a shortcut, not a trained graph neural network. Real-time latency wasn't measured.

## Reproduce it

1. Download `HI-Small_Trans.csv`, `HI-Small_accounts.csv` and `HI-Small_Patterns.txt` from [IBM Transactions for Anti Money Laundering on Kaggle](https://www.kaggle.com/datasets/ealtman2019/ibm-transactions-for-anti-money-laundering-aml) into `data/`. Don't open the CSV in Excel first: Excel cuts it off at its row limit.
2. Install the packages and run the five steps:

```
pip install -r requirements.txt
mkdir -p out
python analysis/01_prepare.py
python analysis/02_ladder.py
python analysis/03_bootstrap.py
python analysis/04_cases.py
python analysis/05_bundle.py
```

The whole run takes about a minute on a laptop. Step 5 rebuilds `index.html` from `prototype/` and `results/`. The time windows in `02_ladder.py` are set for the first simulated day; a run on the full file would need them changed.

## Repo layout

```
index.html            the built prototype (open in a browser)
prototype/page.html   prototype source, with placeholders for the engine and data
prototype/engine.js   scoring engine and data for the illustrative scenarios
analysis/             data prep, method comparison, bootstrap, case extraction, bundling
results/              measured results, intervals and case networks used by the prototype
data/                 where the IBM files go (not included)
```

## Data and licence

The IBM data is published on Kaggle under the Community Data License Agreement and isn't included here. Kestrel Money and everything in the illustrative scenarios are fictional. The code is MIT licensed.

I built this with Claude as a coding and analysis partner.
