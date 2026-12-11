-- Sales Pipeline and Commission Analytics
-- Fictional company: CloudNest Software (B2B SaaS). All data is synthetic.
-- Engine: DuckDB.

-- Accounts: the companies CloudNest sells to
create table accounts (
    account_id      integer primary key,
    account_name    varchar not null,
    industry        varchar,            -- Banking, Retail, Healthcare, Logistics, Manufacturing
    region          varchar,            -- North, South, East, West
    employee_band   varchar,            -- 1-50, 51-200, 201-1000, 1000+
    created_date    date
);

-- Sales reps: who owns leads and deals
create table sales_reps (
    rep_id          integer primary key,
    rep_name        varchar not null,
    team            varchar,            -- Inside Sales, Mid Market, Enterprise
    region          varchar,
    manager_id      integer,            -- points to another rep_id
    hire_date       date
);

-- Leads: marketing and sales leads moving through the funnel
create table leads (
    lead_id         integer primary key,
    account_id      integer references accounts(account_id),
    rep_id          integer references sales_reps(rep_id),
    lead_source     varchar,            -- Webinar, Website, Referral, Outbound, Event
    lead_status     varchar,            -- New, MQL, SQL, Converted, Disqualified
    created_date    date,
    mql_date        date,
    sql_date        date,
    converted_date  date
);

-- Opportunities: deals created from converted leads
create table opportunities (
    opp_id          integer primary key,
    lead_id         integer references leads(lead_id),
    account_id      integer references accounts(account_id),
    rep_id          integer references sales_reps(rep_id),
    product_line    varchar,            -- Analytics Suite, Data Connect, Automation Cloud
    stage           varchar,            -- Discovery, Proposal, Negotiation, Closed Won, Closed Lost
    amount          decimal(12,2),
    created_date    date,
    close_date      date,
    is_won          boolean
);

-- Quotas: quarterly target per rep
create table quotas (
    rep_id          integer references sales_reps(rep_id),
    quarter         varchar,            -- example: 2025-Q1
    quota_amount    decimal(12,2),
    primary key (rep_id, quarter)
);

-- Commission plan: payout rate by quota attainment band
create table commission_plan (
    tier            integer primary key,
    min_attainment  decimal(5,2),       -- 0.00 means 0 percent
    max_attainment  decimal(5,2),
    commission_rate decimal(5,4)        -- 0.0500 means 5 percent of closed won amount
);
