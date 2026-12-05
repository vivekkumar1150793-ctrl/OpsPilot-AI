# RB-004 - OMS Performance Degradation

Service: ORDER_MANAGEMENT
Keywords: latency, performance, slow orders,
processing delay, OMS, CPU, queue

Symptoms:
- Order processing latency exceeds thresholds.
- P95 or P99 latency increases.
- Trading execution quality may be affected.

Investigation:
1. Identify affected clients and services.
2. Compare latency against historical baselines.
3. Review CPU, memory and thread utilisation.
4. Check application queues and database delays.
5. Correlate recent deployments.

Remediation:
1. Identify the performance bottleneck.
2. Coordinate with application engineering.
3. Consider approved rollback or capacity changes.

Validation:
- Verify latency returns to its baseline.
- Monitor error rates and order acceptance.

Prevention:
Performance testing and latency budget monitoring.

Do not assume CPU or network problems without evidence.
