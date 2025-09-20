{{ config(materialized='view') }}
-- joins your marketing + finance: CAC, LTV, payback
with rev as (
  select user_id, sum(revenue) as ltv
  from events_purchases
  group by 1
),
acq as (
  -- naive CAC: spend / unique buyers acquired (you can refine by first touch)
  select strftime(day, '%Y-%m') as ym, sum(spend) as spend
  from mart_acq_daily group by 1
),
buyers as (
  select strftime(min(ts),'%Y-%m') as ym, count(distinct user_id) as new_buyers
  from events_purchases group by 1
),
m as (
  select a.ym, a.spend, b.new_buyers,
         case when b.new_buyers>0 then a.spend / b.new_buyers else null end as cac
  from acq a left join buyers b using (ym)
)
select m.*, (select avg(ltv) from rev) as avg_ltv,
       case when cac is not null and cac>0 then (select avg(ltv) from rev)/cac else null end as ltv_to_cac
from m order by ym desc
