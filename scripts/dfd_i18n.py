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
