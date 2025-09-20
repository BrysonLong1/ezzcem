{{ config(materialized='view') }}

select
  day,
  source,
  campaign_id,
  adset_id,
  creative_id,
  clicks
from acq_daily
