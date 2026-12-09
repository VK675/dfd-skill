### Context diagram

```mermaid
flowchart LR
    subgraph TB0["Internet (untrusted)"]
        CUS
    end
    style TB0 fill:none,stroke:#b85450,stroke-dasharray:6 4
    subgraph TB1["Shop backend"]
        P0
    end
    style TB1 fill:none,stroke:#b85450,stroke-dasharray:6 4
    subgraph TB2["Third party"]
        PSP
    end
    style TB2 fill:none,stroke:#b85450,stroke-dasharray:6 4
    P0("Web shop")
    CUS["Customer"]
    PSP["Payment provider"]
    WH["Warehouse staff"]
    CUS -->|"Registration [PII · HTTPS]"| P0
    CUS -->|"Login [secret · HTTPS]"| P0
    CUS -->|"Order [PII · HTTPS · session]"| P0
    P0 -->|"Order confirmation [PII · e-mail · plaintext]"| CUS
    P0 -->|"Payment request [HTTPS · API key]"| PSP
    PSP -->|"Payment result [webhook · signature]"| P0
    P0 -->|"Pick list [HTTPS · staff login]"| WH
    WH -->|"Shipping notice [HTTPS · staff login]"| P0
```

### DFD Level 0

```mermaid
flowchart LR
    subgraph TB0["Internet (untrusted)"]
        CUS
    end
    style TB0 fill:none,stroke:#b85450,stroke-dasharray:6 4
    subgraph TB1["Shop backend"]
        D3
        D1
        D2
    end
    style TB1 fill:none,stroke:#b85450,stroke-dasharray:6 4
    subgraph TB2["Third party"]
        PSP
    end
    style TB2 fill:none,stroke:#b85450,stroke-dasharray:6 4
    P1("1.0 Authenticate customer")
    P2("2.0 Take order")
    P3("3.0 Take payment")
    P4("4.0 Fulfil order")
    CUS["Customer"]
    D3[/"D3 | Customers"/]
    D1[/"D1 | Products"/]
    D2[/"D2 | Orders"/]
    PSP["Payment provider"]
    WH["Warehouse staff"]
    CUS -->|"Registration [PII · HTTPS]"| P1
    P1 -->|"New customer"| D3
    CUS -->|"Login [secret · HTTPS]"| P1
    D3 -->|"Stored credentials"| P1
    P1 -->|"Session"| P2
    CUS -->|"Order [PII · HTTPS · session]"| P2
    D1 -->|"Price and stock"| P2
    P2 -->|"New order"| D2
    P2 -->|"Amount due"| P3
    P3 -->|"Payment request [HTTPS · API key]"| PSP
    PSP -->|"Payment result [webhook · signature]"| P3
    P3 -->|"Payment status"| D2
    P3 -->|"Order confirmation [PII · e-mail · plaintext]"| CUS
    D2 -->|"Paid orders"| P4
    P4 -->|"Pick list [HTTPS · staff login]"| WH
    WH -->|"Shipping notice [HTTPS · staff login]"| P4
    P4 -->|"Order status"| D2
    P4 -->|"Stock level"| D1
```

_Mermaid has no DFD shapes: processes, stores and entities are approximated; the .drawio is the exact drawing._
