import os, duckdb

DB_URL = os.getenv("DATABASE_URL", "duckdb:///ezz.duckdb")

def con():
    return duckdb.connect(DB_URL.replace("duckdb:///","")) if DB_URL.startswith("duckdb:///") else duckdb.connect("ezz.duckdb")

def init_schema():
    c = con()
    # VENUE-CENTRIC CORE
    c.execute("""
    create table if not exists venue (
      id uuid default uuid() primary key,
      name text not null,
      address text,
      city text,
      region text,
      timezone text default 'America/New_York',
      capacity integer
    );
    """)
    c.execute("""
    create table if not exists event (
      id uuid default uuid() primary key,
      venue_id uuid references venue(id),
      name text not null,
      starts_at timestamp not null,
      ends_at timestamp not null,
      status text default 'scheduled',  -- scheduled|open|closed|canceled
      provider text,                    -- 'eventlock' et al
      provider_event_id text,
      unique(provider, provider_event_id)
    );
    """)
    c.execute("""
    create table if not exists inventory_item (
      id uuid default uuid() primary key,
      event_id uuid references event(id),
      sku text,
      label text,
      price double,
      qty_total integer,
      qty_available integer
    );
    """)
    c.execute("""
    create table if not exists booking (
      id uuid default uuid() primary key,
      event_id uuid references event(id),
      customer_name text,
      customer_phone text,
      customer_email text,
      sku text,
      qty integer,
      amount double,
      currency text default 'USD',
      status text default 'confirmed',
      provider text,
      provider_booking_id text
    );
    """)
    c.execute("""
    create table if not exists checkin (
      id uuid default uuid() primary key,
      event_id uuid references event(id),
      booking_id uuid references booking(id),
      at timestamp default now(),
      gate text
    );
    """)
    c.execute("""
    create table if not exists settlement (
      id uuid default uuid() primary key,
      event_id uuid references event(id),
      gross double,
      fees double,
      tax double,
      net double,
      closed_at timestamp
    );
    """)
    c.execute("""
    create table if not exists webhook_eventlock_log (
      id uuid default uuid() primary key,
      received_at timestamp default now(),
      topic text,
      signature_valid boolean,
      payload json
    );
    """)

    # --- TEL INTEGRATION (optional mirror) ---

    # Venue-level connection toggle + credentials (stored as json; encrypt in prod)
    c.execute("""
    create table if not exists tel_link (
      id uuid default uuid() primary key,
      venue_id uuid references venue(id),
      status text default 'DISCONNECTED',       -- CONNECTED|DISCONNECTED
      mode text default 'pull',                 -- pull|push (mirror via API vs webhook)
      config json,                              -- {api_base, api_key, secret, scopes, etc.}
      connected_at timestamp,
      disconnected_at timestamp
    );
    """)

    # Mirrored promoter performance by event (only when venue opts in)
    c.execute("""
    create table if not exists promoter_performance (
      id uuid default uuid() primary key,
      venue_id uuid references venue(id),
      event_id uuid references event(id),
      tel_event_id text,                  -- TEL event foreign key
      tel_promoter_id text,               -- TEL promoter foreign key
      promoter_name text,
      invites integer,
      rsvps integer,
      checkins integer,
      sales double,
      payout double,
      last_sync_at timestamp,
      unique(event_id, tel_promoter_id)
    );
    """)

    # Audit of TEL syncs
    c.execute("""
    create table if not exists tel_sync_log (
      id uuid default uuid() primary key,
      venue_id uuid references venue(id),
      event_id uuid,
      action text,             -- connect|disconnect|pull|push
      status text,             -- OK|ERROR
      message text,
      at timestamp default now()
    );
    """)
    c.close()
