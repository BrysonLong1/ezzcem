{{ config(materialized='view') }}

select
  day,
  source,
  campaign_id,
  adset_id,
  creative_id,
  impressions
from acq_daily
