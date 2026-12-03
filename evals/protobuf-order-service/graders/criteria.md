---
type: llm
---

PASS if commands and queries are in separate services named OrderCommandService and OrderQueryService; every command RPC returns CommandAccepted; IDs are strings validated with buf.validate uuid; the update command uses optional fields and no FieldMask; money is a Money message with a decimal string amount and a currency_code; dates are validated strings; success and failure event messages carry correlation_id, and the failure event carries code and message.
FAIL if any of those is missing or a command returns the order.
