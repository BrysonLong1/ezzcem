import os, duckdb

DB_URL = os.getenv("DATABASE_URL", "duckdb:///ezz.duckdb")

def con():
    return duckdb.connect(DB_URL.replace("duckdb:///","")) if DB_URL.startswith("duckdb:///") else duckdb.connect("ezz.duckdb")

def init_schema():
    c = con()
    # Chart of Accounts
    c.execute("""
    create table if not exists fin_account (
      id uuid default uuid() primary key,
      code text not null,            -- e.g., '4000'
      name text not null,            -- 'Sales - Services'
      type text not null,            -- 'ASSET'|'LIABILITY'|'EQUITY'|'REVENUE'|'EXPENSE'
      parent_id uuid,                -- rollups
      quickbooks_id text,            -- mapping to QBO
      unique(code)
    );
    """)
    # Raw transactions from sources (Stripe/Shopify/Bank)
    c.execute("""
    create table if not exists fin_txn_raw (
      id uuid default uuid() primary key,
      ts timestamp not null,
      source text not null,          -- 'stripe'|'bank'|'manual'
      kind text not null,            -- 'charge'|'payout'|'fee'|'tax'|'refund'
      external_id text,              -- stripe charge id / bank ref
      currency text default 'USD',
      gross double not null,         -- + for inflow, - for outflow
      fee double default 0.0,        -- stripe fees etc.
      tax double default 0.0,        -- collected sales tax
      net double not null,           -- gross - fee - tax
      customer_id text,              -- optional
      memo text
    );
    """)
    # Journal entries (double-entry)
    c.execute("""
    create table if not exists fin_journal_entry (
      id uuid default uuid() primary key,
      ts timestamp not null,
      memo text,
      posted boolean default true,
      batch text         -- e.g., '2025-08 CLOSE'
    );
    """)
    c.execute("""
    create table if not exists fin_journal_line (
      id uuid default uuid() primary key,
      entry_id uuid references fin_journal_entry(id),
      account_id uuid references fin_account(id),
      debit double default 0.0,
      credit double default 0.0,
      entity_id text,    -- customer/vendor/promoter
      memo text
    );
    """)
    # Close / reconciliation artifacts
    c.execute("""
    create table if not exists fin_recon (
      id uuid default uuid() primary key,
      month date not null,             -- first day of month
      source text not null,            -- 'stripe'|'bank'
      external_total double,           -- sum from statement
      books_total double,              -- sum from our books
      variance double,                 -- external - books
      status text default 'OPEN'       -- 'OPEN'|'OK'|'INVESTIGATE'
    );
    """)
    # Tax reserve scheduled moves
    c.execute("""
    create table if not exists fin_tax_reserve (
      id uuid default uuid() primary key,
      ts timestamp not null,
      percent double not null,         -- e.g., 0.25 (25%)
      amount double not null,
      memo text
    );
    """)
    # Forecast vs actual (variance)
    c.execute("""
    create table if not exists fin_forecast (
      id uuid default uuid() primary key,
      month date not null,
      metric text not null,            -- 'revenue'|'cogs'|'opex'
      scenario text not null,          -- 'base'|'cons'|'agg'
      amount double not null
    );
    """)
    c.close()
