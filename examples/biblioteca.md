### Diagrama de Contexto (DFD Nível 0)

```mermaid
flowchart LR
    n_0(("Sistema de Gestão da Biblioteca Escolar"))
    n_LEI["Leitor"]
    n_BIB["Bibliotecário"]
    n_DIR["Direção"]
    n_LEI -->|"Dados de inscrição"| n_0
    n_LEI -->|"Pedido de empréstimo"| n_0
    n_LEI -->|"Devolução"| n_0
    n_LEI -->|"Pedido de reserva"| n_0
    n_0 -->|"Comprovativo de empréstimo"| n_LEI
    n_0 -->|"Aviso de atraso"| n_LEI
    n_0 -->|"Aviso de disponibilidade"| n_LEI
    n_BIB -->|"Dados de livro"| n_0
    n_0 -->|"Relatório mensal"| n_DIR
```

### DFD Nível 1

```mermaid
flowchart LR
    n_1(("1.0 Registar livro"))
    n_2(("2.0 Emprestar livro"))
    n_3(("3.0 Receber devolução"))
    n_4(("4.0 Gerir reservas"))
    n_5(("5.0 Controlar atrasos"))
    n_6(("6.0 Gerar relatório mensal"))
    n_7(("7.0 Inscrever leitor"))
    n_BIB["Bibliotecário"]
    n_D1[("D1 Livros")]
    n_LEI["Leitor"]
    n_D2[("D2 Leitores")]
    n_D3[("D3 Empréstimos")]
    n_D4[("D4 Reservas")]
    n_DIR["Direção"]
    n_BIB -->|"Dados de livro"| n_1
    n_1 -->|"Dados de livro"| n_D1
    n_LEI -->|"Dados de inscrição"| n_7
    n_7 -->|"Dados de leitor"| n_D2
    n_LEI -->|"Pedido de empréstimo"| n_2
    n_D2 -->|"Dados de leitor"| n_2
    n_D1 -->|"Dados do exemplar"| n_2
    n_2 -->|"Empréstimo"| n_D3
    n_2 -->|"Estado do exemplar"| n_D1
    n_2 -->|"Comprovativo de empréstimo"| n_LEI
    n_LEI -->|"Devolução"| n_3
    n_D3 -->|"Empréstimo"| n_3
    n_3 -->|"Data de devolução"| n_D3
    n_3 -->|"Estado do exemplar"| n_D1
    n_3 -->|"Exemplar disponível"| n_4
    n_LEI -->|"Pedido de reserva"| n_4
    n_4 -->|"Reserva"| n_D4
    n_D4 -->|"Reserva"| n_4
    n_4 -->|"Aviso de disponibilidade"| n_LEI
    n_D3 -->|"Empréstimos em curso"| n_5
    n_D2 -->|"Contacto do leitor"| n_5
    n_5 -->|"Aviso de atraso"| n_LEI
    n_D3 -->|"Empréstimos do mês"| n_6
    n_6 -->|"Relatório mensal"| n_DIR
```

### DFD Nível 2 - processo 2.0

```mermaid
flowchart LR
    n_2_1(("2.1 Validar leitor"))
    n_2_2(("2.2 Verificar exemplar"))
    n_2_3(("2.3 Registar empréstimo"))
    n_LEI["Leitor"]
    n_D2[("D2 Leitores")]
    n_D1[("D1 Livros")]
    n_D3[("D3 Empréstimos")]
    n_LEI -->|"Cartão de leitor"| n_2_1
    n_D2 -->|"Dados de leitor"| n_2_1
    n_2_1 -->|"Número de leitor"| n_2_3
    n_LEI -->|"Cota do livro"| n_2_2
    n_D1 -->|"Dados do exemplar"| n_2_2
    n_2_2 -->|"Exemplar disponível"| n_2_3
    n_2_3 -->|"Empréstimo"| n_D3
    n_2_3 -->|"Estado do exemplar"| n_D1
    n_2_3 -->|"Comprovativo de empréstimo"| n_LEI
```

_Mermaid has no DFD shapes: processes, stores and entities are approximated; the .drawio is the exact drawing._
