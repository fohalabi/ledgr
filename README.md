# Ledgr

**Payment integrity monitoring for developers.**

Ledgr checks that every successful payment produced the right result in your application. It compares your payment provider's records with your own database and alerts you when they disagree: a payment that was never credited, an amount that doesn't match, or a deposit credited twice.

> **Status:** Early development. Ledgr is not yet ready for production use. Interfaces and configuration may change.

---

## Why Ledgr

A webhook can be delivered with `HTTP 200` and the payment still never reaches your database. A job can fail after the request is acknowledged, a deploy can break a handler, or a timeout can cut processing short. In those cases the payment provider shows success, your application shows nothing, and you usually find out when a customer complains.

Webhook dashboards tell you whether a notification was **delivered**. Ledgr tells you whether the payment was **fulfilled**.

## How it works

```
Payment provider ──┐
                   ├──▶ Rules engine ──▶ Incidents ──▶ Alerts and reports
Your database ─────┘
```

1. Ledgr fetches recent successful transactions from your payment provider.
2. For each one, it runs the rules you define against your database.
3. Anything that doesn't match becomes an incident with the evidence attached.
4. You get an alert when an incident opens, and another when it clears.

Ledgr sits beside your application. You don't change your payment integration to use it.

## Principles

- **Read-only.** Ledgr never initiates payments, issues refunds or writes to your database.
- **Least privilege.** It uses a restricted provider key and a read-only database role.
- **Self-hosted.** Your payment and customer data stays on your infrastructure.
- **Evidence first.** Every incident shows what the provider says, what your database says and how long they've disagreed.

## Features

| Feature | Status |
| --- | --- |
| Paystack connector | Planned |
| PostgreSQL connector | Planned |
| Rules: missing fulfilment, amount or currency mismatch, duplicate credit | Planned |
| `ledgr check` for one-off and CI runs | Planned |
| `ledgr watch` for continuous monitoring | Planned |
| Incident tracking with open and resolved states | Planned |
| Alerts: Slack, email, generic webhook | Planned |
| Reports: terminal, JSON, HTML | Planned |
| Docker image and demo application | Planned |

## Payment states

Each successful payment moves through these states while Ledgr waits for your application to record it. Both time limits are configurable.

| Provider | Your database | Time since payment | Ledgr state |
| --- | --- | --- | --- |
| Success | Paid | Any | OK |
| Success | Missing or pending | Under 5 minutes | Processing |
| Success | Missing or pending | 5 to 15 minutes | Delayed (warning) |
| Success | Missing or pending | Over 15 minutes | Missing (critical) |
| Pending or failed | Anything | Any | Ignored |

States are kept in Ledgr's own store. Ledgr does not change your data.

## Quick start

> Coming soon. The commands below show the intended workflow.

```bash
# Install
pipx install git+https://github.com/fohalabi/ledgr.git

# Create a starter configuration
ledgr init

# Run a single check
ledgr check

# Monitor continuously
ledgr watch
```

## Configuration

Ledgr reads a single YAML file. Secrets are read from environment variables. Each rule is a SQL query that receives the payment reference and returns matching rows from your database.

```yaml
provider:
  paystack:
    key: ${PAYSTACK_RESTRICTED_KEY}   # transactions:read only
    lookback: 24h

database:
  url: ${LEDGR_DATABASE_URL}          # read-only role

timing:
  delayed_after: 5m
  missing_after: 15m

rules:
  - name: deposit-credited
    type: missing
    sql: select amount, currency from wallet_credits where reference = :reference

  - name: deposit-amount
    type: mismatch
    sql: select amount, currency from wallet_credits where reference = :reference

  - name: deposit-once
    type: duplicate
    sql: select id from wallet_credits where reference = :reference

alerts:
  slack: ${SLACK_WEBHOOK_URL}
```

## Exit codes

`ledgr check` is designed to run in scripts and CI pipelines.

| Code | Meaning |
| --- | --- |
| 0 | No incidents |
| 1 | One or more incidents found |
| 2 | Configuration or connection error |

## Security

- Use a restricted provider key scoped to reading transactions.
- Connect with a database role that has `SELECT` access only to the tables your rules need.
- Keep secrets in environment variables, not in the configuration file.

If you find a security issue, please open a private security advisory on GitHub rather than a public issue.

## Roadmap

- Additional providers, starting with Flutterwave
- MySQL support
- WooCommerce preset
- Web dashboard
- More alert channels

## Contributing

Ledgr is in early development. Issues and suggestions are welcome; please open an issue to discuss a change before sending a pull request.

## License

MIT
