### Diagrama de Contexto (DFD Nível 0)

```mermaid
flowchart LR
    P0(("Sistema de Gestão da Biblioteca Escolar"))
    LEI["Leitor"]
    BIB["Bibliotecário"]
    DIR["Direção"]
    LEI -->|"Dados de inscrição"| P0
    LEI -->|"Pedido de empréstimo"| P0
    LEI -->|"Devolução"| P0
    LEI -->|"Pedido de reserva"| P0
    P0 -->|"Comprovativo de empréstimo"| LEI
    P0 -->|"Aviso de atraso"| LEI
    P0 -->|"Aviso de disponibilidade"| LEI
    BIB -->|"Dados de livro"| P0
    P0 -->|"Relatório mensal"| DIR
```

### DFD Nível 1

```mermaid
flowchart LR
    P1(("1.0 Registar livro"))
    P2(("2.0 Emprestar livro"))
    P3(("3.0 Receber devolução"))
    P4(("4.0 Gerir reservas"))
    P5(("5.0 Controlar atrasos"))
    P6(("6.0 Gerar relatório mensal"))
    P7(("7.0 Inscrever leitor"))
    BIB["Bibliotecário"]
    D1[("D1 Livros")]
    LEI["Leitor"]
    D2[("D2 Leitores")]
    D3[("D3 Empréstimos")]
    D4[("D4 Reservas")]
    DIR["Direção"]
    BIB -->|"Dados de livro"| P1
    P1 -->|"Dados de livro"| D1
    LEI -->|"Dados de inscrição"| P7
    P7 -->|"Dados de leitor"| D2
    LEI -->|"Pedido de empréstimo"| P2
    D2 -->|"Dados de leitor"| P2
    D1 -->|"Dados do exemplar"| P2
    P2 -->|"Empréstimo"| D3
    P2 -->|"Estado do exemplar"| D1
    P2 -->|"Comprovativo de empréstimo"| LEI
    LEI -->|"Devolução"| P3
    D3 -->|"Empréstimo"| P3
    P3 -->|"Data de devolução"| D3
    P3 -->|"Estado do exemplar"| D1
    P3 -->|"Exemplar disponível"| P4
    LEI -->|"Pedido de reserva"| P4
    P4 -->|"Reserva"| D4
    D4 -->|"Reserva"| P4
    P4 -->|"Aviso de disponibilidade"| LEI
    D3 -->|"Empréstimos em curso"| P5
    D2 -->|"Contacto do leitor"| P5
    P5 -->|"Aviso de atraso"| LEI
    D3 -->|"Empréstimos do mês"| P6
    P6 -->|"Relatório mensal"| DIR
```

### DFD Nível 2 - processo 2.0

```mermaid
flowchart LR
    P2_1(("2.1 Validar leitor"))
    P2_2(("2.2 Verificar exemplar"))
    P2_3(("2.3 Registar empréstimo"))
    LEI["Leitor"]
    D2[("D2 Leitores")]
    D1[("D1 Livros")]
    D3[("D3 Empréstimos")]
    LEI -->|"Cartão de leitor"| P2_1
    D2 -->|"Dados de leitor"| P2_1
    P2_1 -->|"Número de leitor"| P2_3
    LEI -->|"Cota do livro"| P2_2
    D1 -->|"Dados do exemplar"| P2_2
    P2_2 -->|"Exemplar disponível"| P2_3
    P2_3 -->|"Empréstimo"| D3
    P2_3 -->|"Estado do exemplar"| D1
    P2_3 -->|"Comprovativo de empréstimo"| LEI
```

_Mermaid has no DFD shapes: processes, stores and entities are approximated; the .drawio is the exact drawing._
