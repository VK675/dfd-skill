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
    "R09": {"en": "context diagram must have exactly one process (the whole system), found {n}", "ru": "контекстная диаграмма должна содержать один процесс (всю систему), найдено: {n}"},
    "S03.noctx": {"en": "no context diagram in this model: the first decomposition cannot be balanced against it (fine if only this page was asked for)", "ru": "в этой модели нет контекстной диаграммы: первую декомпозицию не с чем сверить (нормально, если просили проверить только эту страницу)"},
    "S03.unknown": {"en": "expands process '{p}' that no other diagram shows", "ru": "раскрывает процесс '{p}', которого нет ни на одной другой диаграмме"},
    "R11.over": {"en": "{n} processes on one diagram (7±2 is the readable limit): group some, push detail down a level", "ru": "процессов на одной диаграмме: {n} (предел читаемости 7±2): объедините часть и уведите детали на уровень ниже"},
    "R11.one": {"en": "a decomposition into one process is not a decomposition", "ru": "декомпозиция в один процесс — не декомпозиция"},
    "R11.two": {"en": "only two sub-processes: check that the split adds something (3–9 is usual)", "ru": "всего два подпроцесса: проверьте, добавляет ли разбиение что-то (обычно 3–9)"},
    "R12": {"en": "process '{p}' is numbered wrongly: children of {parent} are {numbering}", "ru": "процесс '{p}' пронумерован неверно: дочерние процессы {parent} должны иметь номера {numbering}"},
    "N06.noname": {"en": "process {p} has no name", "ru": "у процесса {p} нет имени"},
    "N09.proc": {"en": "process {p} '{nm}' names a tool or medium: name what is done to the data", "ru": "процесс {p} '{nm}' называет инструмент или носитель: назовите, что делается с данными"},
    "N11": {"en": "process {p} '{nm}' does several jobs: split it, or name the one result it produces", "ru": "процесс {p} '{nm}' делает несколько дел: разбейте его или назовите один результат, который он выдаёт"},
    "N06.vague": {"en": "process name '{nm}' says nothing: name what it does with the data (e.g. 'Register order', 'Order Handling System')", "ru": "имя процесса '{nm}' ничего не говорит: назовите, что он делает с данными (например: 'Оформить заказ', 'Обработка заказов')"},
    "N03": {"en": "two processes share the name '{nm}'", "ru": "два процесса называются одинаково: '{nm}'"},
    "N01": {"en": "process {p} '{nm}': name should start with a verb (Registar, Emitir... / Register, Issue...)", "ru": "процесс {p} '{nm}': имя должно начинаться с глагола (Оформить, Выдать...)"},
    "S01": {"en": "flow '{nm}' uses unknown id {x}", "ru": "поток '{nm}' ссылается на неизвестный id {x}"},
    "R13.process": {"en": "flow '{nm}' goes from {x} to itself: a process does not send data to itself (split it into two processes, or the data stays inside)", "ru": "поток '{nm}' идёт от {x} к самому себе: процесс не посылает данные самому себе (разбейте его на два процесса или оставьте данные внутри)"},
    "R13.entity": {"en": "flow '{nm}' goes from {x} to itself: an entity cannot send data to itself", "ru": "поток '{nm}' идёт от {x} к самому себе: сущность не может посылать данные самой себе"},
    "R13.store": {"en": "flow '{nm}' goes from {x} to itself: a store cannot send data to itself", "ru": "поток '{nm}' идёт от {x} к самому себе: хранилище не может посылать данные самому себе"},
    "R14": {"en": "flow '{nm}' touches {p}, the process this diagram decomposes: a child diagram shows the parent's inputs and outputs connected to its sub-processes, never the parent itself", "ru": "поток '{nm}' касается {p}, процесса, который раскрывает эта диаграмма: дочерняя диаграмма показывает входы и выходы родителя, подключённые к его подпроцессам, но не сам родитель"},
    "R15": {"en": "flow '{nm}' connects to {x}, a sub-process of another process: this page may only reference processes at its parent's level (e.g. {parent}); the detail belongs on that process's own child diagram", "ru": "поток '{nm}' соединяется с {x}, подпроцессом другого процесса: эта страница может ссылаться только на процессы своего уровня (например, {parent}); детали относятся к дочерней диаграмме этого процесса"},
    "N09.flow": {"en": "flow '{nm}' names a medium or tool, not data: in a logical DFD name the data (the content of the e-mail, sheet or message); keep tools for a physical DFD", "ru": "поток '{nm}' называет носитель или инструмент, а не данные: в логической DFD назовите сами данные (содержимое письма, таблицы или сообщения); инструменты оставьте для физической DFD"},
    "N10.marked": {"en": "flow '{nm}' is marked as a control flow: the classic DFD rules have none (allowed only if the course says so: house rule control_flows_allowed)", "ru": "поток '{nm}' помечен как управляющий: в классических правилах DFD таких потоков нет (допустимо, только если курс так говорит: правило проекта control_flows_allowed)"},
    "N10.looks": {"en": "flow '{nm}' looks like control flow (retry, if, loop, next step): a DFD has no order or decisions; show the data, put the rule in the process's minispec", "ru": "поток '{nm}' похож на управляющий (повтор, условие, цикл, следующий шаг): в DFD нет порядка и решений; покажите данные, а правило запишите в мини-спецификацию процесса"},
    "R10": {"en": "data store '{s}' on the context diagram: stores appear from the first decomposition down", "ru": "хранилище '{s}' на контекстной диаграмме: хранилища появляются начиная с первой декомпозиции"},
    "R01": {"en": "{a} -> {b}: entity to entity is outside the system; drop it or route it through a process", "ru": "{a} -> {b}: сущность связана напрямую с сущностью, а это за пределами системы; уберите поток или проведите его через процесс"},
    "R02": {"en": "{a} -> {b}: an entity never touches a store directly; put a process between them", "ru": "{a} -> {b}: сущность никогда не касается хранилища напрямую; поставьте между ними процесс"},
    "R03": {"en": "{a} -> {b}: store to store needs a process that moves the data", "ru": "{a} -> {b}: между хранилищами нужен процесс, который переносит данные"},
    "S02": {"en": "flow '{nm}' joins two processes that are not on this diagram", "ru": "поток '{nm}' соединяет два процесса, которых нет на этой диаграмме"},
    "R04.info": {"en": "unnamed flow {a} -> {b}: fine only if it moves the whole record of the store", "ru": "безымянный поток {a} -> {b}: допустим, только если переносит всю запись хранилища целиком"},
    "R04.error": {"en": "flow {a} -> {b} has no name: every flow is named after the data it carries", "ru": "у потока {a} -> {b} нет имени: каждый поток называют по данным, которые он несёт"},
    "N05": {"en": "'{nm}' lists several data items: give the group one name and define it in the dictionary", "ru": "'{nm}' перечисляет несколько элементов данных: дайте группе одно имя и опишите его в словаре данных"},
    "N02": {"en": "flow '{nm}' is named after an action; name the data instead (Pedido, Fatura...)", "ru": "поток '{nm}' назван действием; назовите данные (Заказ, Счёт...)"},
    "N04": {"en": "duplicate flow {a} -> {b} '{nm}'", "ru": "повторный поток {a} -> {b} '{nm}'"},
    "R05": {"en": "process {p} has outputs but no input (a 'miracle'): where does its data come from?", "ru": "у процесса {p} есть выходы, но нет входа («чудо»): откуда берутся его данные?"},
    "R06": {"en": "process {p} has inputs but no output (a 'black hole'): what does it produce?", "ru": "у процесса {p} есть входы, но нет выхода («чёрная дыра»): что он создаёт?"},
    "S11": {"en": "'positions' has no place for {missing}: add them, or delete \"positions\" to get the automatic layout", "ru": "в 'positions' нет места для {missing}: добавьте их или удалите \"positions\", чтобы получить автоматическую раскладку"},
    "E05": {"en": "'{nm}' crosses a trust boundary over {proto}, which is not encrypted: use the TLS variant (HTTPS, MQTTS, SFTP...) or record the accepted risk", "ru": "'{nm}' пересекает границу доверия по {proto} без шифрования: используйте вариант TLS (HTTPS, MQTTS, SFTP...) или запишите принятый риск"},
    "E05.data": {"en": "'{nm}' crosses a trust boundary over {proto}, which is not encrypted and carries {data}: use the TLS variant (HTTPS, MQTTS, SFTP...) or record the accepted risk", "ru": "'{nm}' пересекает границу доверия по {proto} без шифрования и несёт {data}: используйте вариант TLS (HTTPS, MQTTS, SFTP...) или запишите принятый риск"},
    "E02": {"en": "'{nm}' carries {data} across a trust boundary in plaintext: encrypt it in transit, or record the accepted risk with an owner (\"accepted_risk\" on the flow)", "ru": "'{nm}' несёт {data} через границу доверия открытым текстом: зашифруйте при передаче или запишите принятый риск с ответственным (\"accepted_risk\" у потока)"},
    "E02.accepted": {"en": "'{nm}' carries {data} across a trust boundary in plaintext: encrypt it in transit, or record the accepted risk with an owner (\"accepted_risk\" on the flow); accepted: {risk}", "ru": "'{nm}' несёт {data} через границу доверия открытым текстом: зашифруйте при передаче или запишите принятый риск с ответственным (\"accepted_risk\" у потока); принято: {risk}"},
    "E01.accepted": {"en": "'{nm}' enters from {frm} with auth '{auth}': a recorded decision; the worksheet lists spoofing/tampering for it (rate limits, validation, abuse handling?)", "ru": "'{nm}' приходит от {frm} с аутентификацией '{auth}': это записанное решение; в рабочем листе для него перечислены подмена отправителя и подделка данных (ограничение частоты, проверка данных, злоупотребления?)"},
    "E01.proto": {"en": "'{nm}' enters from {frm} over {proto} with no authentication noted (webhooks and forms too): who proves the sender is who it says?", "ru": "'{nm}' приходит от {frm} по {proto} без указанной аутентификации (то же для вебхуков и форм): кто докажет, что отправитель — тот, за кого себя выдаёт?"},
    "E01.none": {"en": "'{nm}' ({frm} -> {to}) crosses a trust boundary with no protocol or authentication noted: how is it carried and who proves who they are?", "ru": "'{nm}' ({frm} -> {to}) пересекает границу доверия без указанного протокола и аутентификации: как он передаётся и кто докажет, кто есть кто?"},
    "E03": {"en": "'{cf}' refines '{pf}' ({pdata}) but is classified {cdata}: a child flow keeps its parent's data class", "ru": "'{cf}' уточняет '{pf}' ({pdata}), но классифицирован как {cdata}: дочерний поток сохраняет класс данных родителя"},
    "E03.none": {"en": "'{cf}' refines '{pf}' ({pdata}) but is not classified at all: a child flow keeps its parent's data class", "ru": "'{cf}' уточняет '{pf}' ({pdata}), но вообще не классифицирован: дочерний поток сохраняет класс данных родителя"},
    "E04": {"en": "agent {ag} sends '{wn}' to {tgt}, which changes data, and content from {srcs} reaches the agent with no validation or human approval on the way (prompt injection → excessive agency): mark the step that checks it (\"validated\" / \"human_approval\") or narrow the agent's permissions", "ru": "агент {ag} отправляет '{wn}' в {tgt}, который меняет данные, а содержимое из {srcs} доходит до агента без проверки и без одобрения человеком (внедрение инструкций → избыточные полномочия): отметьте шаг проверки (\"validated\" / \"human_approval\") или сузьте права агента"},
    "S07": {"en": "\"ai\": '{x}' has kind '{k}'; use one of {kinds}", "ru": "\"ai\": '{x}' имеет вид '{k}'; допустимы: {kinds}"},
    "S01.ai": {"en": "\"ai\" names '{x}', which is no entity, store or process (typo?)", "ru": "в \"ai\" назван '{x}', которого нет среди сущностей, хранилищ или процессов (опечатка?)"},
    "S01.boundary": {"en": "boundary '{b}' lists '{x}', which is no entity, store or process (typo?)", "ru": "граница '{b}' включает '{x}', которого нет среди сущностей, хранилищ или процессов (опечатка?)"},
    "S09": {"en": "'{x}' is in two trust zones ('{z1}' and '{z2}'): nest the zones in the text instead", "ru": "'{x}' находится в двух зонах доверия ('{z1}' и '{z2}'): вложенность зон опишите в тексте"},
    "S06.ctx": {"en": "{n} context diagrams: a model has one", "ru": "контекстных диаграмм: {n}; в модели должна быть одна"},
    "S10": {"en": "the context process has id '{p}': it must be \"0\" (its decomposition then has \"expands\": \"0\"), otherwise nothing is balanced against it", "ru": "процесс контекста имеет id '{p}': он должен быть \"0\" (тогда его декомпозиция имеет \"expands\": \"0\"), иначе с ним ничего не сверяется"},
    "S05": {"en": "id '{x}' is both {ks}: give each element its own id", "ru": "id '{x}' одновременно {ks}: дайте каждому элементу свой id"},
    "S06.decomp": {"en": "{n} diagrams decompose {p}: one process has one child diagram; merge them", "ru": "{n} диаграмм раскрывают {p}: у одного процесса одна дочерняя диаграмма; объедините их"},
    "N09.store": {"en": "store {sid} '{nm}' names the medium (sheet, file, database product): name the data it keeps", "ru": "хранилище {sid} '{nm}' называет носитель (таблица, файл, продукт БД): назовите данные, которые в нём хранятся"},
    "N09.entity": {"en": "entity '{nm}' names a technology: name the organisation or role behind it", "ru": "сущность '{nm}' называет технологию: назовите организацию или роль, которая за ней стоит"},
    "S08": {"en": "entities {e1} and {e2} have the same name '{nm}': one element, two ids?", "ru": "сущности {e1} и {e2} имеют одно имя '{nm}': один элемент с двумя id?"},
    "N12": {"en": "entity '{nm}' is named like stored data: if your system keeps it, it is a data store; if another organisation's system answers, name that organisation", "ru": "сущность '{nm}' названа как хранимые данные: если их хранит ваша система, это хранилище; если отвечает система другой организации, назовите эту организацию"},
    "N13": {"en": "store {sid} '{nm}' is named like an action: a store is named after what it holds (Moradas, Orders)", "ru": "хранилище {sid} '{nm}' названо действием: хранилище называют по тому, что в нём лежит (Адреса, Заказы)"},
    "D04": {"en": "'{k}' is defined through itself (circular): define it with its fields", "ru": "'{k}' определено через само себя (по кругу): опишите его через поля"},
    "R16": {"en": "entity '{nm}' is declared but no flow uses it", "ru": "сущность '{nm}' объявлена, но ни один поток её не использует"},
    "T02": {"en": "entity '{nm}': time is not an external entity (Yourdon, Gane–Sarson). Drop it; the time-triggered process reads the stores it needs and the trigger goes in the event list", "ru": "сущность '{nm}': время — не внешняя сущность (Yourdon, Gane–Sarson). Уберите её: процесс по времени читает нужные хранилища, а триггер записывается в список событий"},
    "R07.none": {"en": "store '{nm}' is declared but no flow uses it", "ru": "хранилище '{nm}' объявлено, но ни один поток его не использует"},
    "R07.readonly": {"en": "store '{nm}' is only read, never written: which process fills it?", "ru": "хранилище '{nm}' только читается и никогда не пишется: какой процесс его заполняет?"},
    "R08": {"en": "store '{nm}' is only written, never read: who uses this data? (reports, other processes)", "ru": "хранилище '{nm}' только пишется и никогда не читается: кто использует эти данные? (отчёты, другие процессы)"},
    "D00": {"en": "no data dictionary: balancing of split flows cannot be checked and the dictionary is usually a required deliverable", "ru": "нет словаря данных: баланс разбитых потоков не проверить, а словарь обычно обязательная часть работы"},
    "T01": {"en": "process {p} only reads stores: is it time-triggered (end of day/month, reminder)? Write the event in the event list; no 'Clock' entity is needed", "ru": "процесс {p} только читает хранилища: он запускается по времени (конец дня или месяца, напоминание)? Запишите событие в список событий; сущность 'Часы' не нужна"},
    "N07.generic": {"en": "flow '{nm}' contains a generic word (data/dados/данные): name the data itself", "ru": "поток '{nm}' содержит общее слово (data/dados/данные): назовите сами данные"},
    "N07.vague": {"en": "flow '{nm}' is too generic: which data exactly? (name it, or define it in the dictionary)", "ru": "поток '{nm}' слишком общий: какие именно данные? (назовите их или опишите в словаре данных)"},
    "N08": {"en": "flow '{nm}' looks like a control signal (yes/no/valid), not data: pass the data itself, or move the decision into the minispec", "ru": "поток '{nm}' похож на управляющий сигнал (да/нет/верно), а не на данные: передавайте сами данные или перенесите решение в мини-спецификацию"},
    "D01": {"en": "flow '{nm}' has no data dictionary entry", "ru": "у потока '{nm}' нет записи в словаре данных"},
    "D03": {"en": "store '{sid} {sn}' has no dictionary entry (Store = {{record fields}})", "ru": "у хранилища '{sid} {sn}' нет записи в словаре данных (Хранилище = {{поля записи}})"},
    "D02": {"en": "entry '{k}' is not used by any flow or store (typo, or renamed flow?)", "ru": "запись '{k}' не используется ни одним потоком или хранилищем (опечатка или переименованный поток?)"},
    "G01.one": {"en": "possible grey hole: {p} sends '{on}' with {missing}, but none of its inputs carries it (read it from a store or an input, or mark it '* calculated *' in the dictionary)", "ru": "возможная «серая дыра»: {p} отправляет '{on}' с {missing}, но ни один его вход этого не несёт (возьмите из хранилища или входа или пометьте '* вычисляется *' в словаре)"},
    "G01.many": {"en": "possible grey hole: {p} sends '{on}' with {missing}, but none of its inputs carries them (read it from a store or an input, or mark it '* calculated *' in the dictionary)", "ru": "возможная «серая дыра»: {p} отправляет '{on}' с {missing}, но ни один его вход их не несёт (возьмите из хранилища или входа или пометьте '* вычисляется *' в словаре)"},
    "B04.in": {"en": "parent shows {p} reading store '{x}', this diagram does not", "ru": "родитель показывает, что {p} читает хранилище '{x}', а эта диаграмма — нет"},
    "B04.out": {"en": "parent shows {p} writing store '{x}', this diagram does not", "ru": "родитель показывает, что {p} пишет в хранилище '{x}', а эта диаграмма — нет"},
    "B01": {"en": "unbalanced: parent flow '{pn}' ({arrow}) is missing here (or split into parts the data dictionary does not define)", "ru": "нет баланса: поток родителя '{pn}' ({arrow}) здесь отсутствует (или разбит на части, которых нет в словаре данных)"},
    "B06": {"en": "partial split: parent flow '{pn}' ({arrow}) is split into {parts}, but {missing} of it travel(s) on no child flow", "ru": "неполное разбиение: поток родителя '{pn}' ({arrow}) разбит на {parts}, но {missing} из него не попадает ни в один дочерний поток"},
    "B05": {"en": "store '{x}' is also used by {others}, so the parent diagram must show it connected to {p}", "ru": "хранилище '{x}' используется также в {others}, поэтому на диаграмме родителя оно должно быть связано с {p}"},
    "B05.local": {"en": "store '{x}' is local to {p} (first appears here) - correct if nothing else uses it", "ru": "хранилище '{x}' локально для {p} (впервые появляется здесь): верно, если его больше никто не использует"},
    "B02.ctx": {"en": "unbalanced: new external flow '{cn}' ({arrow}) that the context diagram does not show", "ru": "нет баланса: новый внешний поток '{cn}' ({arrow}), которого нет на контекстной диаграмме"},
    "B02.parent": {"en": "unbalanced: new external flow '{cn}' ({arrow}) that the parent diagram does not show for {p}", "ru": "нет баланса: новый внешний поток '{cn}' ({arrow}), которого родительская диаграмма не показывает для {p}"},
    "B03": {"en": "unbalanced: flow '{cn}' ({x}) matches none of the parent's flows with {x} ('{names}'): add it to the parent, or define it as part of one of them in the dictionary", "ru": "нет баланса: поток '{cn}' ({x}) не совпадает ни с одним потоком родителя с {x} ('{names}'): добавьте его в родителя или опишите как часть одного из них в словаре данных"},
}
KIND = {"en": {"entity": "an entity", "store": "a store", "process": "a process"},
        "ru": {"entity": "сущность", "store": "хранилище", "process": "процесс"}}
JOIN = {"en": " and ", "ru": " и "}

def msg(key, lang, **kw):
    """Text of a check message in lang; a language without that message falls back to en."""
    t = MSG[key]
    return t.get(lang, t["en"]).format(**kw)

def kinds_text(keys, lang):
    names = KIND.get(lang, KIND["en"])
    return JOIN.get(lang, JOIN["en"]).join(names[k] for k in keys)
