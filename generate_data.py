# generate_data.py
# Builds the synthetic CloudNest Software sales dataset (medium size) as CSV files.
# Output folder: data/
# Run: python generate_data.py

import csv
import os
import random
from datetime import date, timedelta

random.seed(40)

START = date(2024, 1, 1)
END = date(2025, 12, 31)
OUT_DIR = "data"
os.makedirs(OUT_DIR, exist_ok=True)

N_ACCOUNTS = 800
N_REPS = 40
N_LEADS = 5000


# ---------- small helpers ----------

def rand_date(start, end):
    """Random date between two dates, inclusive."""
    return start + timedelta(days=random.randint(0, (end - start).days))


def pick(weighted):
    """Pick a key from a dict of {value: weight}."""
    return random.choices(list(weighted.keys()), weights=list(weighted.values()))[0]


def write_csv(name, header, rows):
    path = os.path.join(OUT_DIR, name)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"{name}: {len(rows)} rows")


def quarter_of(d):
    return f"{d.year}-Q{(d.month - 1) // 3 + 1}"


# ---------- sales reps ----------

first_names = ["Aarav", "Vivaan", "Aditya", "Rohan", "Kabir", "Arjun", "Sahil", "Nikhil", "Rahul", "Karan",
               "Ananya", "Diya", "Isha", "Meera", "Priya", "Riya", "Sneha", "Neha", "Pooja", "Kavya",
               "Amit", "Vikram", "Manish", "Suresh", "Deepak", "Tanvi", "Shruti", "Nisha", "Varun", "Harsh"]
last_names = ["Sharma", "Patil", "Kulkarni", "Deshmukh", "Joshi", "Nair", "Iyer", "Reddy", "Gupta", "Mehta",
              "Shah", "Verma", "Singh", "Kapoor", "Bose", "Chopra", "Rao", "Menon", "Pillai", "Jain"]

regions = ["North", "South", "East", "West"]
region_weights = {"North": 25, "South": 25, "East": 15, "West": 35}

# the first four reps are regional managers (no manager of their own)
reps = []
used_names = set()
for rep_id in range(1, N_REPS + 1):
    while True:
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        if name not in used_names:
            used_names.add(name)
            break

    if rep_id <= 4:
        region = regions[rep_id - 1]
        team = "Enterprise"
        manager_id = None
        hire = rand_date(date(2019, 1, 1), date(2021, 12, 31))
    else:
        region = pick(region_weights)
        team = random.choices(["Inside Sales", "Mid Market", "Enterprise"], weights=[20, 12, 4])[0]
        manager_id = regions.index(region) + 1
        hire = rand_date(date(2021, 6, 1), date(2025, 6, 30))
    reps.append([rep_id, name, team, region, manager_id, hire.isoformat()])

write_csv("sales_reps.csv",
          ["rep_id", "rep_name", "team", "region", "manager_id", "hire_date"], reps)

reps_by_team = {}
for r in reps:
    reps_by_team.setdefault(r[2], []).append(r)

# ---------- accounts ----------

prefixes = ["Meridian", "Orbit", "Vertex", "Summit", "Crescent", "Zenith", "Nimbus", "Apex", "Harbor", "Pioneer",
            "Lumen", "Cobalt", "Evergreen", "Sterling", "Atlas", "Beacon", "Quantum", "Falcon", "Redwood", "Silverline"]
suffix_by_industry = {
    "Banking": ["Bank", "Finance", "Capital", "Credit Union"],
    "Retail": ["Retail", "Stores", "Mart", "Outlets"],
    "Healthcare": ["Health", "Care", "Clinics", "Medical"],
    "Logistics": ["Logistics", "Freight", "Cargo", "Transport"],
    "Manufacturing": ["Industries", "Works", "Manufacturing", "Components"],
}
industry_weights = {"Banking": 25, "Retail": 25, "Healthcare": 15, "Logistics": 15, "Manufacturing": 20}
band_weights = {"1-50": 30, "51-200": 30, "201-1000": 25, "1000+": 15}

