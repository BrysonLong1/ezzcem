from fastapi import APIRouter
from pydantic import BaseModel
from datetime import date
from .db import init_schema, con
from .close import monthly_close

router = APIRouter(prefix="/finance", tags=["finance"])
init_schema()

class TxnIn(BaseModel):
    ts: str
    source: str
    kind: str
    external_id: str | None = None
    currency: str = "USD"
    gross: float
    fee: float = 0.0
    tax: float = 0.0
    net: float
    customer_id: str | None = None
    memo: str | None = None

@router.post("/txn")
def ingest_txn(txn: TxnIn):
    c = con()
    c.execute("""
      insert into fin_txn_raw(ts,source,kind,external_id,currency,gross,fee,tax,net,customer_id,memo)
      values (?,?,?,?,?,?,?,?,?,?,?)
    """, [txn.ts, txn.source, txn.kind, txn.external_id, txn.currency, txn.gross, txn.fee, txn.tax, txn.net, txn.customer_id, txn.memo])
    c.close()
    return {"ok": True}

class CloseIn(BaseModel):
    month: str          # 'YYYY-MM-01'
    tax_reserve_pct: float = 0.25

@router.post("/close")
def run_close(body: CloseIn):
    y,m,_ = map(int, body.month.split('-'))
    res = monthly_close(date(y,m,1), body.tax_reserve_pct)
    return res

@router.get("/statements/income")
def income_statement():
    c = con()
    df = c.execute("""
      with jl as (
        select l.*, a.type, a.name, e.ts::date as day
        from fin_journal_line l
        join fin_account a on a.id = l.account_id
        join fin_journal_entry e on e.id = l.entry_id
      )
      select strftime(day, '%Y-%m') as ym,
             sum(case when type='REVENUE' then credit - debit else 0 end) as revenue,
             sum(case when name like 'Processing Fees%' then debit - credit else 0 end) as fees,
             sum(case when type='EXPENSE' and name not like 'Processing Fees%' then debit - credit else 0 end) as opex,
             sum(case when type='REVENUE' then credit - debit else 0 end)
             - sum(case when type='EXPENSE' then debit - credit else 0 end) as ebit
      from jl
      group by 1
      order by 1 desc
    """).fetch_df()
    return df.to_dict(orient="records")

@router.get("/statements/balance")
def balance_sheet():
    c = con()
    df = c.execute("""
      with jl as (
        select l.*, a.type, a.name
        from fin_journal_line l join fin_account a on a.id = l.account_id
      )
      select
        sum(case when type='ASSET' then debit - credit else 0 end) as assets,
        sum(case when type='LIABILITY' then credit - debit else 0 end) as liabilities,
        sum(case when type='EQUITY' then credit - debit else 0 end) as equity
      from jl
    """).fetch_df()
    return df.to_dict(orient="records")

@router.get("/statements/cashflow")
def cashflow():
    c = con()
    df = c.execute("""
      select strftime(ts, '%Y-%m') as ym,
             sum(case when gross > 0 then gross else 0 end) as cash_in,
             sum(case when gross < 0 then -gross else 0 end) as cash_out,
             sum(net) as net_change
      from fin_txn_raw
      group by 1 order by 1 desc
    """).fetch_df()
    return df.to_dict(orient="records")
