| # | Element | Kind | Zone | STRIDE to consider | Threat | Mitigation | Owner / work item |
|---|---|---|---|---|---|---|---|
| 1 | Customer | entity | Internet (untrusted) | S R | | | |
| 2 | Payment provider | entity | Third party | S R | | | |
| 3 | Warehouse staff | entity | - | S R | | | |
| 4 | 1.0 Authenticate customer | process | - | S T R I D E | | | |
| 5 | 2.0 Take order | process | - | S T R I D E | | | |
| 6 | 3.0 Take payment | process | - | S T R I D E | | | |
| 7 | 4.0 Fulfil order | process | - | S T R I D E | | | |
| 8 | D1 Products | store | Shop backend | T R I D | | | |
| 9 | D2 Orders | store | Shop backend | T R I D | | | |
| 10 | D3 Customers | store | Shop backend | T R I D | | | |
| 11 | Customer → 0 Web shop: Registration [PII · HTTPS] | flow (crosses boundary) | | T I D | | | |
| 12 | Customer → 0 Web shop: Login [secret · HTTPS] | flow (crosses boundary) | | T I D | | | |
| 13 | Customer → 0 Web shop: Order [PII · HTTPS · session] | flow (crosses boundary) | | T I D | | | |
| 14 | 0 Web shop → Customer: Order confirmation [PII · e-mail · plaintext] | flow (crosses boundary) | | T I D | | | |
| 15 | 0 Web shop → Payment provider: Payment request [HTTPS · API key] | flow (crosses boundary) | | T I D | | | |
| 16 | Payment provider → 0 Web shop: Payment result [webhook · signature] | flow (crosses boundary) | | T I D | | | |
| 17 | 0 Web shop → Warehouse staff: Pick list | flow (crosses boundary) | | T I D | | | |
| 18 | Warehouse staff → 0 Web shop: Shipping notice | flow (crosses boundary) | | T I D | | | |
| 19 | Customer → 1.0 Authenticate customer: Registration [PII · HTTPS] | flow (crosses boundary) | | T I D | | | |
| 20 | Customer → 1.0 Authenticate customer: Login [secret · HTTPS] | flow (crosses boundary) | | T I D | | | |
| 21 | Customer → 2.0 Take order: Order [PII · HTTPS · session] | flow (crosses boundary) | | T I D | | | |
| 22 | 3.0 Take payment → Payment provider: Payment request [HTTPS · API key] | flow (crosses boundary) | | T I D | | | |
| 23 | Payment provider → 3.0 Take payment: Payment result [webhook · signature] | flow (crosses boundary) | | T I D | | | |
| 24 | 3.0 Take payment → Customer: Order confirmation [PII · e-mail · plaintext] | flow (crosses boundary) | | T I D | | | |
| 25 | 4.0 Fulfil order → Warehouse staff: Pick list | flow (crosses boundary) | | T I D | | | |
| 26 | Warehouse staff → 4.0 Fulfil order: Shipping notice | flow (crosses boundary) | | T I D | | | |
