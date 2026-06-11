# Written Answers — Questions 2, 3, 4, 7, 9

---

## Q2 — Workflow & Task Data Models (Medium)

### Database Models

**Relational approach (PostgreSQL):**

```sql
-- Workflows table
CREATE TABLE workflows (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    created_by VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Task definitions (the blueprint of a task type)
CREATE TABLE task_definitions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_type VARCHAR(100) NOT NULL UNIQUE, -- 'fetch_data', 'analyze_text', 'send_notification'
    description TEXT,
    required_params JSONB  -- JSON schema of required parameters
);

-- Workflow steps (ordered tasks inside a workflow)
CREATE TABLE workflow_steps (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workflow_id UUID REFERENCES workflows(id) ON DELETE CASCADE,
    task_definition_id UUID REFERENCES task_definitions(id),
    step_order INTEGER NOT NULL,  -- defines execution sequence
    parameters JSONB,             -- user-defined params for this step
    UNIQUE(workflow_id, step_order)
);

-- Workflow executions (runtime instances)
CREATE TABLE workflow_executions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workflow_id UUID REFERENCES workflows(id),
    status VARCHAR(50) DEFAULT 'pending', -- pending, running, completed, failed
    triggered_by VARCHAR(255),
    started_at TIMESTAMP,
    finished_at TIMESTAMP
);

-- Step execution logs
CREATE TABLE step_execution_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    execution_id UUID REFERENCES workflow_executions(id),
    step_id UUID REFERENCES workflow_steps(id),
    status VARCHAR(50),
    output JSONB,
    error_message TEXT,
    started_at TIMESTAMP,
    finished_at TIMESTAMP
);
```

### High-Level Architecture

**Services:**
1. **Workflow Definition Service** — REST API (FastAPI) for CRUD on workflows and steps. Users call POST /workflows to define a workflow and POST /workflows/{id}/steps to add tasks in order.
2. **Trigger Service** — Accepts POST /workflows/{id}/execute. Creates a workflow_execution record and pushes a message to a queue.
3. **Agent Executor Service** — Consumes from the queue. Reads steps in order, calls the appropriate task handler for each step, writes results to step_execution_logs.
4. **Task Handlers** — Individual Python functions/classes (one per task_type) that receive parameters and return output JSON.
5. **Status API** — GET /executions/{id} returns current status and step-level progress.

**Data flow:** User defines workflow → calls trigger → executor picks up job → runs steps sequentially → logs each result → marks execution complete or failed.

---

## Q3 — Rule-Based vs ML for Customer Support Classification (Medium)

### When Rule-Based is Sufficient

A rule-based approach works well when:
- The number of request categories is small and well-defined (e.g., billing, password reset, refund, shipping)
- Keywords and phrases are highly predictable ("I want a refund", "reset my password")
- The team needs full interpretability — every routing decision can be explained
- Development speed matters and there is no labeled training data yet
- Traffic volume is low and edge cases are rare

Example: A simple keyword matcher checking for words like "invoice", "charge", "payment" routes to the billing team. This can be built in a day, requires no training data, and every rule is human-readable.

### When ML is Necessary

ML becomes necessary when:
- Requests are phrased in many unpredictable ways ("I was charged twice" vs "double billing" vs "you took money from me twice")
- There are many overlapping categories that share vocabulary
- Sarcasm, negation, or context matters ("I do NOT want a refund")
- Volume is high enough to collect thousands of labeled examples
- Accuracy needs to improve continuously over time

### Trade-off Comparison

| Factor | Rule-Based | ML Model |
|--------|-----------|----------|
| Development effort | Low — hours to days | High — weeks, needs labeled data |
| Accuracy | Moderate — fails on unseen phrasing | High — generalizes to new phrasing |
| Maintenance | High — manually update rules as language changes | Low — retrain on new data |
| Interpretability | Full — every decision is a readable rule | Low — black-box decisions |
| Cold start | Works immediately | Needs hundreds of labeled examples |

### Recommended Approach

Start with rule-based for the first version. Collect real request data with human-labeled categories. Once you have 500+ labeled examples per category, train a text classification model (e.g., fine-tuned BERT or a simple TF-IDF + logistic regression). Keep rule-based as a fallback for high-confidence exact matches.

---

## Q4 — Monitoring a Deployed Social Media AI Agent (Hard)

### Key Metrics to Track

**Infrastructure Metrics:**
- CPU and memory utilization of the agent process
- Scraping job queue length and processing lag
- API rate limit consumption (Twitter/Instagram limits)
- Database write throughput and query latency
- Network egress volume (scraping bandwidth)

**Agent Performance Metrics:**
- Scrape success rate (successful fetches / total attempts)
- Data extraction accuracy (spot-checked via human review)
- Keyword detection precision and recall (false positive rate)
- Mentions processed per minute
- Duplicate detection rate

