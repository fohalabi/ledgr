# Demo wallet

A small wallet app used to show and test Ledgr. Customers deposit money
through Paystack (test mode) and the app credits their wallet. Switches
make the app fail in the ways Ledgr is built to catch.

> Work in progress. Only the database setup exists so far.

## Database setup

Requires PostgreSQL 13 or later.

```bash
createdb ledgr_demo
psql -d ledgr_demo -v ro_password='choose-a-password' -f schema.sql
```

This creates:

| Object | Purpose |
| --- | --- |
| `deposits` | Deposits started with Paystack, one per reference |
| `wallet_credits` | Money added to wallets; duplicates are allowed on purpose |
| `ledgr_ro` | Login role that can only read the two tables above |

Connection string for Ledgr:

```
postgresql://ledgr_ro:choose-a-password@localhost:5432/ledgr_demo
```
