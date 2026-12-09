## Data dictionary

| Name | Composition | Kind |
|---|---|---|
| Answer | ? | flow |
| Article | ? | flow |
| Audit log | ? | store |
| Audit trail | ? | flow |
| Billing accounts | ? | store |
| Chat message | ? | flow |
| Completion | ? | flow |
| Help articles | ? | store |
| Plan change request | ? | flow |
| Prompt | ? | flow |
| Retrieved context | ? | flow |
| Search query | ? | flow |

## CRUD matrix (process × store)

C = create, R = read, U = update, D = delete/archive, W = write (C or U: confirm)

| Process | KB Help articles | BILL Billing accounts | LOG Audit log |
|---|---|---|---|
| Search help articles | R |  |  |
| Publish help article | C |  |  |
| Change billing plan |  | RU | C |
| Review audit trail |  |  | R |

No process deletes or archives KB Help articles: how long is the data kept?

No process deletes or archives BILL Billing accounts: how long is the data kept?

No process deletes or archives LOG Audit log: how long is the data kept?

## Event list (draft - confirm)

| Event / trigger | Type | Response (process) | Outputs |
|---|---|---|---|
| Customer: Chat message | external | Answer customer | Answer → Customer; Prompt → LLM provider |
| LLM provider: Completion | reply? (to this process's own request: not an event) | Answer customer | Answer → Customer; Prompt → LLM provider |
| ? | temporal? | Search help articles | — |
| ? | temporal? | Change billing plan | — |
| Support staff: Article | external | Publish help article | — |
| ? | temporal? | Review audit trail | Audit trail → Support staff |