accounts = []
used_acc_names = set()
for acc_id in range(1, N_ACCOUNTS + 1):
    industry = pick(industry_weights)
    acc_name = f"{random.choice(prefixes)} {random.choice(suffix_by_industry[industry])}"
    if acc_name in used_acc_names:
        # name already taken, so add the account number to keep it unique
        acc_name = f"{acc_name} {acc_id}"
    used_acc_names.add(acc_name)
    accounts.append([acc_id, acc_name, industry, pick(region_weights),
                     pick(band_weights), rand_date(date(2022, 1, 1), date(2025, 9, 30)).isoformat()])

# planted issue: 4 accounts that repeat another account's name (duplicates for the data quality step)
for i in range(4):
    accounts[random.randint(500, N_ACCOUNTS - 1)][1] = accounts[i][1]

write_csv("accounts.csv",
          ["account_id", "account_name", "industry", "region", "employee_band", "created_date"], accounts)


def team_for_band(band):
    if band == "1000+":
        return "Enterprise"
    if band == "201-1000":
        return "Mid Market"
    return "Inside Sales"


# ---------- leads ----------

source_weights = {"Website": 30, "Webinar": 20, "Event": 15, "Outbound": 20, "Referral": 15}

# probability of moving to the next funnel stage, by lead source
p_mql = {"Referral": 0.85, "Webinar": 0.70, "Website": 0.65, "Event": 0.62, "Outbound": 0.45}
p_sql = {"Referral": 0.75, "Webinar": 0.60, "Website": 0.55, "Event": 0.55, "Outbound": 0.45}
p_conv = {"Referral": 0.85, "Webinar": 0.72, "Website": 0.68, "Event": 0.65, "Outbound": 0.53}

leads = []
for lead_id in range(1, N_LEADS + 1):
    acc = random.choice(accounts)
    team = team_for_band(acc[4])
    created = rand_date(START, END)

    # only reps who have already joined by the lead date can own the lead
    team_reps = [r for r in reps_by_team[team] if r[5] <= created.isoformat()]

    # 70 percent of the time the lead goes to a rep from the same region
    same_region = [r for r in team_reps if r[3] == acc[3]]
    rep = random.choice(same_region) if same_region and random.random() < 0.7 else random.choice(team_reps)

    source = pick(source_weights)
    mql = sql = conv = None
    status = "New"

    # walk the lead through the funnel, stopping when a stage fails or the data ends
    if random.random() < p_mql[source]:
        mql = created + timedelta(days=random.randint(1, 14))
        if mql <= END:
            status = "MQL"
            if random.random() < p_sql[source]:
                sql = mql + timedelta(days=random.randint(2, 20))
                if sql <= END:
                    status = "SQL"
                    if random.random() < p_conv[source]:
                        conv = sql + timedelta(days=random.randint(3, 25))
                        if conv <= END:
                            status = "Converted"
                        else:
                            conv = None
                    elif random.random() < 0.5:
                        status = "Disqualified"
                else:
                    sql = None
            elif random.random() < 0.4:
                status = "Disqualified"
        else:
            mql = None
    elif random.random() < 0.3:
        status = "Disqualified"

    leads.append([lead_id, acc[0], rep[0], source, status, created.isoformat(),
                  mql.isoformat() if mql else "", sql.isoformat() if sql else "",
                  conv.isoformat() if conv else ""])

# planted issues for the data quality step
for idx in random.sample(range(N_LEADS), 15):       # 15 leads with a missing lead source
    leads[idx][3] = ""
with_both = [row for row in leads if row[6] and row[7]]
for row in random.sample(with_both, 10):             # 10 leads where SQL date is before MQL date
    row[6], row[7] = row[7], row[6]

write_csv("leads.csv",
          ["lead_id", "account_id", "rep_id", "lead_source", "lead_status", "created_date",
           "mql_date", "sql_date", "converted_date"], leads)

# ---------- opportunities ----------

products = {"Analytics Suite": 45, "Data Connect": 30, "Automation Cloud": 25}
team_by_rep = {r[0]: r[2] for r in reps}
region_by_acc = {a[0]: a[3] for a in accounts}

