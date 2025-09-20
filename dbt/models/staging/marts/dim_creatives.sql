{{ config(materialized='view') }}
-- Placeholder: in future join creative metadata
select distinct
  source, campaign_id, adset_id, creative_id
from acq_daily
