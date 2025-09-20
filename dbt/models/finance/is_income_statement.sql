{{ config(materialized='view') }}
with jl as (
  select l.*, a.type, a.name, e.ts::date as day
  from fin_journal_line l
  join fin_account a on a.id = l.account_id
  join fin_journal_entry e on e.id = l.entry_id
),
m as (
  select strftime(day, '%Y-%m') as ym,
         sum(case when type='REVENUE' then credit - debit else 0 end) as revenue,
         sum(case when type='EXPENSE' then debit - credit else 0 end) as expense
  from jl
  group by 1
)
select ym,
       revenue,
       expense,
       revenue - expense as ebitda
from m
order by ym desc
