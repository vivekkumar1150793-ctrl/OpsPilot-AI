# HIST-001 - Historical FIX Routing Incident

Classification: Synthetic historical incident
Service: FIX_GATEWAY

A previous configuration deployment introduced
an incorrect TargetCompID.

Orders were rejected with TARGET_COMP_ID_MISMATCH
while the underlying FIX session remained connected.

The support team compared routing settings with
the last known good configuration and restored
the approved configuration after human approval.

Controlled test orders confirmed recovery.

Related runbook: RB-001
