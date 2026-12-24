-- Ledgr demo wallet: database setup
--
-- Run this once, as a superuser, against an empty database:
--   createdb ledgr_demo
--   psql -d ledgr_demo -v ro_password='choose-a-password' -f schema.sql
--
-- It is safe to run again: existing objects are kept.

-- Deposits the wallet app has started with Paystack.
-- One row per checkout, keyed by the Paystack reference.
create table if not exists deposits (
    reference   text primary key,
    email       text           not null,
    amount      numeric(12, 2) not null check (amount > 0),  -- naira, not kobo
    currency    char(3)        not null default 'NGN',
    status      text           not null default 'pending'
                               check (status in ('pending', 'success', 'failed')),
    created_at  timestamptz    not null default now(),
    updated_at  timestamptz    not null default now()
);

-- Money actually added to a customer's wallet.
-- There is deliberately no unique constraint on reference: the demo can
-- credit a deposit twice so Ledgr has a duplicate to catch.
create table if not exists wallet_credits (
    id          bigserial      primary key,
    reference   text           not null,
    email       text           not null,
    amount      numeric(12, 2) not null,                       -- naira, not kobo
    currency    char(3)        not null default 'NGN',
    created_at  timestamptz    not null default now()
);

create index if not exists wallet_credits_reference_idx on wallet_credits (reference);

-- Read-only role for Ledgr. It can only SELECT, and only from these tables.
do $$
begin
    if not exists (select 1 from pg_roles where rolname = 'ledgr_ro') then
        create role ledgr_ro login;
    end if;
end
$$;

alter role ledgr_ro password :'ro_password';
alter role ledgr_ro set default_transaction_read_only = on;

grant connect on database ledgr_demo to ledgr_ro;
grant usage on schema public to ledgr_ro;
grant select on deposits, wallet_credits to ledgr_ro;
