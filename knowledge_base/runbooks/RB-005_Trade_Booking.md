# RB-005 - Trade Booking Failure Recovery

Service: TRADE_BOOKING
Keywords: ACCOUNT_MAPPING_MISSING, trade booking,
reconciliation, account mapping, failed booking

Symptoms:
- Executed trades fail downstream booking.
- Account mapping validation errors.
- Position reconciliation differences.

Investigation:
1. Identify failed trades and affected clients.
2. Check account and reference data mappings.
3. Reconcile executions with booking records.
4. Quantify affected trade notional.

Remediation:
1. Validate and correct approved reference data.
2. Obtain operations and trading approval.
3. Reprocess eligible failed bookings using
   duplicate-safe recovery procedures.

Validation:
- Verify execution and booking reconciliation.
- Confirm no duplicate trades.
- Monitor booking failure rates.

Prevention:
Reference data validation and reconciliation alerts.

Affected trade notional is not equivalent
to realised financial loss.
