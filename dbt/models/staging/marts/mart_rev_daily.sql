{{ config(materialized='view') }}

with acq as (
  select day, source, campaign_id, adset_id, creative_id, spend
  from {{ ref('mart_acq_daily') }}
),
p as (
  select day, source, campaign_id, adset_id, creative_id, revenue, cogs, orders
  from {{ ref('fact_purchases') }}
),
joined as (
  select
    coalesce(a.day,p.day) as day,
    coalesce(a.source,p.source) as source,
    coalesce(a.campaign_id,p.campaign_id) as campaign_id,
    coalesce(a.adset_id,p.adset_id) as adset_id,
    coalesce(a.creative_id,p.creative_id) as creative_id,
    coalesce(a.spend,0) as spend,
    coalesce(p.revenue,0) as revenue,
    coalesce(p.cogs,0) as cogs,
    coalesce(p.orders,0) as orders
  from acq a
  full outer join p using(day,source,campaign_id,adset_id,creative_id)
)
select
  *,
  case when spend > 0 then revenue / spend else null end as roas,
  case when spend > 0 then (revenue - cogs - spend) / spend else null end as roi,
  case when orders > 0 then revenue / orders else null end as aov
from joined
