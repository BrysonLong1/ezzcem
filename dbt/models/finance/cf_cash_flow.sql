{{ config(materialized='view') }}
select strftime(ts, '%Y-%m') as ym,
       sum(case when net > 0 then net else 0 end) as operating_in,
       sum(case when net < 0 then -net else 0 end) as operating_out,
       sum(net) as net_change
from fin_txn_raw
group by 1 order by 1 desc