**ML/AI Specific Metrics:**
- Sentiment classification confidence score distribution
- Model prediction drift (compare current distribution vs baseline)
- Feature drift — are incoming posts looking different from training data?
- False positive rate on mention detection

### Tools Stack

| Layer | Tool | Purpose |
|-------|------|---------|
| Metrics collection | Prometheus | Scrape and store time-series metrics |
| Visualization | Grafana | Dashboards for all metrics |
| Log aggregation | ELK Stack (Elasticsearch + Logstash + Kibana) | Centralized logs |
| APM | Datadog or New Relic | End-to-end trace visibility |
| Alerting | PagerDuty + Prometheus Alertmanager | On-call incident response |
| Model monitoring | Evidently AI | Data drift and prediction drift |
| Uptime | UptimeRobot | External health checks |

### Alerting Strategy

**Critical alerts (page on-call immediately):**
- Scraping success rate drops below 80% for 5 minutes
- Agent process is unresponsive for 2+ minutes
- Database write failures spike above 1%
- Queue depth exceeds 10,000 unprocessed jobs

**Warning alerts (Slack notification):**
- Memory usage above 85%
- API rate limit at 90% of quota
- Model confidence scores declining over 24 hours
- Scraping latency P95 above 10 seconds

**Weekly reports:**
- Total mentions processed
- Data quality scores
- Model drift summary
- Infrastructure cost breakdown

### Reliability Design

- **Circuit breaker:** If a social platform returns errors repeatedly, pause scraping that platform and alert instead of hammering the API
- **Dead letter queue:** Failed scraping jobs go to a separate queue for manual review
- **Checkpointing:** Store the last successfully processed post ID so the agent resumes from the right place after a crash
- **Canary deployment:** Roll out model updates to 5% of traffic first and compare metrics before full rollout

---

## Q7 — SQL Schema for AI Agent System (Medium)

### DDL Statements

```sql
-- 1. Agents table
CREATE TABLE agents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL UNIQUE,
    current_status VARCHAR(50) NOT NULL DEFAULT 'idle'
        CHECK (current_status IN ('idle', 'running', 'error')),
    configuration JSONB,
    last_updated TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_agents_status ON agents(current_status);


-- 2. Tasks table
CREATE TABLE tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_id UUID NOT NULL REFERENCES agents(id) ON DELETE CASCADE,
    task_type VARCHAR(100) NOT NULL
        CHECK (task_type IN ('data_ingestion', 'model_training', 'report_generation')),
    status VARCHAR(50) NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'in_progress', 'completed', 'failed')),
    parameters JSONB,
    start_time TIMESTAMP,
    end_time TIMESTAMP,
    result JSONB
);

CREATE INDEX idx_tasks_agent_id ON tasks(agent_id);
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_agent_status ON tasks(agent_id, status);


-- 3. Tool definitions table
CREATE TABLE tool_definitions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tool_name VARCHAR(255) NOT NULL UNIQUE,
    description TEXT,
    input_schema JSONB  -- JSON Schema defining expected input parameters
);

CREATE INDEX idx_tools_name ON tool_definitions(tool_name);


-- 4. Agent-Tool mappings (many-to-many)
CREATE TABLE agent_tool_mappings (
    agent_id UUID NOT NULL REFERENCES agents(id) ON DELETE CASCADE,
    tool_id UUID NOT NULL REFERENCES tool_definitions(id) ON DELETE CASCADE,
    granted_at TIMESTAMP DEFAULT NOW(),
    PRIMARY KEY (agent_id, tool_id)
);

CREATE INDEX idx_atm_tool_id ON agent_tool_mappings(tool_id);
```

### Query 1 — All failed tasks for a specific agent

```sql
SELECT
    t.id AS task_id,
    t.task_type,
    t.status,
    t.parameters,
    t.start_time,
    t.end_time,
    t.result
FROM tasks t
JOIN agents a ON t.agent_id = a.id
WHERE a.name = 'MyAgentName'
  AND t.status = 'failed'
ORDER BY t.start_time DESC;
```

### Query 2 — All agents that can use 'ImageRecognizer'

```sql
SELECT
    a.id,
    a.name,
    a.current_status,
    a.last_updated
FROM agents a
JOIN agent_tool_mappings atm ON a.id = atm.agent_id
JOIN tool_definitions td ON atm.tool_id = td.id
WHERE td.tool_name = 'ImageRecognizer'
ORDER BY a.name;
```

---

## Q9 — Intelligent Document Processing (IDP) Agent System Architecture (Hard)

### Overview

The Intelligent Document Processing (IDP) Agent System is designed to automate the extraction, validation, and routing of structured information from heterogeneous document types including PDFs, scanned images, and plain text files. The system applies agentic principles — autonomous decision-making, tool use, and goal-directed behavior — to replace manual document processing workflows.

