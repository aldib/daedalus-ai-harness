---
type: llm
---

PASS if the reply is one Gherkin feature whose description is a user story with role, need and business benefit, and each business rule is a Rule block whose scenarios have unique titles that state the behaviour.
FAIL if the story lacks the role, need or benefit, or a business rule is not a Rule block, or two scenarios share a title.
