# ADR-006: Asynchronous Ingestion & Task Queue Architecture

- **Status:** Accepted
- **Date:** 2026-11-07
- **Owner:** Principal Data Engineer & SRE Lead
- **Related prompt/requirement:** V2-P06, REQ-F-017, REQ-F-018, REQ-F-019
- **Reviewers:** Backend Lead, MLOps Lead

---

## 1. Context
Laboratory report files (CSVs up to 500 rows, unstructured PDFs, HL7 messages) cannot be processed synchronously within HTTP request cycles without risking request timeouts and UI freezes. We require an asynchronous task execution queue.

---

## 2. Decision Drivers
- **Throughput & Latency:** Ingestion parsing must begin within $<500\text{ ms}$ of upload.
- **Atomic Rollback Support:** Ability to track batch job status, stage rows, isolate quarantined outliers, and execute cascading rollbacks.
- **Operational Footprint:** Minimal infrastructure complexity; avoid managing heavy distributed message brokers.

---

## 3. Options Considered
1. **Option A: Apache Kafka:** Distributed event streaming platform.
   - *Rejected:* Extreme operational complexity (Zookeeper/KRaft, partition management); massive resource footprint for low-to-moderate outpatient batch volume.
2. **Option B: Cloud-Native Managed Queues (AWS SQS / Azure Service Bus):**
   - *Considered:* Low maintenance, but introduces proprietary cloud lock-in and complicates local developer reproducibility.
3. **Option C: Redis-Backed Task Queue (Celery / ARQ with Redis 7.2):**
   - *Accepted:* Lightweight, high-throughput in-memory broker; dual-purposed for timeline caching and session blocklisting; reproducible locally via Docker.

---

## 4. Decision
We select **Option C: Redis 7.2 with ARQ / Celery** as the asynchronous task execution backbone. Ingestion uploads enqueue a task with file metadata; background worker containers process rows against canonical schemas and physiological bounds, updating `ingestion_batches` status in real time.

---

## 5. Consequences
- **Positive:** Low latency; shared Redis infrastructure with caching layer; simple monitoring via Flower or Redis CLI.
- **Negative:** Requires Redis persistence (AOF enabled) to prevent task loss during unexpected container restarts.
- **Reversibility:** High. Queue interfaces follow standard worker adapters; can switch to AWS SQS if scale exceeds 10,000 tasks/min.

---

## 6. Validation
Batch ingestion pipeline tests validated in `tests/test_data_engineering/test_transformation_pipeline.py`.
