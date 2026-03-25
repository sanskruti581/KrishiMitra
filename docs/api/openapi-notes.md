# OpenAPI Notes

- Swagger UI is available at `/docs`.
- ReDoc is available at `/redoc`.
- The backend uses dependency factories for services so OpenAPI generation is not polluted by constructor internals.
- Multipart listing creation uses form fields plus repeated `photos` uploads.
- Protected endpoints require `Authorization: Bearer <token>`.

## Important Response Shapes

- Prediction responses include:
  - forecast window
  - latest observed mandi price
  - best sell recommendation
- Grok assistant responses include:
  - assistant answer
  - provider/model
  - tools used
  - compact context summary
