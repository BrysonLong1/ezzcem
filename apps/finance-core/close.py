from datetime import datetime, timezone, date
from .db import con

# Account helpers
def get_acct_id(c, code, name, type_):
    row = c.execute("select id from fin_account where code=?", [code]).fetchone()
    if row: return row[0]
    row = c.execute("insert into fin_account(code,name,type) values (?,?,?) returning id", [code,name,type_]).fetchone()
    return row[0]

def monthly_close(month: date, tax_reserve_pct: float = 0.25, batch_label: str | None = None):
    """
    Posts:
      - Recognize Stripe revenue, fees, tax (liabilities), cash
      - Moves tax reserve % of net deposits into 'Tax Reserve' (equity/liability)
    Assumes fin_txn_raw loaded for the month.
    """
    c = con()
    batch = batch_label or f"{month:%Y-%m} CLOSE"

    acct_cash = get_acct_id(c, "1000", "Cash - Operating", "ASSET")
    acct_ar   = get_acct_id(c, "1100", "Accounts Receivable", "ASSET")          # optional
    acct_rev  = get_acct_id(c, "4000", "Sales - Services", "REVENUE")
    acct_fee  = get_acct_id(c, "6100", "Processing Fees (Stripe)", "EXPENSE")
    acct_tax  = get_acct_id(c, "2200", "Sales Tax Payable", "LIABILITY")
    acct_res  = get_acct_id(c, "2300", "Income Tax Reserve", "LIABILITY")

    start = date(month.year, month.month, 1)
    end = date(month.year + (1 if month.month==12 else 0),
               1 if month.month==12 else month.month+1, 1)

    # Aggregate raw txns for the month
    rows = c.execute("""
      select kind, sum(gross) as gross, sum(fee) as fee, sum(tax) as tax, sum(net) as net
      from fin_txn_raw
      where ts >= ? and ts < ?
      group by 1
    """, [start, end]).fetchall()

    # Build journal entries
    for kind, gross, fee, tax, net in rows:
        # Revenue recognition on charges
        if kind in ("charge","refund"):
            e = c.execute("insert into fin_journal_entry(ts,memo,batch) values (?,?,?) returning id",
                          [datetime.now(timezone.utc), f"Stripe {kind} {month:%Y-%m}", batch]).fetchone()[0]
            # Debit Cash (net + fee + tax) = gross
            c.execute("insert into fin_journal_line(entry_id,account_id,debit,credit,memo) values (?,?,?,?,?)",
                      [e, acct_cash, max(gross,0), 0.0, f"Gross inflow {kind}"])
            if gross < 0:
                # refunds (reverse)
                c.execute("update fin_journal_line set debit=0.0, credit=? where entry_id=? and account_id=?",
                          [abs(gross), e, acct_cash])

            # Credit Revenue (net of refunds)
            if gross != 0:
                c.execute("insert into fin_journal_line(entry_id,account_id,debit,credit,memo) values (?,?,?,?,?)",
                          [e, acct_rev, 0.0, max(gross,0), "Recognize revenue"])
                if gross < 0:
                    c.execute("update fin_journal_line set debit=?, credit=0.0 where entry_id=? and account_id=?",
                              [abs(gross), e, acct_rev])

            # Fees (expense)
            if abs(fee) > 0:
                c.execute("insert into fin_journal_line(entry_id,account_id,debit,credit,memo) values (?,?,?,?,?)",
                          [e, acct_fee, abs(fee), 0.0, "Stripe fees"])

            # Sales tax payable (liability)
            if abs(tax) > 0:
                # tax collected from customers increases liability
                if tax > 0:
                    c.execute("insert into fin_journal_line(entry_id,account_id,debit,credit,memo) values (?,?,?,?,?)",
                              [e, acct_tax, 0.0, tax, "Sales tax collected"])
                else:
                    c.execute("insert into fin_journal_line(entry_id,account_id,debit,credit,memo) values (?,?,?,?,?)",
                              [e, acct_tax, abs(tax), 0.0, "Sales tax remitted"])

    # Tax reserve move (weekly IRL; summarized here)
    total_net = c.execute("""
      select coalesce(sum(net),0) from fin_txn_raw where ts >= ? and ts < ?
    """, [start, end]).fetchone()[0]
    reserve_amt = round(max(total_net,0) * tax_reserve_pct, 2)
    if reserve_amt > 0:
        e = c.execute("insert into fin_journal_entry(ts,memo,batch) values (?,?,?) returning id",
                      [datetime.now(timezone.utc), f"Tax Reserve {month:%Y-%m}", batch]).fetchone()[0]
        # Move from Cash to Tax Reserve liability (internal transfer)
        c.execute("insert into fin_journal_line(entry_id,account_id,debit,credit,memo) values (?,?,?,?,?)",
                  [e, acct_res, 0.0, reserve_amt, "Set aside reserve"])
        c.execute("insert into fin_journal_line(entry_id,account_id,debit,credit,memo) values (?,?,?,?,?)",
                  [e, get_acct_id(c,"1000","Cash - Operating","ASSET"), reserve_amt, 0.0, "Set aside reserve"])
        c.execute("insert into fin_tax_reserve(ts,percent,amount,memo) values (?,?,?,?)",
                  [datetime.now(timezone.utc), tax_reserve_pct, reserve_amt, f"{month:%Y-%m} reserve"])

    # Reconciliation snapshot (books total vs raw)
    books_rev = c.execute("""
      with jl as (
        select l.*, a.type, a.name
        from fin_journal_line l join fin_account a on a.id = l.account_id
      )
      select coalesce(sum(credit - debit),0) from jl where type='REVENUE'
    """).fetchone()[0]
    raw_rev = c.execute("""
      select coalesce(sum(gross),0) from fin_txn_raw where ts >= ? and ts < ? and kind in ('charge','refund')
    """,[start,end]).fetchone()[0]
    variance = (raw_rev or 0) - (books_rev or 0)
    c.execute("insert into fin_recon(month,source,external_total,books_total,variance,status) values (?,?,?,?,?,?)",
              [start, "stripe", raw_rev, books_rev, variance, "OK" if abs(variance) < 1e-6 else "INVESTIGATE"])
    c.close()
    return {"month": f"{month:%Y-%m}", "reserve": reserve_amt, "variance": variance}