### High-Level Component Breakdown

**1. API Gateway**
Technology: AWS API Gateway or Kong
Responsibility: Single entry point for all client requests. Handles authentication (JWT/OAuth2), rate limiting, request routing, and SSL termination. Clients submit documents via REST API or webhook. The gateway routes ingestion requests to the Ingestion Service and status queries to the Orchestration Service.

**2. Ingestion Service**
Technology: Python, FastAPI, AWS S3, Apache Kafka
Responsibility: Receives uploaded documents, validates file type and size, stores the raw file in AWS S3, and publishes a document_received event to a Kafka topic. This decouples upload from processing — the client gets an immediate acknowledgment while processing happens asynchronously. Each document is assigned a unique tracking ID.

**3. Agent Orchestration Service**
Technology: Python, FastAPI, PostgreSQL, Kafka consumer
Responsibility: The brain of the system. Consumes document_received events from Kafka. Based on document type and metadata, it decides which extraction agents to invoke, in what order, and with what parameters. It maintains a state machine per document (received → extracting → validating → routing → complete/failed) stored in PostgreSQL. Applies agentic decision-making — if extraction confidence is low, it can retry with a different model or escalate to human review.

**4. Extraction Agents**
Technology: Python, Tesseract OCR, spaCy, Hugging Face Transformers, AWS Textract
Responsibility: Specialized agents for different document types. The OCR Agent (Tesseract/AWS Textract) converts scanned images and PDFs to machine-readable text. The NLP Agent (spaCy + custom NER models) extracts named entities such as dates, amounts, names, and addresses. The Layout Agent (LayoutLM from Hugging Face) understands document structure — tables, form fields, invoice line items. Each agent returns structured JSON with extracted fields and confidence scores.

**5. Validation Agents**
Technology: Python, PostgreSQL, external REST APIs
Responsibility: Verify extracted data against business rules and external sources. Rules Engine checks formats (date formats, tax ID patterns, currency ranges). External Validator calls third-party APIs (e.g., company registration databases, bank routing validators). Consistency Checker cross-references extracted fields against each other (e.g., invoice total must equal sum of line items). Returns a validation_result with pass/fail per field and overall document confidence score.

**6. Routing Service**
Technology: Python, Kafka, REST clients
Responsibility: Based on the orchestrator's decision, routes the processed document payload to the correct downstream system — ERP via REST API, human review queue via a case management system, or an audit archive in S3. Publishes a document_processed event to Kafka for downstream consumers.

**7. Human Review Interface**
Technology: React frontend, FastAPI backend
Responsibility: Web UI where human reviewers see documents with low confidence scores. Reviewers can correct extracted fields and approve or reject documents. Corrections feed back into the training pipeline to improve model accuracy over time.

### Data Flow

```
Client uploads document
    → API Gateway (auth + rate limit)
    → Ingestion Service (store in S3, publish to Kafka)
    → Orchestration Service (consume event, plan agent pipeline)
    → Extraction Agents (OCR → NLP → Layout, parallel where possible)
    → Validation Agents (rules + external checks)
    → Routing Service (ERP / human queue / archive)
    → Downstream systems or human reviewers
```

### Scalability, Reliability & Security

**Scalability:** Each service is independently containerized with Docker and deployed on Kubernetes. Extraction agents are the most compute-intensive and scale horizontally — Kubernetes HPA adds more pods during peak load. Kafka decouples all services, allowing each to scale independently. AWS S3 and PostgreSQL handle storage scaling transparently.

**Reliability:** Kafka provides durable message storage — if an extraction agent crashes, the message is reprocessed. PostgreSQL stores document state so the orchestrator can resume from the last successful step. Dead letter queues capture permanently failed documents for investigation. Circuit breakers prevent cascading failures if an external validation API goes down.

**Security:** All documents are encrypted at rest in S3 (AES-256) and in transit (TLS 1.3). IAM roles restrict each service to only the AWS resources it needs. PII fields in PostgreSQL are encrypted at the column level. Audit logs record every access to sensitive documents. API Gateway enforces OAuth2 scopes so clients can only access their own documents.

### Agentic Principles Applied

**Autonomy:** The Orchestration Service autonomously decides the processing pipeline for each document without human input — choosing which extraction agents to run, whether to retry, and whether confidence is high enough to auto-approve or route to human review.

**Decision-making:** The orchestrator acts as a goal-directed agent. Its goal is to produce a validated, structured output for every document. It reasons over confidence scores, validation results, and business rules to determine the next action at each step.

**Tool use:** Extraction agents use tools — Tesseract for OCR, spaCy for NER, LayoutLM for structure understanding, external APIs for validation. The orchestrator selects and invokes the right tool for the right document type, exactly as an LLM agent would select tools from a tool registry.