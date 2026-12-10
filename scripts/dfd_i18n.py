"""Short headlines per rule code in the student's language (pt, ru; en falls back to the code's message).
The detailed message after the headline names the elements and stays in English for now."""

HEAD = {
    "pt": {
        "R01": "fluxo entre duas entidades externas", "R02": "entidade ligada diretamente a um depósito",
        "R03": "fluxo entre dois depósitos", "R04": "fluxo sem nome", "R05": "processo sem entrada (milagre)",
        "R06": "processo sem saída (buraco negro)", "R07": "depósito nunca escrito", "R08": "depósito nunca lido",
        "R09": "o diagrama de contexto tem de ter um só processo", "R10": "depósito no diagrama de contexto",
        "R11": "número de processos fora de 3–9", "R12": "numeração errada", "R13": "fluxo de um elemento para si próprio",
        "R14": "o diagrama-filho mostra o processo-pai", "R15": "salto de nível", "R16": "entidade declarada mas não usada",
        "B01": "desequilíbrio: fluxo do pai em falta", "B02": "desequilíbrio: fluxo novo que o pai não tem",
        "B03": "desequilíbrio: nome diferente do pai", "B06": "desequilíbrio: o fluxo do pai foi dividido só em parte", "B04": "depósito do pai em falta", "B05": "depósito local ou partilhado",
        "N01": "o nome do processo deve começar por um verbo", "N02": "fluxo com nome de ação", "N03": "dois processos com o mesmo nome",
        "N04": "fluxo repetido", "N05": "rótulo com vários dados", "N06": "nome de processo vago ou vazio", "N07": "nome de fluxo genérico",
        "N08": "parece um sinal de controlo, não dados", "N09": "nome de ferramenta ou meio (DFD lógico)", "N10": "parece fluxo de controlo", "N11": "processo com várias tarefas", "N12": "entidade com nome de dados guardados",
        "N13": "depósito com nome de ação", "S08": "duas entidades com o mesmo nome", "D04": "definição circular no dicionário",
        "T01": "evento temporal?", "T02": "o tempo não é uma entidade externa", "D00": "sem dicionário de dados",
        "D01": "fluxo sem entrada no dicionário", "D02": "entrada do dicionário não usada", "D03": "depósito sem entrada no dicionário",
        "G01": "possível buraco cinzento (campo sem origem)", "S01": "id desconhecido", "S02": "fluxo entre processos de outra página",
        "S03": "decompõe um processo que não existe", "S05": "o mesmo id para dois elementos", "S06": "duas decomposições do mesmo processo",
        "S07": "tipo de IA desconhecido", "S09": "elemento em duas zonas", "S10": "o processo de contexto tem de ser 0", "E01": "cruza a fronteira sem protocolo/autenticação",
        "E02": "dados classificados em texto simples", "E03": "classificação perdida no filho", "E04": "conteúdo não confiável controla um agente", "E05": "protocolo sem cifra através da fronteira",
    },
    "ru": {
        "R01": "поток между двумя внешними сущностями", "R02": "сущность связана с хранилищем напрямую",
        "R03": "поток между двумя хранилищами", "R04": "поток без имени", "R05": "процесс без входа («чудо»)",
        "R06": "процесс без выхода («чёрная дыра»)", "R07": "в хранилище никто не пишет", "R08": "хранилище никто не читает",
        "R09": "на контекстной диаграмме должен быть один процесс", "R10": "хранилище на контекстной диаграмме",
        "R11": "число процессов вне 3–9", "R12": "неверная нумерация", "R13": "поток элемента в самого себя",
        "R14": "дочерняя диаграмма показывает родительский процесс", "R15": "пропуск уровня", "R16": "сущность объявлена, но не используется",
        "B01": "нет баланса: пропал поток родителя", "B02": "нет баланса: новый поток, которого нет у родителя",
        "B03": "нет баланса: имя не совпадает с родителем", "B06": "нет баланса: поток родителя разделён не полностью", "B04": "пропало хранилище родителя", "B05": "локальное или общее хранилище",
        "N01": "имя процесса должно начинаться с глагола", "N02": "поток назван действием", "N03": "два процесса с одним именем",
        "N04": "поток повторяется", "N05": "в подписи несколько данных", "N06": "имя процесса пустое или ничего не говорит",
        "N07": "слишком общее имя потока", "N08": "похоже на управляющий сигнал, а не данные", "N09": "имя инструмента или носителя (логическая DFD)",
        "N10": "похоже на поток управления", "N11": "процесс делает несколько дел", "N12": "сущность названа как хранимые данные",
        "N13": "хранилище названо действием", "S08": "две сущности с одним именем", "D04": "циклическое определение в словаре", "T01": "событие по времени?", "T02": "время — не внешняя сущность", "D00": "нет словаря данных",
        "D01": "поток без записи в словаре", "D02": "запись словаря не используется", "D03": "хранилище без записи в словаре",
        "G01": "возможная «серая дыра» (поле ниоткуда)", "S01": "неизвестный id", "S02": "поток между процессами другой страницы",
        "S03": "декомпозиция несуществующего процесса", "S05": "один id у двух элементов", "S06": "две декомпозиции одного процесса",
        "S07": "неизвестный тип ИИ", "S09": "элемент в двух зонах", "S10": "процесс контекста должен иметь id 0", "E01": "пересекает границу без протокола/аутентификации",
        "E02": "классифицированные данные открытым текстом", "E03": "классификация потеряна в дочернем потоке",
        "E04": "недоверенный ввод управляет агентом", "E05": "незашифрованный протокол через границу",
    },
}

