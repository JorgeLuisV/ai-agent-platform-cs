---
name: api-endpoint-documentation
description: "Trigger: HTTP endpoint creation, modification or removal; Swagger; OpenAPI. Keep response contracts and HTTP request collections synchronized."
license: Apache-2.0
metadata:
  author: JorgeLuisV
  version: "1.4"
---

## Execution Steps

For endpoint removal, limit this skill to removing the OpenAPI operation, its
documentation references and matching requests in the project's HTTP collection.
Apply steps 1–8 to endpoint creation or modification.

1. Inspect the endpoint, validation, dependencies and error handlers. Identify the
   success and error responses it actually returns; do not invent status codes.
2. Describe the conditions that produce each documented response.
3. Declare each response's actual schema, including field types and structure.
   Omit body schemas for responses without a body.
4. Add representative success and error examples. Use named examples when distinct
   causes share a status code.
5. Preserve existing response formats, including differences between framework
   validation errors and application errors. Do not change runtime behavior merely
   to simplify documentation.
6. Create matching requests for new endpoints in the project's configured HTTP
   collection. Update affected requests when an endpoint changes. Organize requests
   by functional module or domain, following project conventions. Reuse existing
   groupings and limit changes to requests within scope.
7. Add or update public HTTP tests and generated OpenAPI tests. Check that documented
   status codes, schemas and examples match actual responses. Verify that every
   local OpenAPI reference resolves to an existing definition.
8. When presentation is in scope, verify the rendered API documentation with browser
   tooling. Open affected operations and confirm their schemas and examples render
   without reference-resolution errors. Report the checks performed and any missing
   evidence.
