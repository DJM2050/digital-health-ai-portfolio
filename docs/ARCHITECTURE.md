# Architecture and engineering decisions

## Request flow

1. Client submits a question to the authenticated FastAPI endpoint.
2. The retrieval service tokenizes the query and ranks synthetic reference passages.
3. Evidence below the configured threshold is discarded.
4. If no evidence remains, the assistant abstains and directs the user to authoritative national guidance.
5. Otherwise, it returns an extractive, source-attributed response and evidence metadata.

## Components

- API layer: FastAPI routers, request validation and API-key dependency.
- Retrieval layer: lexical fallback for reproducibility. Qdrant is included in Compose as the next vector-store integration point; the current baseline deliberately does not claim production embedding or semantic-search capability.
- Interoperability: read-only FHIR fixture service plus DHIS2/eCHIS adapter boundaries.
- Delivery: Docker image, Compose environment, Kubernetes starter resources and CI test workflow.

## Extension points

Implement a versioned embedding interface and Qdrant collection lifecycle; add a generation provider behind source-grounding and safety policies; introduce FHIR profiles, terminology validation, consent and identity controls; then implement external adapters against approved sandboxes.
