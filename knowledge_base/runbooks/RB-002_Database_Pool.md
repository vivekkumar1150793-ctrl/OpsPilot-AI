# RB-002 - Database Connection Pool Recovery

Service: ORDER_MANAGEMENT
Keywords: DB_POOL_TIMEOUT, database, SQL,
connection exhaustion, connection pool

Symptoms:
- Database connection timeout errors.
- Active connections reach configured limits.
- Order processing failures.

Investigation:
1. Review connection pool utilisation.
2. Check database response times.
3. Investigate long-running SQL transactions.
4. Review connection leaks and application changes.

Remediation:
1. Identify the underlying cause of exhaustion.
2. Coordinate with database and application teams.
3. Release abandoned connections where safe.
4. Restart affected components only after approval.

Validation:
- Confirm connections return to normal.
- Verify successful order processing.
- Monitor timeout and error rates.

Prevention:
Connection lifecycle monitoring, leak detection
and capacity testing.
