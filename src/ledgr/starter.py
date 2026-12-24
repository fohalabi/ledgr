"""The starter configuration written by `ledgr init`.

The template is valid once its environment variables are set, so a new
user can run `ledgr init`, export three variables and start checking.
"""

STARTER_CONFIG = """\
# Ledgr configuration
#
# Secrets are never written here. Each ${VAR} is read from the environment
# when Ledgr starts, and Ledgr stops with an error if one is missing.

provider:
  paystack:
    # A restricted key with the transactions:read scope only.
    # Create one in the Paystack dashboard under Settings > API Keys.
    key: ${PAYSTACK_RESTRICTED_KEY}

    # How far back to look for successful transactions on each run.
    lookback: 24h

database:
  # Connection string for a read-only role, e.g.
  # postgresql://ledgr_ro:password@localhost:5432/app
  url: ${LEDGR_DATABASE_URL}

timing:
  # A successful payment with no matching record is marked Delayed after
  # this long, and Missing after the second limit. Units: s, m, h, d.
  delayed_after: 5m
  missing_after: 15m

# Each rule is a SQL query run once per successful payment. Use :reference
# for the Paystack transaction reference. Change the table and column
# names to match your own database.
rules:
  # Every successful payment must have a matching record.
  - name: payment-recorded
    type: missing
    sql: select amount, currency from payments where reference = :reference

  # The recorded amount and currency must match Paystack.
  # Return the amount in the main unit (naira, not kobo).
  - name: payment-amount
    type: mismatch
    sql: select amount, currency from payments where reference = :reference

  # A payment must be recorded exactly once.
  - name: payment-once
    type: duplicate
    sql: select id from payments where reference = :reference

alerts:
  # Optional. Leave a channel out to turn it off.
  slack: ${SLACK_WEBHOOK_URL}
"""
