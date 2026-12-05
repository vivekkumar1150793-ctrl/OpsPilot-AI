# RB-003 - FIX Session Connectivity Recovery

Service: FIX_GATEWAY
Keywords: FIX_SESSION_DISCONNECTED, heartbeat,
FIX session, connectivity, sequence number

Symptoms:
- FIX session disconnected.
- Heartbeat timeout.
- Orders rejected due to unavailable session.

Investigation:
1. Identify the affected FIX session.
2. Review heartbeat and disconnect logs.
3. Check network and exchange availability.
4. Review FIX sequence number state.

Remediation:
1. Confirm exchange connectivity.
2. Coordinate recovery with trading support.
3. Reconnect the session using approved procedures.
4. Reconcile sequence numbers and outstanding orders.

Validation:
- Confirm successful FIX logon.
- Verify heartbeat exchange.
- Reconcile outstanding order states.

Prevention:
Heartbeat monitoring and tested session recovery.

Never reset sequence numbers or replay orders
without appropriate reconciliation and approval.