UI = {
    "en": {"errors": "ERRORS", "warns": "WARNINGS", "infos": "NOTES", "none": "No problems found by the automatic rules. Still review names, missing events and data content by eye.",
           "total": "{e} errors, {w} warnings, {n} notes. Codes are explained in references/rules.md",
           "main": "Most important", "also": "Also", "names": "Names and details (notes)", "drawing": "Drawing", "ref_missing": "Flows of the reference not found (by name)",
           "class": "Class summary", "common": "Most common problems (number of students)", "student": "Student",
           "cols": "Errors | Warnings | Drawing / naming notes | Reference flows", "unreadable": "unreadable", "eg": "e.g.",
           "counts": "{e} errors, {w} warnings, {n} drawing notes", "match": "flows matching the reference"},
    "pt": {"errors": "ERROS", "warns": "AVISOS", "infos": "NOTAS", "none": "As regras automáticas não encontraram problemas. Revê à mão os nomes, os eventos em falta e o conteúdo dos dados.",
           "total": "{e} erros, {w} avisos, {n} notas. Os códigos estão explicados em references/rules.md",
           "main": "Mais importante", "also": "Também", "names": "Nomes e detalhes (notas)", "drawing": "Desenho", "ref_missing": "Fluxos da referência não encontrados (pelo nome)",
           "class": "Resumo da turma", "common": "Problemas mais comuns (número de alunos)", "student": "Aluno",
           "cols": "Erros | Avisos | Notas de desenho / nomes | Fluxos da referência", "unreadable": "ilegível", "eg": "ex.:",
           "counts": "{e} erros, {w} avisos, {n} notas de desenho", "match": "fluxos iguais à referência"},
    "ru": {"errors": "ОШИБКИ", "warns": "ПРЕДУПРЕЖДЕНИЯ", "infos": "ЗАМЕТКИ", "none": "Автоматические правила проблем не нашли. Имена, пропущенные события и состав данных всё равно проверьте глазами.",
           "total": "{e}, {w}, {n}. Коды объяснены в references/rules.md",
           "main": "Самое важное", "also": "Также", "names": "Имена и детали (заметки)", "drawing": "Рисунок", "ref_missing": "Потоки эталона, которых нет (по имени)",
           "class": "Сводка по группе", "common": "Частые проблемы (число студентов)", "student": "Студент",
           "cols": "Ошибки | Предупреждения | Замечания: рисунок / имена | Потоки эталона", "unreadable": "не читается", "eg": "напр.:",
           "counts": "{e}, {w}, {n} по рисунку", "match": "совпадение потоков с эталоном"},
}

