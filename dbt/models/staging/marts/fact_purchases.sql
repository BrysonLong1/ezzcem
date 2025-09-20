{{ config(materialized='view') }}

select
  date_trunc('day', ts)::date as day,
  source,
  campaign_id,
  adset_id,
  creative_id,
  sum(revenue) as revenue,
  sum(coalesce(cost_of_goods,0)) as cogs,
  count(*) as orders
from events_purchases
group by 1,2,3,4,5
