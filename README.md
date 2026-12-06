
# OpsPilot AI

### Agentic AI Production Intelligence Platform for Electronic Trading

OpsPilot AI is an AI-powered incident investigation and
controlled recovery platform designed for electronic
trading, capital markets and financial technology environments.

It demonstrates how Agentic AI, Retrieval-Augmented
Generation (RAG), operational diagnostics and deterministic
automation can accelerate production incident investigations
while maintaining human oversight.


## Application Showcase

OpsPilot AI provides an integrated operations command centre
for synthetic electronic trading incident investigation,
knowledge retrieval and controlled recovery.

### 1. Operations Command Centre

Real-time visualisation of the simulated trading dataset,
order distributions, failure metrics and incident activity.

![Operations Overview](screenshots/01_operations_overview.png)

### 2. Incident Management

Automated identification and classification of five
synthetic production incident scenarios.

![Incident Management](screenshots/02_incident_management.png)

### 3. Trading Analytics

FIX session connectivity, order processing latency
and client-specific trading diagnostics.

![Trading Analytics](screenshots/03_trading_analytics.png)

### 4. Autonomous AI Investigation

Agentic AI-driven diagnostics with evidence-based RCA,
business impact analysis and recovery recommendations.

![AI Investigation](screenshots/04_ai_investigation.png)

### 5. RAG Knowledge Retrieval

Semantic retrieval of operational runbooks and
historical incidents to support investigation and recovery.

![RAG Knowledge Retrieval](screenshots/05_rag_knowledge.png)

### 6. Human-Approved Controlled Recovery

Deterministic recovery simulation with explicit human
approval, before-and-after state comparison and validation.

![Controlled Recovery](screenshots/06_controlled_recovery.png)

### 7. Persistent Investigation History

Historical investigation reports, execution timestamps
and human approval records.

![Investigation History](screenshots/07_investigation_history.png)

### 8. Operational Audit Trail

Timestamped diagnostic evidence, human review decisions
and simulated recovery execution records.

![Audit Trail](screenshots/08_audit_trail.png)

All screenshots represent the synthetic demonstration
environment. No live production changes are executed.

### 9. LLM Cost Observability

Token-level cost estimation for each AI investigation,
supporting operational cost transparency and AI
workload budgeting.

![LLM Cost Observability](screenshots/09_llm_cost_observability.png)
---

## Business Problem

Production support engineers in electronic trading
environments frequently investigate incidents across
multiple disconnected systems, including application
logs, databases, monitoring platforms, FIX sessions,
historical incidents and operational runbooks.

This creates operational challenges:

- Time-consuming manual diagnostics
- Delayed root cause identification
- Fragmented operational knowledge
- Inconsistent investigation procedures
- Dependency on individual engineers
- Operational risk during incident recovery

OpsPilot AI consolidates these activities into an
intelligent incident investigation workflow.

## Key Features

- Synthetic electronic trading environment
- Automated incident detection
- Autonomous AI diagnostic tool calling
- Read-only SQL diagnostics
- Structured application log analysis
- FIX session investigation
- Incident-specific tool permissions
- Application-level AI guardrails
- RAG-based semantic knowledge retrieval
- Evidence-backed root cause analysis
- Historical incident correlation
- Runbook-grounded recovery recommendations
- Interactive Streamlit operations dashboard
- Persistent investigation history
- Human-in-the-loop approval
- Controlled recovery simulation
- Post-recovery simulation validation
- Persistent diagnostic and recovery audit records
- API cost observability

## Architecture

