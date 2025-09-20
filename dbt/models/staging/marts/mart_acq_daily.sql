{{ config(materialized='view') }}

with base as (
  select
    a.day, a.source, a.campaign_id, a.adset_id, a.creative_id,
    a.impressions,
    a.clicks,
    a.spend
  from acq_daily a
),
metrics as (
  select
    day, source, campaign_id, adset_id, creative_id,
    impressions,
    clicks,
    spend,
    case when impressions > 0 then clicks::double / impressions else 0 end as ctr,
    case when clicks > 0 then spend / clicks else null end as cpc,
    case when impressions > 0 then (spend / impressions) * 1000 else null end as cpm
  from base
)
select * from metrics
