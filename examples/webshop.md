### Context diagram

```mermaid
flowchart LR
    subgraph TB0["Internet (untrusted)"]
        n_CUS
    end
    style TB0 fill:none,stroke:#b85450,stroke-dasharray:6 4
    subgraph TB1["Shop backend"]
        n_0
    end
    style TB1 fill:none,stroke:#b85450,stroke-dasharray:6 4
    subgraph TB2["Third party"]
        n_PSP
    end
    style TB2 fill:none,stroke:#b85450,stroke-dasharray:6 4
    n_0("Web shop")
    n_CUS["Customer"]
    n_PSP["Payment provider"]
    n_WH["Warehouse staff"]
    n_CUS -->|"Registration [PII · HTTPS · none (public sign-up, rate-limited)]"| n_0
    n_CUS -->|"Login [secret · HTTPS · password (this is the login)]"| n_0
    n_CUS -->|"Order [PII · HTTPS · session]"| n_0
    n_0 -->|"Order confirmation [PII · e-mail · plaintext]"| n_CUS
    n_0 -->|"Payment request [HTTPS · API key]"| n_PSP
    n_PSP -->|"Payment result [webhook · signature]"| n_0
    n_0 -->|"Pick list [HTTPS · staff login]"| n_WH
    n_WH -->|"Shipping notice [HTTPS · staff login]"| n_0
```

### DFD Level 0

```mermaid
flowchart LR
    subgraph TB0["Internet (untrusted)"]
        n_CUS
    end
    style TB0 fill:none,stroke:#b85450,stroke-dasharray:6 4
    subgraph TB1["Shop backend"]
        n_D3
        n_D1
        n_D2
    end
    style TB1 fill:none,stroke:#b85450,stroke-dasharray:6 4
    subgraph TB2["Third party"]
        n_PSP
    end
    style TB2 fill:none,stroke:#b85450,stroke-dasharray:6 4
    n_1("1.0 Authenticate customer")
    n_2("2.0 Take order")
    n_3("3.0 Take payment")
    n_4("4.0 Fulfil order")
    n_CUS["Customer"]
    n_D3[/"D3 | Customers"/]
    n_D1[/"D1 | Products"/]
    n_D2[/"D2 | Orders"/]
    n_PSP["Payment provider"]
    n_WH["Warehouse staff"]
    n_CUS -->|"Registration [PII · HTTPS · none (public sign-up, rate-limited)]"| n_1
    n_1 -->|"New customer"| n_D3
    n_CUS -->|"Login [secret · HTTPS · password (this is the login)]"| n_1
    n_D3 -->|"Stored credentials"| n_1
    n_1 -->|"Session"| n_2
    n_CUS -->|"Order [PII · HTTPS · session]"| n_2
    n_D1 -->|"Price and stock"| n_2
    n_2 -->|"New order"| n_D2
    n_2 -->|"Amount due"| n_3
    n_3 -->|"Payment request [HTTPS · API key]"| n_PSP
    n_PSP -->|"Payment result [webhook · signature]"| n_3
    n_3 -->|"Payment status"| n_D2
    n_3 -->|"Order confirmation [PII · e-mail · plaintext]"| n_CUS
    n_D2 -->|"Paid orders"| n_4
    n_4 -->|"Pick list [HTTPS · staff login]"| n_WH
    n_WH -->|"Shipping notice [HTTPS · staff login]"| n_4
    n_4 -->|"Order status"| n_D2
    n_4 -->|"Stock level"| n_D1
```

_Mermaid has no DFD shapes: processes, stores and entities are approximated; the .drawio is the exact drawing._
