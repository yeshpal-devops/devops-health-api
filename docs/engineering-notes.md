# Containerized Health API — engineering design

![Reference architecture](engineering-architecture.svg)

## Design and scope

Flask exposes service metadata and UTC health status; Dockerfile builds a non-root Gunicorn runtime.

## Security boundaries

The proposed CI executes tests, builds the image, scans high/critical findings and checks Compose-hosted health locally.

No production endpoint, real customers, or cloud credentials are configured.

## Verification and failure behavior

A scan failure blocks CI; inspect the findings and update the affected dependencies or base image.

Review the README and CI results for reproducible commands. Do not present a passing static or mock test as evidence of production deployment or live control effectiveness.

## Production evolution

Add authenticated service endpoints, metrics, ACR, workload identity, signed provenance and approved CD before production.
