{{ config(materialized='view') }}
with jl as (
  select l.*, a.type, a.name from fin_journal_line l join fin_account a on a.id = l.account_id
)
select
  sum(case when type='ASSET' then debit - credit else 0 end) as assets,
  sum(case when type='LIABILITY' then credit - debit else 0 end) as liabilities,
  sum(case when type='EQUITY' then credit - debit else 0 end) as equity
from jl
