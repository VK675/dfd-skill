## Dicionário de dados

| Nome | Composição | Tipo |
|---|---|---|
| Aviso de atraso | Nome + Título + Dias de atraso | fluxo |
| Aviso de disponibilidade | Nome + Título + Data limite de levantamento | fluxo |
| Cartão de leitor | ? | fluxo |
| Comprovativo de empréstimo | Título + Data de empréstimo + Data limite | fluxo |
| Cota do livro | ? | fluxo |
| Dados de inscrição | Nome + Turma + (Email) + Telefone | fluxo |
| Dados de livro | Título + Autor + Cota + Número de exemplares | fluxo |
| Dados do exemplar | Cota + Título + Estado do exemplar |  |
| Data de empréstimo | * calculado: data de hoje * |  |
| Data limite | * calculado: data de empréstimo + 15 dias * |  |
| Data limite de levantamento | * calculado: data do aviso + 3 dias * |  |
| Devolução | Cartão de leitor + Cota do livro | fluxo |
| Dias de atraso | * calculado: hoje - data limite * |  |
| Empréstimos | {Número de leitor + Cota + Data de empréstimo + Data limite + (Data de devolução)} | depósito |
| Exemplar disponível | Cota do livro + Título | fluxo |
| Leitores | {@Número de leitor + Nome + Turma + (Email) + Telefone} | depósito |
| Livros | {Cota + Título + Autor + Estado do exemplar} | depósito |
| Mês | * calculado: mês anterior ao relatório * |  |
| Número de atrasos | * calculado: contagem em Empréstimos * |  |
| Número de empréstimos | * calculado: contagem em Empréstimos * |  |
| Número de leitor | ? | fluxo |
| Pedido de empréstimo | Cartão de leitor + Cota do livro | fluxo |
| Pedido de reserva | Cartão de leitor + Título | fluxo |
| Relatório mensal | Mês + {Título + Número de empréstimos} + Número de atrasos | fluxo |
| Reservas | {Número de leitor + Título + Data da reserva} | depósito |

## Matriz CRUD (processo × depósito)

W = write (create/update), R = read

| Processo | D1 Livros | D2 Leitores | D3 Empréstimos | D4 Reservas |
|---|---|---|---|---|
| 1.0 Registar livro | W |  |  |  |
| 2.0 Emprestar livro | WR | R | W |  |
| 2.1 Validar leitor |  | R |  |  |
| 2.2 Verificar exemplar | R |  |  |  |
| 2.3 Registar empréstimo | W |  | W |  |
| 3.0 Receber devolução | W |  | WR |  |
| 4.0 Gerir reservas |  |  |  | WR |
| 5.0 Controlar atrasos |  | R | R |  |
| 6.0 Gerar relatório mensal |  |  | R |  |
| 7.0 Inscrever leitor |  | W |  |  |

## Lista de eventos (candidatos - confirmar)

| Evento / gatilho | Tipo | Resposta (processo) | Saídas |
|---|---|---|---|
| Bibliotecário: Dados de livro | externo | 1.0 Registar livro | — |
| Leitor: Pedido de empréstimo | externo | 2.0 Emprestar livro | Comprovativo de empréstimo → Leitor |
| Leitor: Devolução | externo | 3.0 Receber devolução | — |
| Leitor: Pedido de reserva | externo | 4.0 Gerir reservas | Aviso de disponibilidade → Leitor |
| — | temporal ou interno? | 5.0 Controlar atrasos | Aviso de atraso → Leitor |
| — | temporal ou interno? | 6.0 Gerar relatório mensal | Relatório mensal → Direção |
| Leitor: Dados de inscrição | externo | 7.0 Inscrever leitor | — |
