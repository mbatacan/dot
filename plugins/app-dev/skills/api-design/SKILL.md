---
name: api-design
description: >-
  Design or review an HTTP API (FastAPI by default) — resources and verbs, Pydantic models, status
  codes, error format, pagination, idempotency, auth, and OpenAPI quality so the generated
  TypeScript client is good. Usage: /api-design <path-or-description>
---

Design or review the API for: $ARGUMENTS

No argument: review the API in the current repo. If it has none, ask what the API must do.

Examples:
- `/api-design`
- `/api-design services/scoring/`
- `/api-design endpoint the web app calls to fetch a customer's churn score`

The argument is a path to an existing service (review) or a description of what the API must do (design). For a design, make a concrete choice on each checklist item rather than listing options.

## Step 1: Understand the consumers

Who calls this: the Next.js app, another service, a notebook? What does each need? An API shaped around one real consumer beats a generic one. If the answer is unknown, ask.

## Step 2: Work through the checklist

`references/checklist.md` covers resources and verbs, request/response models, status codes, errors, pagination, idempotency, auth, versioning, and the OpenAPI-to-TypeScript contract. For a review, check each item against the actual routes and report findings with file:line.

## Step 3: Check the contract end to end

The default stack generates the TypeScript client from FastAPI's OpenAPI spec. Confirm that every route has an `operation_id`, a response model, and documented error responses, because these decide the quality of the generated client. Confirm CI regenerates the client and fails if the committed copy is stale.

## Step 4: Report

For a review: a findings table (wrong behavior or breaking-change risk first, then consistency, then style). For a design: the route table (method, path, request, response, errors), the error format, and the auth model. Do not write the implementation unless asked.
