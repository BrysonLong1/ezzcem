{{ config(materialized='view') }}

with clicks as (
  select day, source, campaign_id, adset_id, creative_id, clicks
  from {{ ref('fact_clicks') }}
),
purchases as (
  select day, source, campaign_id, adset_id, creative_id, orders
  from {{ ref('fact_purchases') }}
)
select
  coalesce(c.day,p.day) as day,
  coalesce(c.source,p.source) as source,
  coalesce(c.campaign_id,p.campaign_id) as campaign_id,
  coalesce(c.adset_id,p.adset_id) as adset_id,
  coalesce(c.creative_id,p.creative_id) as creative_id,
  coalesce(c.clicks,0) as clicks,
  coalesce(p.orders,0) as orders,
  case when coalesce(c.clicks,0) > 0 then p.orders::double / c.clicks else 0 end as cvr,
  null::double as cpa -- filled if you join spend per conversion
from clicks c
full outer join purchases p using(day,source,campaign_id,adset_id,creative_id)
