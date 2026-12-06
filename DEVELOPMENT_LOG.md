
# OpsPilot AI - Engineering Development Log

Author: Vivek Kumar
Development period: November - December 2026
Development approach: AI-assisted software engineering

## 1. Project Objective

Build an Agentic AI-powered incident investigation
and controlled recovery platform for electronic
trading environments.

The objective is to demonstrate practical applications
of AI in production engineering, incident management,
capital markets and HFT operations.

## 2. Synthetic Trading Environment

Created a Python-based simulator generating:

- 10,000 synthetic trading orders
- Five synthetic trading clients
- FIX session records
- Order and execution records
- Structured application logs
- Five production incident scenarios

SQLite was selected to simplify local development
and eliminate external database dependencies.

## 3. Incident Detection

Implemented deterministic threshold-based detection
for five operational failure scenarios.

Incident detection was deliberately separated from
LLM-based investigation to maintain predictable
monitoring behaviour.

## 4. Agentic AI Investigation

Integrated the OpenAI Responses API with controlled
Python diagnostic functions.

The investigation agent independently selects tools,
analyses results and determines subsequent diagnostic
steps before generating an RCA report.

## 5. Engineering Challenge: Incident Isolation

During initial testing, the AI combined evidence
from two independent FIX-related incidents.

Prompt improvements alone did not fully resolve
the issue.

Implemented application-level controls:

- Incident-specific tool permissions
- Affected client discovery
- Scoped SQL diagnostic results
- Client and service-based log filtering
- Mandatory configuration change diagnostics

This demonstrated the importance of enforcing
operational constraints outside the LLM.

## 6. Engineering Challenge: Log Search Reliability

Initial log searches failed because of inconsistent
service naming and overly restrictive search terms.

Implemented service-name normalization and
diagnostic hints.

During a database incident investigation, the AI
independently broadened an unsuccessful log search
and successfully retrieved connection pool
exhaustion evidence.

## 7. Retrieval-Augmented Generation

Created a synthetic knowledge base containing:

- Five operational runbooks
- Five historical incident documents

Implemented semantic retrieval using:

- OpenAI text embeddings
- 1,536-dimensional vectors
- NumPy vector storage
- Cosine similarity
- Document metadata and index version checks

All five controlled retrieval queries returned
the expected runbook and historical incident
within the top two results.

## 8. Engineering Challenge: Metric Interpretation

Multi-incident testing identified inaccuracies
in some AI-generated reports:

- Confusion between affected order counts
  and latency measurements.
- Unsupported currency assumptions.
- Inconsistent incident timeline interpretation.

Introduced deterministic metric definitions
and incident-specific contextual instructions.

Further AI regression testing is required
to verify these improvements.

## 9. Operations Dashboard

Developed an interactive Streamlit dashboard
providing:

- Operations overview
- Incident management
- Trading analytics
- Autonomous AI investigation
- Persistent investigation history
- Operational knowledge library

Integrated diagnostic evidence, retrieved
knowledge, RCA reports and audit records.

## 10. Human-in-the-Loop Governance

Implemented persistent approval and rejection
workflows.

Recovery simulation requires:

- Completed investigation
- Recorded human approval
- Explicit execution confirmation
- Predefined recovery scenario

Duplicate execution is blocked.

The LLM cannot directly execute remediation.

## 11. Controlled Recovery Simulation

Implemented deterministic recovery scenarios
for all five incident types.

Historical trading records remain unchanged.

Predefined before-and-after simulation states
are validated and persisted with recovery
audit records.

These checks demonstrate simulation behaviour,
not actual production service restoration.

## 12. Evaluation Results

| Metric | Result |
|---|---|
| Synthetic orders | 10,000 |
| Completed investigations | 5/5 |
| Average investigation duration | Approximately 20 seconds |
| Relevant RAG documents retrieved | 10/10 |
| Recovery tests passed | 12/12 |
| Browser recovery checks | 2/2 |

Results are based on controlled synthetic tests,
not live production benchmarks.

## 13. Key Engineering Lessons

- Prompt engineering alone is insufficient
  for critical operational controls.
- Diagnostic tools must enforce access restrictions.
- Historical incidents provide guidance,
  not proof of current root causes.
- AI-generated metrics require validation.
- Human approval must be separated from execution.
- Recovery actions should be deterministic.
- Original incident evidence must be preserved.
- AI investigation must operate outside the
  latency-sensitive trading execution path.

## 14. Current Limitations

- Synthetic trading environment only.
- AI-generated reports require human verification.
- Metric accuracy regression testing is outstanding.
- Recovery validation uses predefined fixtures.
- Reviewer identities are not authenticated.
- Audit storage is not tamper-proof.
- Docker configuration is provided but untested.
- No live enterprise system integrations.

## 15. Future Development

- API cost observability
- Automated RCA accuracy evaluation
- Structured output validation
- Splunk and Grafana integrations
- ServiceNow and Confluence integrations
- Authenticated approval workflows
- Role-based access control
- MCP integration
- Production-like fault injection
- Tamper-resistant audit logging
