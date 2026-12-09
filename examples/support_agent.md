### Support assistant

```mermaid
flowchart LR
    subgraph TB0["Internet (untrusted)"]
        n_CUS
    end
    style TB0 fill:none,stroke:#b85450,stroke-dasharray:6 4
    subgraph TB1["Support platform"]
        n_agent
        n_search
        n_billing
        n_publish
        n_review
        n_KB
        n_BILL
        n_LOG
    end
    style TB1 fill:none,stroke:#b85450,stroke-dasharray:6 4
    subgraph TB2["AI vendor"]
        n_LLMP
    end
    style TB2 fill:none,stroke:#b85450,stroke-dasharray:6 4
    subgraph TB3["Staff network"]
        n_STAFF
    end
    style TB3 fill:none,stroke:#b85450,stroke-dasharray:6 4
    n_agent("agent Answer customer")
    n_search("search Search help articles")
    n_billing("billing Change billing plan")
    n_publish("publish Publish help article")
    n_review("review Review audit trail")
    n_CUS["Customer"]
    n_KB[/"KB | Help articles"/]
    n_LLMP["LLM provider"]
    n_BILL[/"BILL | Billing accounts"/]
    n_LOG[/"LOG | Audit log"/]
    n_STAFF["Support staff"]
    n_CUS -->|"Chat message [PII · HTTPS · session]"| n_agent
    n_agent -->|"Answer [HTTPS]"| n_CUS
    n_agent -->|"Search query"| n_search
    n_KB -->|"Matching articles"| n_search
    n_search -->|"Retrieved context"| n_agent
    n_agent -->|"Prompt [PII · HTTPS · API key]"| n_LLMP
    n_LLMP -->|"Completion [HTTPS]"| n_agent
    n_agent -->|"Plan change request"| n_billing
    n_BILL -->|"Current plan"| n_billing
    n_billing -->|"New plan"| n_BILL
    n_billing -->|"Change record"| n_LOG
    n_STAFF -->|"Article [HTTPS · SSO]"| n_publish
    n_publish -->|"Published article"| n_KB
    n_LOG -->|"Change records"| n_review
    n_review -->|"Audit trail [HTTPS · SSO]"| n_STAFF
```

_Mermaid has no DFD shapes: processes, stores and entities are approximated; the .drawio is the exact drawing._
