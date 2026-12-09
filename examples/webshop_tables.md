## Data dictionary

| Name | Composition | Kind |
|---|---|---|
| Amount due | Order number + Total | flow |
| Customers | {@Customer id + Name + Email + Password hash + Address} | store |
| Expected date | * computed: order date + delivery days * |  |
| Expiry | * computed: login time + 30 min * |  |
| Login | Email + Password | flow |
| Order | Customer id + {Product id + Quantity} + Delivery address | flow |
| Order confirmation | Order number + Total + Expected date | flow |
| Order number | * generated: next number when an order is taken * |  |
| Orders | {@Order number + Customer id + {Product id + Quantity} + Status} | store |
| Payment request | Order number + Total | flow |
| Payment result | Order number + [Paid \| Refused] | flow |
| Pick list | Order number + {Product id + Quantity} | flow |
| Products | {@Product id + Name + Price + Stock} | store |
| Registration | Name + Email + Password + Address | flow |
| Session | Customer id + Expiry | flow |
| Shipping notice | Order number + Tracking code | flow |
| Stored credentials | Customer id + Password hash |  |
| Total | * computed: sum of Price x Quantity * |  |

## CRUD matrix (process × store)

C = create, R = read, U = update, D = delete/archive, W = write (C or U: confirm)

| Process | D1 Products | D2 Orders | D3 Customers |
|---|---|---|---|
| 1.0 Authenticate customer |  |  | CR |
| 2.0 Take order | R | C |  |
| 3.0 Take payment |  | U |  |
| 4.0 Fulfil order | W | RU |  |

No process deletes or archives D1 Products: how long is the data kept?

No process deletes or archives D2 Orders: how long is the data kept?

No process deletes or archives D3 Customers: how long is the data kept?

## Event list (draft - confirm)

| Event / trigger | Type | Response (process) | Outputs |
|---|---|---|---|
| Customer: Registration | external | 1.0 Authenticate customer | — |
| Customer: Login | external | 1.0 Authenticate customer | — |
| Customer: Order | external | 2.0 Take order | — |
| Payment provider: Payment result | reply? (to this process's own request: not an event) | 3.0 Take payment | Payment request → Payment provider; Order confirmation → Customer |
| Warehouse staff: Shipping notice | external | 4.0 Fulfil order | Pick list → Warehouse staff |