amount_range = {"Inside Sales": (5000, 25000), "Mid Market": (20000, 80000), "Enterprise": (80000, 400000)}
cycle_days = {"Inside Sales": (15, 45), "Mid Market": (30, 90), "Enterprise": (60, 180)}
base_win = {"Inside Sales": 0.28, "Mid Market": 0.24, "Enterprise": 0.20}
source_boost = {"Referral": 0.10, "Webinar": 0.03, "Website": 0.0, "Event": 0.0, "Outbound": -0.05}

opps = []
opp_id = 1
for row in leads:
    if row[4] != "Converted":
        continue
    lead_id, acc_id, rep_id, source = row[0], row[1], row[2], row[3]
    team = team_by_rep[rep_id]
    created = date.fromisoformat(row[8]) + timedelta(days=random.randint(0, 5))
    if created > END:
        continue

    low, high = amount_range[team]
    amount = round(random.uniform(low, high), 2)
    close = created + timedelta(days=random.randint(*cycle_days[team]))

    if close > END:
        # still open at the end of the data
        stage = random.choices(["Discovery", "Proposal", "Negotiation"], weights=[30, 40, 30])[0]
        close_text, is_won = "", ""
    else:
        win_prob = base_win[team] + source_boost.get(source, 0)
        won = random.random() < win_prob
        stage = "Closed Won" if won else "Closed Lost"
        close_text, is_won = close.isoformat(), "true" if won else "false"

    opps.append([opp_id, lead_id, acc_id, rep_id, pick(products), stage, amount,
                 created.isoformat(), close_text, is_won])
    opp_id += 1

# planted issues for the data quality step
for idx in random.sample(range(len(opps)), 6):       # 6 deals with a missing amount
    opps[idx][6] = ""
closed_rows = [row for row in opps if row[8]]
for row in random.sample(closed_rows, 5):            # 5 deals that close before they were created
    row[7], row[8] = row[8], row[7]

write_csv("opportunities.csv",
          ["opp_id", "lead_id", "account_id", "rep_id", "product_line", "stage", "amount",
           "created_date", "close_date", "is_won"], opps)

# ---------- quotas ----------
# quota is set from what each team actually sells per rep per quarter, then varied by rep

won_by_rep_q = {}
for o in opps:
    if o[9] == "true" and o[6] != "" and o[8]:
        key = (o[3], quarter_of(date.fromisoformat(o[8])))
        won_by_rep_q[key] = won_by_rep_q.get(key, 0) + float(o[6])

quarters = [f"{y}-Q{q}" for y in (2024, 2025) for q in (1, 2, 3, 4)]
quarter_start = {q: date(int(q[:4]), (int(q[-1]) - 1) * 3 + 1, 1) for q in quarters}


def has_quota(rep, q):
    """A rep carries a quota once they have joined within the first 60 days of the quarter."""
    return date.fromisoformat(rep[5]) <= quarter_start[q] + timedelta(days=60)


# team average only counts quarters where the rep carried a quota
team_avg = {}
for team, team_list in reps_by_team.items():
    totals = [won_by_rep_q.get((r[0], q), 0) for r in team_list for q in quarters if has_quota(r, q)]
    team_avg[team] = sum(totals) / len(totals)

quotas = []
for r in reps:
    for q in quarters:
        if not has_quota(r, q):
            continue                                  # rep had not joined yet
        quota = round(team_avg[r[2]] * random.uniform(0.55, 0.95), -3)
        quotas.append([r[0], q, max(quota, 10000)])

write_csv("quotas.csv", ["rep_id", "quarter", "quota_amount"], quotas)

# ---------- commission plan ----------
# attainment is a ratio: 1.00 means 100 percent of quota

plan = [
    [1, 0.00, 0.50, 0.0200],
    [2, 0.50, 0.90, 0.0400],
    [3, 0.90, 1.20, 0.0600],
    [4, 1.20, 9.99, 0.0800],
]
write_csv("commission_plan.csv", ["tier", "min_attainment", "max_attainment", "commission_rate"], plan)