```mermaid
flowchart TD
    A[Synthetic Trading Environment] --> B[Orders and Trades Database]
    A --> C[Application Logs]
    B --> D[Incident Detection]
    D --> E[Incident Scope and Guardrails]
    E --> F[Agentic AI Investigator]
    F <--> G[Read-Only SQL Tools]
    F <--> H[Log Analysis Tools]
    F <--> I[RAG Knowledge Retrieval]
    J[Runbooks and Historical Incidents] --> I
    C --> H
    B --> G
    F --> K[Evidence-Based RCA]
    K --> L[Human Review and Approval]
    L --> M[Controlled Recovery Simulation]
    M --> N[Simulation Validation]
    F --> O[Persistent Audit Store]
    L --> O
    M --> O
    N --> O
    P[Streamlit Dashboard] --> F
    O --> P
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming | Python |
| AI Orchestration | OpenAI Responses API |
| LLM | GPT-4.1 mini |
| Embeddings | text-embedding-3-small |
| Knowledge Retrieval | NumPy, Cosine Similarity |
| Database | SQLite |
| Analytics | Pandas |
| Dashboard | Streamlit |
| Visualisation | Plotly |
| Testing | Python assertions, Pytest |
| Deployment Configuration | Docker, Docker Compose |
| Version Control | Git |

## Supported Incident Scenarios

| Incident | Failure Scenario | Synthetic Impact |
|---|---|---|
| INC-001 | FIX routing configuration mismatch | 738 rejected orders |
| INC-002 | Database connection pool exhaustion | 184 failed orders |
| INC-003 | FIX session disconnection | 990 rejected orders |
| INC-004 | OMS processing latency degradation | 308 high-latency orders |
| INC-005 | Trade booking account mapping failure | 265 failed bookings |

## Project Evaluation

Results observed during local development:

| Metric | Result |
|---|---|
| Synthetic trading orders | 10,000 |
| Completed AI investigations | 5/5 |
| Average investigation duration | Approximately 20 seconds |
| Relevant knowledge documents retrieved | 10/10 across five controlled queries |
| Knowledge base documents | 10 |
| Embedding dimensions | 1,536 |
| Recovery validation tests | 12/12 passed |
| Browser recovery validation | 2/2 checks passed |

These results represent controlled synthetic tests,
not production performance benchmarks.

Completed investigations do not imply that every
AI-generated statement is correct.

Evaluation identified metric interpretation,
timestamp consistency and unsupported currency
assumptions as areas requiring further improvement.

## AI Safety and Operational Guardrails

The platform separates AI investigation from
operational execution.

Implemented controls include:

- Read-only diagnostic database access
- Incident-specific tool permissions
- Affected client isolation
- Controlled diagnostic function execution
- Restricted investigation scope
- Evidence references in generated reports
- Explicit metric definitions
- Human approval before recovery simulation
- Explicit simulation confirmation
- Duplicate recovery prevention
- Persistent diagnostic and recovery records

The AI does not execute arbitrary SQL statements,
shell commands or production infrastructure changes.

Historical knowledge is treated as procedural guidance,
not proof of the current incident root cause.

## Installation

Python 3.13 is used in the development environment.

Clone this repository or download the source code.

Create a virtual environment:

```powershell
python -m venv .venv
```

Install dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Create the environment configuration:

```powershell
Copy-Item .env.example .env
```

Add your own OpenAI API key to the local .env file.

Never commit API credentials to version control.

## Initialise Synthetic Trading Data

```powershell
.\.venv\Scripts\python.exe simulator.py
.\.venv\Scripts\python.exe detector.py
```

Warning: rerunning the simulator resets the
synthetic trading dataset.

## Initialise Knowledge Base

```powershell
.\.venv\Scripts\python.exe build_knowledge_base.py
```

Build the semantic vector index:

```powershell
.\.venv\Scripts\python.exe -c "from tools.rag_tools import build_index; build_index()"
```

Embedding generation requires OpenAI API credits.

## Launch the Application

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address localhost
```

Open:

http://localhost:8501

## Application Modules

### Operations Overview

Trading volumes, order status, incident metrics,
rejection reasons and investigation activity.

### Incident Management

Incident severity, affected services,
business impact and investigation history.

### Trading Analytics

FIX session status, order records and
order processing latency metrics.

### AI Investigation

Autonomous diagnostics, retrieved operational
knowledge, evidence-based RCA and human review.

### Investigation History

Persistent reports, diagnostic evidence,
approval records and recovery history.

### Knowledge Library

Synthetic operational runbooks and
historical incident documentation.

## Testing

Local diagnostic and recovery tests:

```powershell
.\.venv\Scripts\python.exe test_tools.py
.\.venv\Scripts\python.exe test_scope.py
.\.venv\Scripts\python.exe test_recovery.py
```

These tests require no additional OpenAI API calls.

AI integration tests:

```powershell
.\.venv\Scripts\python.exe test_rag.py
.\.venv\Scripts\python.exe test_agent.py INC-001
```

AI integration tests incur OpenAI API usage charges.

## Docker Deployment

Docker configuration is included for portability.

For a fresh deployment, create a valid .env file
before running the following commands.

```bash
docker compose build
docker compose run --rm opspilot python simulator.py
docker compose run --rm opspilot python detector.py
docker compose run --rm opspilot python build_knowledge_base.py
docker compose run --rm opspilot python -c "from tools.rag_tools import build_index; build_index()"
docker compose up -d
```

Open http://localhost:8501

To stop the application:

```bash
docker compose down
```

Docker deployment has not yet been validated
in the local development environment.

## Potential Enterprise Integrations

The modular diagnostic architecture could be extended
to integrate with:

- Splunk
- Grafana and Prometheus
- New Relic
- PagerDuty
- ServiceNow
- Jira
- Confluence
- SQL Server and Oracle
- FIX monitoring platforms
- Kafka and enterprise middleware
- Internal operational automation APIs

In HFT environments, the AI investigation platform
should operate outside the latency-critical
trading execution path.

Trading and risk systems must remain independent
of LLM availability.

These enterprise integrations are proposed
extensions, not currently implemented features.

## Project Limitations

- All trading data and knowledge documents are synthetic.
- Incident detection operates on historical simulated data.
- AI-generated reports require human verification.
- Metric-context improvements require regression testing.
- Recovery uses predefined simulation fixtures.
- Recovery validation does not demonstrate live service restoration.
- Original historical trading records remain unchanged.
- Reviewer identities are not authenticated.
- Audit records are persistent but not tamper-proof.
- Docker deployment remains untested.

The application is an educational engineering
prototype, not a production trading system.

## Future Enhancements

- Automated AI response evaluation
- Structured RCA output validation
- Enterprise observability integrations
- Role-based access control
- Authenticated approval workflows
- Tamper-resistant audit logging
- Live incident event ingestion
- Model Context Protocol integration
- Production-like fault injection
- Continuous operational knowledge indexing

## Author

Vivek Kumar

Production Support Lead | Banking & Capital Markets |
Electronic Trading | AI-Enabled IT Operations

Professional interests:

- Agentic AI
- Production Engineering
- Electronic Trading Systems
- Site Reliability Engineering
- Operational Automation
- Incident and Problem Management

## Disclaimer

This project was independently developed using
synthetic data for educational and professional
portfolio purposes.

It contains no proprietary employer code,
client information or confidential trading data.
