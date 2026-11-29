# ADR 0001: Modular Monolith as Initial Architecture

- Status: Accepted
- Date: 2026-11-29
- Decision owners: Product / Engineering

## Context
The product is a multi-tenant AI operations platform for SMEs. Initial team size and capital are constrained. The first modules (office automation, knowledge, customer service, workflow, CRM and document processing) share identity, tenant, document, knowledge, policy, audit and AI execution capabilities.

## Decision
Start with a modular monolith: one FastAPI deployment, explicit domain modules, one PostgreSQL cluster, and separate frontend deployment. Isolate background workers and external adapters when operational needs justify them, without prematurely splitting business modules into microservices.

## Alternatives considered
- Independent product applications: duplicated identity, permissions, billing and integrations.
- Microservices from day one: greater deployment, observability, networking and distributed consistency overhead.
- Serverless functions for every use case: weaker fit for long-running workflows and consistent transactional authorization.

## Consequences
Positive:
- Lower operational cost and shorter path to a working pilot.
- Shared domain model and transaction boundaries.
- Easier reuse of AI Harness security controls across products.

Trade-offs:
- Requires strict module boundaries and dependency rules.
- Scaling individual workloads is less independent at the beginning.
- Database ownership and RLS discipline are critical.

## Guardrails
- Keep modules internally cohesive and expose application-service interfaces.
- Add ADR before extracting a service.
- Do not allow an LLM to bypass modules or access the database directly.
- Separate API runtime and migration credentials.
- Introduce worker processes only for bounded background execution.
