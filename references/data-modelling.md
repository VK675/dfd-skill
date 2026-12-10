# From the DFD to the data model (ER and relational)

Use this when the user needs the data stores turned into tables, or an E-R model, next to the DFD (Guião-style assignments ask for DFD + data dictionary + E-R; industry analysts do the same chain). Sources and their limits are at the end.

## What each model is for

| Model | Answers | Built from |
|---|---|---|
| DFD | what data moves, where it is transformed, where it rests | interviews, events, artefacts |
| Data dictionary | what each flow and store contains, field by field | the flows and stores of the DFD, plus the interviews |
| E-R / relational | what the system remembers, and how the records link | the **stores** and the dictionary, not the flows |

Data flows are data in motion; data stores are data at rest. Entities and attributes come from the stores. A flow tells you a relationship or an input is needed, not that a table exists.

## Procedure (the common practice)

1. **Dictionary first.** For every store, list the data elements that enter and leave it (from the leaf DFD). Each store entry: name, description, fields, identifier, volume and frequency if known. Each flow entry: its composition (`Pedido = Nome + Telemóvel + Produto + ...`). Every element of every store must appear at least once on a flow (completeness check).
2. **Store → entity or table.** A store with a clear identifier and a life of its own becomes an entity. A store that is only a list (today's stock, daily list) is usually a view or a summary of another store, unless it holds facts nobody else has.
3. **Persistent items only.** Make an entity only from data that is stored, referenced later or used in a decision. Descriptive words that only travel in a flow (a label, a status text) become attributes, not entities.
4. **Flows → relationships.** When the output of one process reaches another process through a shared data item (the customer key, the order number), there is a relationship between their entities. Cardinality comes from the rules of the business (one customer, many orders), confirmed in the interviews, not from the number of arrows.
5. **Attributes and keys.** Each table gets a primary key (an identifier the business already uses, or a generated one), and each foreign key points at the table it refers to.
6. **Many-to-many.** Replace an M:N link with an associative entity and two 1:N links (Encomenda ↔ Produto becomes EncomendaLinha). The associative entity usually carries its own data (quantity, unit price at the time of sale).
7. **Normalise.** Check each table against 1NF, 2NF and 3NF. Repeated groups become a child table; attributes that depend only on part of a key or on a non-key attribute move out. Keep a calculated value (total, VAT) only when the rule for it is written down; otherwise it is a question for the interviews.
8. **Trace back.** Map every DFD flow and store to an entity, attribute or relationship. Nothing in the diagram may be missing from the model, and no table may exist without a flow or store that justifies it. This matrix is the audit for the whole chain.

## Checks to add to a review

- Every store in the DFD maps to one or more tables, and every table maps back to a store (or is explained as derived).
- Every data element of every store appears in some table or is marked as calculated.
- No M:N relationship remains without an associative entity.
- Each price or value that changes over time is copied where the transaction happens (order line, sale line); otherwise historical totals change when the catalogue changes.
- Names are the same in the DFD, the dictionary and the model, so a reader can match them (Encomenda in all three, not Pedido in one).
- Retention is stated: whether any process deletes or archives records (a store never deleted is a question, not an error).

## Sources (checked by search summary, not full text)

- Data flow to ER derivation, Kuo (1994), "A methodology for deriving an entity-relationship model based on a data flow diagram", *Journal of Systems and Software* 24(2). Only the citation was read; check the full paper for the exact mapping rules before quoting them.
- Manchester course note, "Data Requirements from Data Flow" (stores as data at rest; dictionary completes the DFD).
- DTIC report ADA250769: the data types cannot be deduced from the DFD alone; the dictionary supplies them.
- Taylor & Francis abstract: each logical structure must match a flow or store, and each element must appear at least once on the DFD.
- Dennis, Wixom and Roth textbook slides: associative entity for M:N.
- Visual Paradigm guide "Bridging Data Flow and Database Design Using ERD": persistent-data test and traceability matrix (vendor material).
- NIST SP 500-122 on logical database design: only the table of contents was seen; not used as a source for specific steps.
- BABOK v3 data dictionary technique (section 10.12, as listed by a CBAP guide, page not verified) and the IIBA glossary definition of the CRUD matrix.

Not verified: any firm-specific practice (no company evidence found for this chain); the step names above are the common teaching sequence, not a standard.
