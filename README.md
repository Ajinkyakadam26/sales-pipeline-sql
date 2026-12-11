# Sales Pipeline and Commission Analytics (SQL)

A SQL project on a Salesforce style sales dataset for a fictional B2B SaaS company, CloudNest Software. It follows a deal from first lead to closed won, then works out how reps did against quota and what commission they earned.

All data is synthetic. I generated it with a Python script so I could control the size, plant realistic data problems, and check my SQL against known answers.

## Business questions
1. How well do leads convert at each funnel stage (Lead, MQL, SQL, Opportunity, Won)?
2. Which lead sources, regions and products bring the most revenue?
3. How long does a deal take to close?
4. Which reps and teams hit quota?
5. How much commission does each rep earn under the commission plan, and what does it cost the company?

## Tools
DuckDB, SQL (CTEs, window functions, subqueries, views, FILTER clauses), Python for data generation, Google Colab.

## The data
Two years of activity, January 2024 to December 2025.

| Table | Rows | What it holds |
|---|---|---|
| accounts | 800 | Customer companies, with industry, region and size |
| sales_reps | 40 | Reps in three teams (Inside Sales, Mid Market, Enterprise) plus four regional managers |
| leads | 5,000 | Every lead, with the date it reached each funnel stage |
| opportunities | 1,313 | Deals created from converted leads, 87 still open at the end of the data |
| quotas | 280 | Quarterly quota per rep |
| commission_plan | 4 | Commission rate by quota attainment tier |

## Data quality
I planted five kinds of problems in the data on purpose, found them with SQL, and handled them without deleting anything. Raw tables are never changed. The clean views flag the bad rows and each analysis decides what to include.

| Problem | Rows | How it is handled |
|---|---|---|
| Lead with no source | 15 | Labelled Unknown and kept in all totals |
| SQL date before MQL date | 10 | Kept for funnel counts, left out of days between stages |
| Deal with no amount | 6 | Kept for deal counts, left out of revenue and deal size |
| Deal closed before it was created | 5 | Kept for win rate, left out of sales cycle length |
| Account name used twice | 4 names, 8 accounts | Both accounts kept, because two companies can share a name |

I also found and fixed a problem in my own data generator while checking my work. A reconciliation query showed 1.77M of won revenue that did not fall in any quota row. The cause was deals being credited to reps before their hire date. After the fix the same query returns zero.

## Findings

### 1. The funnel
| Stage | Count | Step conversion |
|---|---|---|
| Leads | 5,000 | |
| MQL | 3,222 | 64.4% |
| SQL | 1,863 | 57.8% |
| Opportunity | 1,319 | 70.8% |
| Won | 362 | 27.4% |

Only 7.2% of leads end up as a won deal. Before an opportunity exists, the weakest handoff is MQL to SQL, where 42% of marketing qualified leads never reach sales. A lead takes about 33 days to become an opportunity: 7.5 days to MQL, 11 days more to SQL, and 14 days more to convert.

Lead to opportunity conversion is steady month to month, between 20% and 33% from January 2024 to November 2025 with no trend. December 2025 is left out because those leads have not had time to convert.

### 2. Lead source decides the outcome
| Source | Leads | Lead to opportunity | Lead to won | Win rate on closed deals | Won revenue |
|---|---|---|---|---|---|
| Referral | 687 | 54.4% | 18.3% | 37.0% | 6.81M |
| Webinar | 999 | 29.5% | 7.6% | 27.2% | 3.82M |
| Website | 1,557 | 24.9% | 6.2% | 26.6% | 3.71M |
| Event | 726 | 21.1% | 5.2% | 27.5% | 1.88M |
| Outbound | 1,016 | 10.2% | 2.3% | 23.5% | 1.16M |

Referral is 14% of leads but 35% of all wins and 39% of revenue. Outbound is 20% of leads but only 6% of wins. Website brings the most leads, yet converts at a third of the Referral rate. If I had to move budget, I would move it toward referrals first.

### 3. Sales performance
Across 1,226 closed deals the win rate is 29.5%, with 17.64M in won revenue, an average deal of about 48.9K, and an average sales cycle of 46 days.

- **By product:** Analytics Suite earns the most (8.12M, 46% of revenue). Automation Cloud wins most often (31.9%).
- **By team:** Enterprise closes only 37 deals, but they average 260K and take 119 days. That is 55% of all revenue from 10% of the won deals. Inside Sales closes 243 small deals (about 15K each) in 31 days.
- **By region:** lead conversion is similar everywhere (25% to 27%). West earns the most revenue (4.99M), North has the largest deals (66.8K average), and East wins most often (37.6%).

### 4. Quota and commission
Attainment is won revenue in a quarter divided by that rep's quota.

- The company sold 17.64M against 13.1M of quota, about 135%, and 140 of 280 rep quarters (50%) hit quota.
- Attainment splits into two groups. 39% of rep quarters finished under 50% of quota and about 43% finished above 120%. Only 18% landed in between.
- Enterprise is feast or famine. Its median attainment is 0.00, because most Enterprise rep quarters close nothing, yet the team brings in 55% of revenue through a few large deals. Inside Sales has a median of 1.14 and Mid Market 0.84.
- Commission costs 1.37M, which is **7.8% of won revenue**. The top tier (8%) accounts for 94.5% of that cost.
- The plan pays the tier rate on all revenue once a rep crosses a threshold. A marginal plan, where each slice of revenue earns its own rate, would cost less. That is worth modelling next.
- One Mid Market rep hit quota in all 8 quarters. The highest paid rep, in Enterprise, earned 225K in commission and hit quota in 6 of 8.

## Assumptions and limits
- Win rate counts closed deals only. Open deals are excluded.
- Commission is the rate of the tier a rep reaches, applied to all won revenue in that quarter.
- A rep carries a quota from the quarter they joined, if they joined in its first 60 days.
- Six converted leads have no opportunity, because their opportunity would have been created after the data ends.
- The data is synthetic, so the patterns reflect how I built the generator, plus random variation. The method matters more than the exact numbers.

## Project structure
- schema.sql: table definitions
- generate_data.py: creates the synthetic data (seed 40, so results repeat)
- data/: generated CSV files
- sql/01_data_quality.sql: checks for the planted problems
- sql/02_clean_views.sql: clean views that flag bad rows
- sql/03_funnel.sql: funnel analysis by source, region and month
- sql/04_performance.sql: win rate, revenue, deal size and sales cycle
- sql/05_attainment_view.sql: quota attainment and commission per rep per quarter
- sql/06_commission.sql: commission analysis and a reconciliation check
- sales_pipeline_sql.ipynb: Colab notebook that runs everything

## How to run
1. Open the notebook in Google Colab and mount your Drive.
2. Run `python generate_data.py` to create the CSV files in data/.
3. Load the CSVs into DuckDB using schema.sql.
4. Run the SQL files in order, 01 to 06.
