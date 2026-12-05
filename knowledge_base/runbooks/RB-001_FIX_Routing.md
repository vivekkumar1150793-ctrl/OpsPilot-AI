# RB-001 - FIX Routing Configuration Recovery

Service: FIX_GATEWAY
Keywords: FIX, TargetCompID, routing, order rejection,
TARGET_COMP_ID_MISMATCH, configuration change

Symptoms:
- Abnormal order rejections.
- Expected and configured routing targets differ.
- FIX session may still be connected.

Investigation:
1. Identify affected clients and rejection codes.
2. Compare expected and configured TargetCompID.
3. Review recent configuration changes.
4. Validate exchange session connectivity.

Remediation:
1. Obtain approval from trading and production support.
2. Compare against the last known good configuration.
3. Restore the approved routing target.
4. Reload the configuration using the approved procedure.

Validation:
- Submit controlled synthetic test orders.
- Confirm correct routing and order acceptance.
- Monitor rejection rates.
- Do not blindly replay rejected orders.

Prevention:
Automated configuration validation and
post-deployment smoke testing.
