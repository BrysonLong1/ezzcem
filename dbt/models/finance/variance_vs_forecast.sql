{{ config(materialized='view') }}
with actual as (
  select ym, sum(revenue) as revenue, sum(expense) as expense
  from {{ ref('is_income_statement') }}
  group by 1
),
fc as (
  select strftime(month, '%Y-%m') as ym,
         sum(case when metric='revenue' then amount else 0 end) as f_rev,
         sum(case when metric='opex' then amount else 0 end) as f_opex
  from fin_forecast where scenario='base'
  group by 1
)
select
  coalesce(a.ym, f.ym) as ym,
  a.revenue, f.f_rev, (a.revenue - f.f_rev) as rev_var,
  a.expense, f.f_opex, (a.expense - f.f_opex) as opex_var
from actual a
full outer join fc f using (ym)
order by ym desc
