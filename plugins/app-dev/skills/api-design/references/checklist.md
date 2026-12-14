# API design checklist

## Resources and verbs
- [ ] Nouns for resources (`/orders/{id}`), verbs only via HTTP methods. Actions that are not CRUD get an explicit sub-resource (`POST /orders/{id}/cancel`).
- [ ] `GET` is safe and cacheable; `PUT` replaces; `PATCH` partially updates; `DELETE` is idempotent.
- [ ] Plural collection names, consistent casing (pick snake_case or camelCase for JSON and keep it).
- [ ] Nested routes only one level deep; otherwise use filters.

## Models (Pydantic)
- [ ] Separate request and response models (no returning the ORM row or accepting server-owned fields like `id`, `created_at`).
- [ ] Every field typed and constrained (`Field(ge=..., max_length=...)`, enums, `EmailStr`).
- [ ] Never expose internal fields (password hashes, internal ids, tokens).
- [ ] Timestamps are UTC ISO 8601; money is an integer minor unit or a decimal string, never a float.

## Status codes and errors
- [ ] 200/201/204 for success (201 with a `Location` header on create), 400 malformed, 401 unauthenticated, 403 unauthorized, 404 missing, 409 conflict, 422 validation, 429 rate limited.
- [ ] One error shape everywhere (e.g. `{"type", "title", "detail", "errors": [...]}`), with a stable machine-readable code the client can switch on.
- [ ] No stack traces or SQL in error bodies. Log them server-side with a request id and return the id.

## Collections
- [ ] Every list endpoint is paginated by default with a max page size. Prefer cursor pagination for large or changing data; offset only for small stable sets.
- [ ] Filtering and sorting use explicit allowlisted fields.
- [ ] The response states how to get the next page.

## Idempotency and concurrency
- [ ] Retried `POST`s that create or charge accept an `Idempotency-Key` and return the original result on repeat.
- [ ] Concurrent updates are detected (`ETag`/`If-Match` or a version field), not last-write-wins by accident.

## Auth
- [ ] Authentication on every route by default (opt out explicitly for public routes).
- [ ] Authorization checked per resource, not just per route (user A cannot read user B's order by guessing an id).
- [ ] Tokens validated on the server; CORS allows only known origins; no wildcard with credentials.
- [ ] Rate limits on login and expensive endpoints.

## Versioning and change safety
- [ ] Additive changes only within a version (new optional fields, new routes). Removing or renaming a field is a breaking change and needs a new version or a deprecation window.
- [ ] Version in the path (`/v1`) or a header, chosen once.

## OpenAPI and the TypeScript client
- [ ] Every route has a unique `operation_id` (the generated client function name), a `summary`, a `response_model`, and `responses=` for documented errors.
- [ ] Tags group routes sensibly.
- [ ] The client is generated (e.g. `openapi-typescript`), committed or generated in CI, and a CI step fails if the spec and the client drift.
- [ ] Enums and unions are real schema types, not strings the client has to guess.

## Observability
- [ ] A request id on every response and in every log line.
- [ ] Health endpoints (`/healthz` liveness, `/ready` readiness) that do not require auth.
