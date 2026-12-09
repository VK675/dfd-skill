| # | Element | Kind | Zone | Data | STRIDE to consider | Threat (candidates: confirm or drop) | Mitigation | Owner / work item |
|---|---|---|---|---|---|---|---|---|
| 1 | Customer | entity | Internet (untrusted) | | S R | R: no audit-log store - can their actions be proven later? | | |
| 2 | Payment provider | entity | Third party | | S R | R: no audit-log store - can their actions be proven later? | | |
| 3 | Warehouse staff | entity | - | | S R | R: no audit-log store - can their actions be proven later? | | |
| 4 | 1.0 Authenticate customer | process | Shop backend | | S T R I D E |  | | |
| 5 | 2.0 Take order | process | Shop backend | | S T R I D E |  | | |
| 6 | 3.0 Take payment | process | Shop backend | | S T R I D E |  | | |
| 7 | 4.0 Fulfil order | process | Shop backend | | S T R I D E |  | | |
| 8 | D1 Products | store | Shop backend |  | T R I D |  | | |
| 9 | D2 Orders | store | Shop backend |  | T R I D |  | | |
| 10 | D3 Customers | store | Shop backend |  | T R I D |  | | |
| 11 | Customer → 1.0 Authenticate customer: Registration [PII · HTTPS · none (public)] | flow (crosses boundary) | Internet (untrusted) → Shop backend | PII | T I D | S: anyone can pretend to be Customer (auth: none (public)); T: untrusted input - validated where it enters 1.0 Authenticate customer?; D: what if it stops or floods? | | |
| 12 | Customer → 1.0 Authenticate customer: Login [secret · HTTPS · password] | flow (crosses boundary) | Internet (untrusted) → Shop backend | secret | T I D | T: untrusted input - validated where it enters 1.0 Authenticate customer?; D: what if it stops or floods? | | |
| 13 | Customer → 2.0 Take order: Order [PII · HTTPS · session] | flow (crosses boundary) | Internet (untrusted) → Shop backend | PII | T I D | T: untrusted input - validated where it enters 2.0 Take order?; D: what if it stops or floods? | | |
| 14 | 3.0 Take payment → Payment provider: Payment request [HTTPS · API key] | flow (crosses boundary) | Shop backend → Third party |  | T I D | D: what if it stops or floods? | | |
| 15 | Payment provider → 3.0 Take payment: Payment result [webhook · signature] | flow (crosses boundary) | Third party → Shop backend |  | T I D | T: untrusted input - validated where it enters 3.0 Take payment?; D: what if it stops or floods? | | |
| 16 | 3.0 Take payment → Customer: Order confirmation [PII · e-mail · plaintext] | flow (crosses boundary) | Shop backend → Internet (untrusted) | PII | T I D | I: readable in transit (plaintext) - carries PII; T: can be changed on the way (no TLS, no signature?); T/S: can Customer tell a real 'Order confirmation' from a forged one (commands, actuators, payments)?; I: PII leaves to Customer - needed? minimised?; D: what if it stops or floods? | | |
| 17 | 4.0 Fulfil order → Warehouse staff: Pick list [HTTPS · staff login] | flow (crosses boundary) | Shop backend → - |  | T I D | D: what if it stops or floods? | | |
| 18 | Warehouse staff → 4.0 Fulfil order: Shipping notice [HTTPS · staff login] | flow (crosses boundary) | - → Shop backend |  | T I D | T: untrusted input - validated where it enters 4.0 Fulfil order?; D: what if it stops or floods? | | |
