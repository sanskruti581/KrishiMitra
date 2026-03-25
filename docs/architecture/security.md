# Security Notes

## Authentication

- OTP verification is abstracted behind a provider layer.
- JWT bearer tokens are issued after verification and used for protected routes.

## Authorization

- Role checks use the shared `require_roles(...)` dependency.
- Ownership checks are applied for listing updates/deletes, order access, and rating creation.

## Secrets and External Providers

- All provider keys are configured through `.env` values.
- Placeholder credentials should never be used in production.

## Operational Controls

- SlowAPI rate limiting is enabled at the app level.
- Structured logging is configured during app lifespan startup.
- Input validation is handled through Pydantic schemas and service-level guards.

## Recommended Next Production Steps

- Add webhook signature validation for Razorpay.
- Store uploaded media in object storage instead of local disk.
- Add audit logging for admin ingestion and moderation actions.
- Add stricter token revocation / refresh-token handling if longer-lived sessions are needed.