def head(code, lang):
    return HEAD.get(lang, {}).get(code, "")

def ru_count(n, one, few, many):
    """Russian plural: 1 ошибка, 2 ошибки, 5 ошибок."""
    n = abs(int(n))
    if n % 10 == 1 and n % 100 != 11: return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14: return few
    return many

def counts_text(lang, key, e, w, n):
    """The summary line with the right word forms (Russian has three)."""
    U = ui(lang)
    if lang != "ru":
        return U[key].format(e=e, w=w, n=n)
    forms = {"total": ("ошибка", "ошибки", "ошибок"), "warn": ("предупреждение", "предупреждения", "предупреждений"),
             "note": ("заметка", "заметки", "заметок"), "remark": ("замечание", "замечания", "замечаний")}
    tpl = U[key]
    return tpl.format(e=f"{e} {ru_count(e, *forms['total'])}", w=f"{w} {ru_count(w, *forms['warn'])}",
                      n=f"{n} {ru_count(n, *forms['remark'] if key == 'counts' else forms['note'])}")

def ui(lang):
    return UI.get(lang, UI["en"])


# ---- check messages (one table; a code with several messages has a suffix: 'R11.over').
# Placeholders are {name}; the same names must appear in every language. en is the source of truth and the fallback.
MSG = {
    "R09": {"en": "context diagram must have exactly one process (the whole system), found {n}"},
    "S03.noctx": {"en": "no context diagram in this model: the first decomposition cannot be balanced against it (fine if only this page was asked for)"},
    "S03.unknown": {"en": "expands process '{p}' that no other diagram shows"},
    "R11.over": {"en": "{n} processes on one diagram (7±2 is the readable limit): group some, push detail down a level"},
    "R11.one": {"en": "a decomposition into one process is not a decomposition"},
    "R11.two": {"en": "only two sub-processes: check that the split adds something (3–9 is usual)"},
    "R12": {"en": "process '{p}' is numbered wrongly: children of {parent} are {numbering}"},
    "N06.noname": {"en": "process {p} has no name"},
    "N09.proc": {"en": "process {p} '{nm}' names a tool or medium: name what is done to the data"},
    "N11": {"en": "process {p} '{nm}' does several jobs: split it, or name the one result it produces"},
    "N06.vague": {"en": "process name '{nm}' says nothing: name what it does with the data (e.g. 'Register order', 'Order Handling System')"},
    "N03": {"en": "two processes share the name '{nm}'"},
    "N01": {"en": "process {p} '{nm}': name should start with a verb (Registar, Emitir... / Register, Issue...)"},
    "S01": {"en": "flow '{nm}' uses unknown id {x}"},
    "R13.process": {"en": "flow '{nm}' goes from {x} to itself: a process does not send data to itself (split it into two processes, or the data stays inside)"},
    "R13.entity": {"en": "flow '{nm}' goes from {x} to itself: an entity cannot send data to itself"},
    "R13.store": {"en": "flow '{nm}' goes from {x} to itself: a store cannot send data to itself"},
    "R14": {"en": "flow '{nm}' touches {p}, the process this diagram decomposes: a child diagram shows the parent's inputs and outputs connected to its sub-processes, never the parent itself"},
    "R15": {"en": "flow '{nm}' connects to {x}, a sub-process of another process: this page may only reference processes at its parent's level (e.g. {parent}); the detail belongs on that process's own child diagram"},
    "N09.flow": {"en": "flow '{nm}' names a medium or tool, not data: in a logical DFD name the data (the content of the e-mail, sheet or message); keep tools for a physical DFD"},
    "N10.marked": {"en": "flow '{nm}' is marked as a control flow: the classic DFD rules have none (allowed only if the course says so: house rule control_flows_allowed)"},
    "N10.looks": {"en": "flow '{nm}' looks like control flow (retry, if, loop, next step): a DFD has no order or decisions; show the data, put the rule in the process's minispec"},
    "R10": {"en": "data store '{s}' on the context diagram: stores appear from the first decomposition down"},
    "R01": {"en": "{a} -> {b}: entity to entity is outside the system; drop it or route it through a process"},
    "R02": {"en": "{a} -> {b}: an entity never touches a store directly; put a process between them"},
    "R03": {"en": "{a} -> {b}: store to store needs a process that moves the data"},
    "S02": {"en": "flow '{nm}' joins two processes that are not on this diagram"},
    "R04.info": {"en": "unnamed flow {a} -> {b}: fine only if it moves the whole record of the store"},
    "R04.error": {"en": "flow {a} -> {b} has no name: every flow is named after the data it carries"},
    "N05": {"en": "'{nm}' lists several data items: give the group one name and define it in the dictionary"},
    "N02": {"en": "flow '{nm}' is named after an action; name the data instead (Pedido, Fatura...)"},
    "N04": {"en": "duplicate flow {a} -> {b} '{nm}'"},
    "R05": {"en": "process {p} has outputs but no input (a 'miracle'): where does its data come from?"},
    "R06": {"en": "process {p} has inputs but no output (a 'black hole'): what does it produce?"},
    "S11": {"en": "'positions' has no place for {missing}: add them, or delete \"positions\" to get the automatic layout"},
    "E05": {"en": "'{nm}' crosses a trust boundary over {proto}, which is not encrypted: use the TLS variant (HTTPS, MQTTS, SFTP...) or record the accepted risk"},
    "E05.data": {"en": "'{nm}' crosses a trust boundary over {proto}, which is not encrypted and carries {data}: use the TLS variant (HTTPS, MQTTS, SFTP...) or record the accepted risk"},
    "E02": {"en": "'{nm}' carries {data} across a trust boundary in plaintext: encrypt it in transit, or record the accepted risk with an owner (\"accepted_risk\" on the flow)"},
    "E02.accepted": {"en": "'{nm}' carries {data} across a trust boundary in plaintext: encrypt it in transit, or record the accepted risk with an owner (\"accepted_risk\" on the flow); accepted: {risk}"},
    "E01.accepted": {"en": "'{nm}' enters from {frm} with auth '{auth}': a recorded decision; the worksheet lists spoofing/tampering for it (rate limits, validation, abuse handling?)"},
    "E01.proto": {"en": "'{nm}' enters from {frm} over {proto} with no authentication noted (webhooks and forms too): who proves the sender is who it says?"},
    "E01.none": {"en": "'{nm}' ({frm} -> {to}) crosses a trust boundary with no protocol or authentication noted: how is it carried and who proves who they are?"},
    "E03": {"en": "'{cf}' refines '{pf}' ({pdata}) but is classified {cdata}: a child flow keeps its parent's data class"},
    "E03.none": {"en": "'{cf}' refines '{pf}' ({pdata}) but is not classified at all: a child flow keeps its parent's data class"},
    "E04": {"en": "agent {ag} sends '{wn}' to {tgt}, which changes data, and content from {srcs} reaches the agent with no validation or human approval on the way (prompt injection → excessive agency): mark the step that checks it (\"validated\" / \"human_approval\") or narrow the agent's permissions"},
    "S07": {"en": "\"ai\": '{x}' has kind '{k}'; use one of {kinds}"},
    "S01.ai": {"en": "\"ai\" names '{x}', which is no entity, store or process (typo?)"},
    "S01.boundary": {"en": "boundary '{b}' lists '{x}', which is no entity, store or process (typo?)"},
    "S09": {"en": "'{x}' is in two trust zones ('{z1}' and '{z2}'): nest the zones in the text instead"},
    "S06.ctx": {"en": "{n} context diagrams: a model has one"},
    "S10": {"en": "the context process has id '{p}': it must be \"0\" (its decomposition then has \"expands\": \"0\"), otherwise nothing is balanced against it"},
    "S05": {"en": "id '{x}' is both {ks}: give each element its own id"},
    "S06.decomp": {"en": "{n} diagrams decompose {p}: one process has one child diagram; merge them"},
    "N09.store": {"en": "store {sid} '{nm}' names the medium (sheet, file, database product): name the data it keeps"},
    "N09.entity": {"en": "entity '{nm}' names a technology: name the organisation or role behind it"},
    "S08": {"en": "entities {e1} and {e2} have the same name '{nm}': one element, two ids?"},
    "N12": {"en": "entity '{nm}' is named like stored data: if your system keeps it, it is a data store; if another organisation's system answers, name that organisation"},
    "N13": {"en": "store {sid} '{nm}' is named like an action: a store is named after what it holds (Moradas, Orders)"},
    "D04": {"en": "'{k}' is defined through itself (circular): define it with its fields"},
    "R16": {"en": "entity '{nm}' is declared but no flow uses it"},
    "T02": {"en": "entity '{nm}': time is not an external entity (Yourdon, Gane–Sarson). Drop it; the time-triggered process reads the stores it needs and the trigger goes in the event list"},
    "R07.none": {"en": "store '{nm}' is declared but no flow uses it"},
    "R07.readonly": {"en": "store '{nm}' is only read, never written: which process fills it?"},
    "R08": {"en": "store '{nm}' is only written, never read: who uses this data? (reports, other processes)"},
    "D00": {"en": "no data dictionary: balancing of split flows cannot be checked and the dictionary is usually a required deliverable"},
    "T01": {"en": "process {p} only reads stores: is it time-triggered (end of day/month, reminder)? Write the event in the event list; no 'Clock' entity is needed"},
    "N07.generic": {"en": "flow '{nm}' contains a generic word (data/dados/данные): name the data itself"},
    "N07.vague": {"en": "flow '{nm}' is too generic: which data exactly? (name it, or define it in the dictionary)"},
    "N08": {"en": "flow '{nm}' looks like a control signal (yes/no/valid), not data: pass the data itself, or move the decision into the minispec"},
    "D01": {"en": "flow '{nm}' has no data dictionary entry"},
    "D03": {"en": "store '{sid} {sn}' has no dictionary entry (Store = {{record fields}})"},
    "D02": {"en": "entry '{k}' is not used by any flow or store (typo, or renamed flow?)"},
    "G01.one": {"en": "possible grey hole: {p} sends '{on}' with {missing}, but none of its inputs carries it (read it from a store or an input, or mark it '* calculated *' in the dictionary)"},
    "G01.many": {"en": "possible grey hole: {p} sends '{on}' with {missing}, but none of its inputs carries them (read it from a store or an input, or mark it '* calculated *' in the dictionary)"},
    "B04.in": {"en": "parent shows {p} reading store '{x}', this diagram does not"},
    "B04.out": {"en": "parent shows {p} writing store '{x}', this diagram does not"},
    "B01": {"en": "unbalanced: parent flow '{pn}' ({arrow}) is missing here (or split into parts the data dictionary does not define)"},
    "B06": {"en": "partial split: parent flow '{pn}' ({arrow}) is split into {parts}, but {missing} of it travel(s) on no child flow"},
    "B05": {"en": "store '{x}' is also used by {others}, so the parent diagram must show it connected to {p}"},
    "B05.local": {"en": "store '{x}' is local to {p} (first appears here) - correct if nothing else uses it"},
    "B02.ctx": {"en": "unbalanced: new external flow '{cn}' ({arrow}) that the context diagram does not show"},
    "B02.parent": {"en": "unbalanced: new external flow '{cn}' ({arrow}) that the parent diagram does not show for {p}"},
    "B03": {"en": "unbalanced: flow '{cn}' ({x}) matches none of the parent's flows with {x} ('{names}'): add it to the parent, or define it as part of one of them in the dictionary"},
}
KIND = {"en": {"entity": "an entity", "store": "a store", "process": "a process"}}
JOIN = {"en": " and "}

def msg(key, lang, **kw):
    """Text of a check message in lang; a language without that message falls back to en."""
    t = MSG[key]
    return t.get(lang, t["en"]).format(**kw)

def kinds_text(keys, lang):
    names = KIND.get(lang, KIND["en"])
    return JOIN.get(lang, JOIN["en"]).join(names[k] for k in keys)
