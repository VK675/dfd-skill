#!/usr/bin/env python3
"""dfd.py - check, draw and import Data Flow Diagrams. Python 3.9+, stdlib only.

  python3 dfd.py check   model.json [--json]          rule check (balancing, illegal flows, ...)
  python3 dfd.py drawio  model.json -o out.drawio     one draw.io page per diagram level
  python3 dfd.py mermaid model.json [-o out.md]       Mermaid flowcharts, one per level
  python3 dfd.py tables  model.json [-o out.md]       data dictionary, CRUD matrix, event-list candidates (Markdown)
  python3 dfd.py stride  model.json [-o out.md]       threat-model worksheet (engineer mode, uses "boundaries")
  python3 dfd.py metrics model.json                   readability numbers per page (crossings, overlaps...)
  python3 dfd.py arrange model.json --diagram 1 [--copies CLI=2,D2=2] [--write]
                                                      grid layout that minimises crossings (writes "positions")
  python3 dfd.py layout  model.json [--diagram N] [--write]
                                                      best layout per page: many arrange runs in parallel,
                                                      judged by the real metrics (the default way to lay out)
  python3 dfd.py lineage model.json "Flow name" [--field F]   where each field of an output comes from
  python3 dfd.py stories model.json                   replay the model's "stories" (real cases) through the flows
  python3 dfd.py diff    a.json b.json|reading.txt [--diagram N]
                                                      compare by names: versions, or a reader's transcription
                                                      ('from | to | label' lines) of one page (round-trip test)
  python3 dfd.py sync    model.json edited.drawio [--write]   take shapes moved in draw.io back into "positions"
  python3 dfd.py grade   a.drawio b.drawio ... -o reports/ [--rules course.json] [--reference teacher.json]
                                                      teacher mode: one report per student + class summary
  python3 dfd.py import  a.drawio [b.drawio ...] [-o model.json] [--check]
                                                      read an existing draw.io DFD into a model

Model format: see references/model-format.md next to this script.
"""
import argparse, base64, html, json, math, re, sys, unicodedata, urllib.parse, zlib
import xml.etree.ElementTree as ET
import os as _os
sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from dfd_i18n import head, ui, counts_text, msg, kinds_text
from xml.sax.saxutils import escape as xesc

# ----------------------------------------------------------------- helpers

def norm(s):
    """Case- and accent-insensitive key. Keeps every script (Cyrillic, Greek...): only combining marks go."""
    s = "".join(ch for ch in unicodedata.normalize("NFKD", str(s)) if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", s).strip().lower()

def strip_html(s):
    s = re.sub(r"<br\s*/?>|<div>|</p>|<hr\s*/?>", "\n", s or "", flags=re.I)
    s = html.unescape(re.sub(r"<[^>]+>", "", s)).replace("\xa0", " ")
    return re.sub(r"[ \t]+", " ", re.sub(r"\n\s*\n+", "\n", s)).strip()

def split_bundle(name):
    """'Pedido, pagamento' -> ['Pedido', 'pagamento'] (labels listing several data items)."""
    parts = [p.strip() for p in re.split(r"[,;/]", name or "") if p.strip()]
    return parts or [name or ""]

TITLES = {
    "pt": {"ctx": "Diagrama de Contexto", "lvl": "DFD Nível {n}", "of": "processo {p}",
           "n0": "Diagrama 0 – primeira decomposição", "nk": "Decomposição do processo {p}"},
    "en": {"ctx": "Context diagram", "lvl": "DFD Level {n}", "of": "process {p}",
           "n0": "Diagram 0 – first decomposition", "nk": "Decomposition of process {p}"},
    "ru": {"ctx": "Контекстная диаграмма", "lvl": "DFD уровень {n}", "of": "процесс {p}",
           "n0": "Диаграмма 0 – первая декомпозиция", "nk": "Декомпозиция процесса {p}"},
    "es": {"ctx": "Diagrama de contexto", "lvl": "DFD Nivel {n}", "of": "proceso {p}",
           "n0": "Diagrama 0 – primera descomposición", "nk": "Descomposición del proceso {p}"},
    "fr": {"ctx": "Diagramme de contexte", "lvl": "DFD niveau {n}", "of": "processus {p}",
           "n0": "Diagramme 0 – première décomposition", "nk": "Décomposition du processus {p}"},
    "de": {"ctx": "Kontextdiagramm", "lvl": "DFD Ebene {n}", "of": "Prozess {p}",
           "n0": "Diagramm 0 – erste Zerlegung", "nk": "Zerlegung von Prozess {p}"},
    "it": {"ctx": "Diagramma di contesto", "lvl": "DFD livello {n}", "of": "processo {p}",
           "n0": "Diagramma 0 – prima scomposizione", "nk": "Scomposizione del processo {p}"},
}

def depth(pid):
    return 0 if pid in (None, "0") else pid.count(".") + 1

def flat(m):
    """Threat-model profile: one or more free-form diagrams with component ids (api, worker), no levelling rules."""
    return m.get("profile") == "threat-model"

def diagram_title(model, d):
    if d.get("title"): return d["title"]
    if flat(model): return model.get("system") or "Data flow diagram"
    t = TITLES.get(model.get("lang", "en"), TITLES["en"])
    lv = model.get("levels", "neutral")
    if lv == "neutral":                                   # no convention known: name pages by what they show
        if d.get("expands") is None: return t["ctx"]
        if d["expands"] == "0": return t["n0"]
        return t["nk"].format(p=disp_pid(d["expands"]))
    ctx0 = lv == "context-is-0"
    if d.get("expands") is None:
        return t["ctx"] + (" (" + t["lvl"].format(n=0) + ")" if ctx0 else "")
    n = depth(d["expands"]) + (1 if ctx0 else 0)
    title = t["lvl"].format(n=n)
    if d["expands"] != "0":
        title += " - " + t["of"].format(p=disp_pid(d["expands"]))
    return title

NUMBERING = {"style": "1.0"}        # set from house rules: "1.0" (default), "1" or "P1"

def disp_pid(pid):
    if not pid or not re.fullmatch(r"\d+(\.\d+)*", pid) or pid == "0": return pid
    st = NUMBERING["style"]
    if st == "1": return pid
    if st == "P1": return "P" + pid
    return pid + ".0" if "." not in pid else pid

RULE_DEFAULTS = {"stores_on_context": False, "name_store_flows": False, "numbering": "1.0", "max_processes": 9,
                 "verbs_required": True, "severity": {}, "report_lang": None, "control_flows_allowed": False}

def apply_rules(m, path=None):
    """House rules of a course or team (references/house-rules.md): from the model's "rules" and/or a rules file.
    The file wins; lang/levels/notation in the file fill the model's when it has none."""
    r = dict(RULE_DEFAULTS); r.update(m.get("rules") or {})
    if path:
        with open(path, encoding="utf-8") as f: extra = json.load(f)
        for k in ("lang", "levels", "notation"):
            if k in extra and not m.get("_explicit_" + k): m[k] = extra.pop(k)
        r.update(extra)
    m["rules"] = r
    NUMBERING["style"] = r["numbering"]
    return m

# ----------------------------------------------------------------- model

def _no_dup_keys(pairs):
    seen = {}
    for k, v in pairs:
        if k in seen: raise SystemExit(f"model error: key '{k}' appears twice in the same object (JSON keeps only the last one; "
                                       f"rename one of them)")
        seen[k] = v
    return seen

ALLOWED = {"lang": ("pt", "en", "ru", "es", "fr", "de", "it"), "levels": ("context-is-0", "context-then-0", "neutral"),
           "notation": ("yourdon", "gane-sarson"), "profile": ("threat-model",)}

def validate(m, path):
    """Shape of the model, with a message a newcomer can act on (instead of a traceback)."""
    def bad(msg): raise SystemExit(f"{path}: {msg} (see references/model-format.md)")
    if not isinstance(m, dict): bad("the model must be one JSON object { ... }")
    for k, ok in ALLOWED.items():
        if k in m and m[k] not in ok: bad(f'"{k}": "{m[k]}" is not one of {", ".join(ok)}')
    for k in ("entities", "stores", "dictionary", "ai", "rules"):
        if k in m and not isinstance(m[k], dict): bad(f'"{k}" must be an object like {{"ID": "Name"}}, not a {type(m[k]).__name__}')
    if not isinstance(m.get("diagrams", []), list): bad('"diagrams" must be a list')
    if not m.get("diagrams"): bad('no "diagrams": nothing to check')
    for i, d in enumerate(m["diagrams"]):
        if not isinstance(d, dict): bad(f"diagram {i} must be an object")
        if not isinstance(d.get("processes", {}), dict): bad(f'diagram {i}: "processes" must be an object like {{"1": "Register order"}}')
        for f in d.get("flows", []):
            if isinstance(f, list) and len(f) < 2 or not isinstance(f, (list, dict)):
                bad(f"diagram {i}: flow {f!r} must be [from, to, name] or {{\"from\": .., \"to\": .., \"name\": ..}}")
            if isinstance(f, dict) and not ("from" in f and "to" in f): bad(f"diagram {i}: flow {f!r} needs \"from\" and \"to\"")
            ends = (f.get("from"), f.get("to")) if isinstance(f, dict) else tuple(f[:2])
            if not all(isinstance(e_, str) for e_ in ends): bad(f"diagram {i}: flow {f!r}: ids must be text in quotes, e.g. \"1\" not 1")
            if isinstance(f, dict) and "encrypted" in f and not isinstance(f["encrypted"], bool):
                bad(f'flow {f!r}: "encrypted" must be true or false (JSON), not {f["encrypted"]!r}: "no" would count as encrypted')
    for k in ("entities", "stores"):
        for ident, nm in (m.get(k) or {}).items():
            if not isinstance(nm, str) or not nm.strip(): bad(f'"{k}": "{ident}" needs a name')

def load(path):
    try:
        with open(path, encoding="utf-8-sig") as f:      # a BOM (Windows editors) is fine
            m = json.load(f, object_pairs_hook=_no_dup_keys)
    except FileNotFoundError:
        raise SystemExit(f"no such file: {path}")
    except UnicodeDecodeError:
        raise SystemExit(f"{path}: not UTF-8 text; save the file as UTF-8 (in Notepad: Save as > Encoding: UTF-8)")
    except json.JSONDecodeError as e:
        hint = " (JSON has no // comments: remove them)" if "//" in (e.doc.splitlines()[e.lineno - 1] if e.lineno <= len(e.doc.splitlines()) else "") else ""
        raise SystemExit(f"{path}: not valid JSON at line {e.lineno}, column {e.colno}: {e.msg}{hint}")
    validate(m, path)
    for k in ("lang", "levels", "notation"):
        if k in m: m["_explicit_" + k] = True
    m.setdefault("entities", {}); m.setdefault("stores", {})
    m.setdefault("dictionary", {}); m.setdefault("diagrams", [])
    def nid(x):                       # "2.0" / "2.0.1" written as shown on the drawing -> model ids "2" / "2.1"
        return re.sub(r"^(\d+)\.0(?=$|\.)", r"\1", x) if isinstance(x, str) else x
    for d in m["diagrams"]:
        d.setdefault("expands", None); d.setdefault("processes", {}); d.setdefault("flows", [])
        d["expands"] = nid(d["expands"])
        d["processes"] = {nid(k): v for k, v in d["processes"].items()}
        d["flows"] = [f if isinstance(f, dict) else {"from": f[0], "to": f[1], "name": f[2] if len(f) > 2 else ""}
                      for f in d["flows"]]
        for f in d["flows"]: f["from"], f["to"] = nid(f["from"]), nid(f["to"])
        if d.get("positions"): d["positions"] = {re.sub(r"^(\d+)\.0(?=$|\.|#)", r"\1", k): v for k, v in d["positions"].items()}
    return m

def kind(m, d, x):
    if x in d["processes"]: return "process"
    if x in m["entities"]: return "entity"
    if x in m["stores"]: return "store"
    if any(x in o["processes"] for o in m["diagrams"]): return "offpage"
    return None

def zone_of(m, x):
    """Trust zone of an element; processes inherit the zone of their nearest declared ancestor."""
    x = x.split("#")[0]
    for _ in range(12):
        for b in m.get("boundaries", []):
            if x in b.get("members", []): return b.get("name")
        if x in m["entities"] or x in m["stores"] or x in (None, "0"): return None
        x = x.rsplit(".", 1)[0] if "." in x else "0"
    return None

def label(m, x):
    for d in m["diagrams"]:
        if x in d["processes"]:
            return (disp_pid(x) + " " if re.fullmatch(r"P?\d+(\.\d+)*", disp_pid(x)) else "") + d["processes"][x]
    return m["entities"].get(x) or m["stores"].get(x) or x

def _cyclic(m, name):
    dic = {norm(k): v for k, v in m["dictionary"].items()}
    def parts(k): return {norm(re.sub(r"^\d*\s*", "", x).strip()) for x in re.split(r"[+|\[\]{}()=]", re.sub(r"\*[^*]*\*", "", dic.get(k, ""))) if x.strip()}
    start = norm(name); stack, seen = list(parts(start)), set()
    while stack:
        x = stack.pop()
        if x == start: return True
        if x in seen or x not in dic: continue
        seen.add(x); stack += list(parts(x))
    return False

def required_fields(m, name, seen=None):
    """Elementary fields a flow must carry: the dictionary expanded, optional parts '( )' left out."""
    seen = seen or set()
    dic = {norm(k): v for k, v in m["dictionary"].items()}
    key = norm(name)
    if key not in dic or key in seen: return {key}
    seen.add(key)
    body = re.sub(r"\*[^*]*\*", "", dic[key])
    body = re.sub(r"\([^()]*\)", "", body)                       # optional
    out = set()
    for part in re.split(r"[+|\[\]{}=]", body):
        part = re.sub(r"^\d*\s*", "", part).strip()
        if part: out |= required_fields(m, part, seen)
    return out

def components(m, name, seen=None):
    """All names a flow decomposes into, through the data dictionary (recursive)."""
    seen = seen or set()
    out = {norm(name)}
    dic = {norm(k): v for k, v in m["dictionary"].items()}
    key = norm(name)
    if key in dic and key not in seen:
        seen.add(key)
        body = re.sub(r"\*[^*]*\*", "", dic[key])              # ** comments **
        for part in re.split(r"[+|\[\]{}()=]", body):
            part = re.sub(r"^\d*\s*", "", part).strip()          # 1{item}n -> item
            if part:
                out |= components(m, part, seen)
    return out

VERB_PT = re.compile(r"^[a-zçáéíóúâêôãõ]+(ar|er|ir|or)\b", re.I)
VERB_EN = {"register", "record", "create", "check", "verify", "validate", "calculate", "compute", "send",
           "issue", "produce", "generate", "process", "manage", "update", "receive", "accept", "approve",
           "assign", "schedule", "deliver", "prepare", "notify", "store", "retrieve", "handle", "confirm",
           "cancel", "bill", "charge", "pay", "collect", "plan", "track", "report", "sell", "order", "maintain",
           "determine", "match", "prepare", "print", "triage", "ingest", "predict", "score", "embed", "summarise", "moderate", "authorise", "authorize", "review", "log", "get", "find"}

VAGUE = {"dados", "informacao", "informacoes", "info", "data", "information", "relatorio", "relatorios", "report", "reports",
         "estado", "status", "detalhes", "details", "registo", "registos", "record", "records", "данные", "информация"}
VAGUE_PROCESS = {"process", "processar", "processing", "processamento", "handle", "handle data", "handling", "manage", "manage everything",
                 "gerir tudo", "gerir", "tratar dados", "processar dados", "tratamento", "tratar", "manage data",
                 "обработка", "обработать", "обработать данные", "управление", "работа с данными", "делать", "process data"}
PHYSICAL = re.compile(r" (excel|spreadsheet|folha de calculo|hoja de calculo|correo|archivo|e-?mail|whatsapp|telegram|sms|pdf|word|sql|mysql|postgresql|postgres|"
                      r"jwt|redis|kafka|rabbitmq|mongodb|oauth|saml|docker|kubernetes|aws|s3|google( sheets| forms| drive)?|"
                      r"onedrive|dropbox|ficheiro|file|papel|paper|printout|impresso|fax|telefone|phone call|api|json|csv|xml|"
                      r"таблица excel|эксель|почт[аыу]|электронн\w* почт\w*|ватсап|файл|бумаг[аи]) ")
DATA_AFTER_MEDIUM = re.compile(r"\b(address|endere[cç]o|адрес|key|chave|ключ|number|n[uú]mero|номер|name|nome|имя|id|"
                               r"notice|aviso|уведомлени[ея]|content|conte[uú]do|содержимое|field|campo|поле|list|lista|список|"
                               r"count|contagem|rotation|rota[cç][aã]o|ротаци[яи])\b")
def is_medium(nm):
    """'E-mail address', 'API key rotation notice' name data, not a tool: the medium word alone is the trigger."""
    k = " " + phys_key(nm) + " "
    return bool(PHYSICAL.search(k)) and not DATA_AFTER_MEDIUM.search(k)

def phys_key(nm):
    return re.sub(r"\s+", " ", re.sub(r"[()\[\],;:/\\.]", " ", norm(nm))).strip()

CONTROL = re.compile(r"^ se |(?<!para) se .* (entao|:)| (retry|if|else|loop|repeat|next step|go to|goto|senao|caso contrario|repetir|tentar novamente|"
                     r"si .* entonces|si|entonces|sino|bucle|reintentar|"
                     r"если|иначе|повторить|цикл) ")
CLOCK = re.compile(r" (clock|timer|time|calendar|scheduler|cron|relogio|reloj|tempo|calendario|temporizador|agendador|horario|"
                   r"часы|таймер|время|календарь|планировщик) ")
SIGNAL = {"ok", "sim", "nao", "yes", "no", "true", "false", "valido", "valida", "valid", "aceite", "confirmado"}
NOUNISH = re.compile(r"(tion|sion|ment|ness|ity|ance|ence|ship|ing|er|or|ist|al|s)$")

VERB_EN |= {"monitor", "assess", "filter", "transfer", "enter", "answer", "total", "book", "reserve", "allocate", "approve",
            "audit", "build", "buy", "close", "compare", "compile", "convert", "copy", "decide", "delete", "dispatch", "distribute",
            "edit", "evaluate", "export", "import", "forward", "grade", "identify", "inform", "inspect", "invoice", "load",
            "lend", "list", "mark", "measure", "merge", "move", "open", "pack", "post", "price", "publish", "quote", "rank",
            "rate", "read", "reconcile", "refund", "reject", "release", "remind", "remove", "renew", "repair", "replace", "request",
            "reserve", "resolve", "return", "route", "save", "scan", "score", "search", "select", "set", "ship", "sign", "sort",
            "split", "start", "stop", "submit", "summarise", "summarize", "supply", "test", "train", "transform", "translate",
            "upload", "download", "verify", "write", "accept", "add", "adjust", "analyse", "analyze", "archive", "assign",
            "authenticate", "backup", "classify", "clean", "detect", "enrol", "enroll", "estimate", "fetch", "fill", "fulfil",
            "fulfill", "gather", "hire", "index", "ingest", "keep", "label", "link", "lock", "notify", "obtain", "pick", "predict",
            "prioritise", "prioritize", "produce", "purge", "register", "restock", "retrain", "sell", "serve", "store", "take",
            "tag", "trigger", "update", "validate", "welcome", "assemble", "deliver", "plan", "control", "manage", "handle"}
VERB_NOUN = {"route", "record", "invoice", "order", "plan", "report", "schedule", "book", "price", "quote", "score", "list",
             "label", "log", "link", "tag", "test", "sign", "ship", "post", "process", "request", "return", "transfer", "total",
             "answer", "control", "monitor", "audit", "search", "rate", "mark", "store", "set", "start", "stop", "scan", "index",
             "pickup", "customer", "payment", "account", "data", "user", "file", "stock", "fee", "member", "grade"}
NOUN_EN = {"payroll", "login", "logon", "logout", "website", "homepage", "dashboard", "database", "backend", "frontend",
           "inventory", "account", "customer", "user", "data", "information", "system", "module", "portal", "stock"}
NOUN_PHRASE_END = {"management", "control", "planner", "handling", "processing", "system", "module", "service", "manager",
                   "tracker", "gateway", "database", "website", "app", "application", "portal", "engine", "subsystem"}
NOUN_START = {"gestao", "controlo", "controle", "sistema", "modulo", "registo", "cadastro", "processamento",
              "система", "модуль", "управление", "учет", "учёт", "обработка", "контроль"}

def looks_like_verb(name, lang):
    words = [norm(w) for w in (name or "").strip().split() if w]
    if not words: return False
    w = words[0]
    if w in NOUN_START: return False
    if lang == "en":
        if len(words) > 1 and w in VERB_EN and w not in VERB_NOUN and w not in NOUN_EN:
            return True                                                        # "Approve loan application": a verb first, an object last
        if len(words) > 1 and words[-1] in NOUN_PHRASE_END: return False      # "Order management", "Route planner"
        if len(words) > 1 and re.search(r"(ing|tion|sion)$", words[-1]) and (w not in VERB_EN or w in VERB_NOUN):
            return False                                                       # "Route planning", "Fee calculation", "Record keeping"
        if w in NOUN_EN: return False
        return w in VERB_EN or (len(w) > 2 and not NOUNISH.search(w) and not re.search(r"(ory|ure|ism|ist|age|ics|y)$", w))
    if lang == "ru": return bool(re.match(r"^[а-я]+(ть|ти|ться|тись)$", w))
    if lang == "es": return bool(re.match(r"^[a-zñ]{2,}(ar|er|ir)(se)?$", w)) and not re.search(r"(dor|tor|sor)$", w)
    if lang == "it": return bool(re.match(r"^[a-z]{2,}(are|ere|ire)$", w))
    if lang == "fr": return bool(re.match(r"^[a-z]{2,}(er|ir|re)$", w))
    if lang == "de": return bool(re.match(r"^[a-zß]{2,}(en|ern|eln)$", w))
    if re.search(r"(dor|tor|sor)$", w) and not w.endswith("por"): return False   # Fornecedor, Leitor: agent nouns
    return bool(re.match(r"^[a-zç]*(ar|er|ir|por)$", w)) and len(w) > 2

# ----------------------------------------------------------------- checks

def descends(q, P):
    """True if process q is P itself or lies inside P's decomposition."""
    return q != "0" if P == "0" else (q == P or q.startswith(P + "."))

DERIVED = re.compile(r"^\s*\*\s*(derived|computed|calculated|calc|generated|calculad[oa]|gerad[oa]|derivad[oa]|вычисл|рассчит|генерир)", re.I)

GENERATED = re.compile(r"^(id|status|estado|state|timestamp|created at|criado em|статус|.* id)$")   # made by the system

def record_keys(m):
    """Fields marked as keys (@) in the dictionary: the system assigns them (Order number, Número de leitor)."""
    out = set()
    for v in m["dictionary"].values():
        out |= {norm(k) for k in re.findall(r"@\s*([^+{}\[\]()|=]+)", v)}
    return {k.strip() for k in out}

def made_inside(m, field):
    """One rule for check (G01) and lineage: calculated fields, record keys and bare ids/status are made by a process."""
    return is_derived(m, field) or field in record_keys(m) or bool(GENERATED.match(field))

def field_leaves(m, name):
    """Elementary fields of a flow or store, via the dictionary. Fields whose entry is only a
    '* calculated ... *' comment count as made inside any process (derived)."""
    dic = {norm(k): v for k, v in m["dictionary"].items()}
    return {c for c in components(m, name) if c not in dic or DERIVED.match(dic[c])}

def is_derived(m, field):
    dic = {norm(k): v for k, v in m["dictionary"].items()}
    return field in dic and bool(DERIVED.match(dic[field]))

def known_data(m, name, mentioned):
    return norm(name) in {norm(k) for k in m["dictionary"]} or norm(name) in mentioned

def field_ledger(m, d, mentioned):
    """Own method 'field ledger': every elementary field a process sends out must arrive through one of its
    inputs (a flow, or a store it reads) or be marked derived. Runs only where the dictionary defines
    all the process's inputs and the output, so it never guesses."""
    out = []
    for p in d["processes"]:
        if p == "0" and d["expands"] is None: pass
        ins = [f for f in d["flows"] if f["to"] == p]
        def data_name(f, other):
            return f.get("name") or (m["stores"].get(other) if kind(m, d, other) == "store" else "")
        in_names = [data_name(f, f["from"]) for f in ins]
        if not in_names or not all(n and known_data(m, n, mentioned) for n in in_names): continue
        have = set().union(*(field_leaves(m, n) for n in in_names))
        for f in d["flows"]:
            if f["from"] != p: continue
            on = data_name(f, f["to"])
            if not on or norm(on) not in {norm(k) for k in m["dictionary"]}: continue
            missing = sorted(x for x in field_leaves(m, on) - have if not made_inside(m, x))
            if missing:
                out.append((p, on, missing))
    return out

def check(m):
    issues = []
    R = dict(RULE_DEFAULTS); R.update(m.get("rules") or {})
    lang = m.get("lang", "en")
    def add(sev, key, where, **kw):
        code, text = key.split(".")[0], msg(key, lang, **kw)
        if any(i["code"] == code and i["diagram"] == where and i["message"] == text for i in issues): return   # no repeats
        issues.append({"severity": sev, "code": code, "diagram": where, "message": text})

    by_expands = {d["expands"]: d for d in m["diagrams"]}
    all_proc = {}
    for d in m["diagrams"]:
        for p in d["processes"]: all_proc[p] = d
    store_in, store_out = {}, {}

    for d in m["diagrams"]:
        W = diagram_title(m, d)
        procs = d["processes"]
        if d["expands"] is None and flat(m):
            pass
        elif d["expands"] is None:
            if len(procs) != 1:
                add("error", "R09", W, n=len(procs))
        elif not flat(m):
            if d["expands"] == "0" and "0" not in all_proc:
                add("info", "S03.noctx", W)
            elif d["expands"] not in all_proc or d["expands"] in procs:
                add("error", "S03.unknown", W, p=disp_pid(d['expands']))
            n = len(procs)
            if n > R["max_processes"]: add("warn", "R11.over", W, n=n)
            if n == 1: add("warn", "R11.one", W)
            if n == 2: add("info", "R11.two", W)
            for p in procs:
                parent = d["expands"]
                ok = re.fullmatch(r"\d+", p) if parent == "0" else re.fullmatch(re.escape(parent) + r"\.\d+", p)
                if not ok:
                    add("error", "R12", W, p=p, parent=disp_pid(parent), numbering="1.0, 2.0, 3.0..." if parent == "0" else f"{parent}.1, {parent}.2...")
        names = {}
        for p, nm in procs.items():
            if not nm.strip():
                add("error", "N06.noname", W, p=disp_pid(p)); continue
            if PHYSICAL.search(" " + phys_key(nm) + " ") and not (m.get("physical") or flat(m)):
                add("info", "N09.proc", W, p=disp_pid(p), nm=nm)
            if d["expands"] is not None and len(re.findall(r"\b(e|and|и|и затем|then|depois)\b", norm(nm))) >= 1 and \
                    len([w for w in norm(nm).split() if looks_like_verb(w, lang)]) >= 2:
                add("info", "N11", W, p=disp_pid(p), nm=nm)
            if len(nm.strip()) <= 4 or norm(nm) in ("sistema", "system", "sistema de informacao", "sistema de informação", "система") \
                    or norm(nm) in VAGUE_PROCESS:
                add("info", "N06.vague", W, nm=nm)
            if norm(nm) in names: add("warn", "N03", W, nm=nm)
            names[norm(nm)] = p
            if d["expands"] is not None and not flat(m) and R["verbs_required"] and not looks_like_verb(nm, lang):
                add("info", "N01", W, p=disp_pid(p), nm=nm)
        ins = {p: 0 for p in procs}; outs = {p: 0 for p in procs}
        seen_pairs = set()
        for f in d["flows"]:
            a, b, nm = f["from"], f["to"], (f.get("name") or "").strip()
            ka, kb = kind(m, d, a), kind(m, d, b)
            if ka is None or kb is None:
                add("error", "S01", W, nm=nm, x=a if ka is None else b)
                continue
            if "op" in f and str(f["op"]).upper() not in ("C", "R", "U", "D", "W"):
                add("error", "S12", W, nm=nm, op=f["op"])
            if a == b:
                add("error", "R13.process" if ka == "process" else "R13.entity" if ka == "entity" else "R13.store", W, nm=nm, x=label(m, a))
            if d["expands"] is not None and d["expands"] in (a, b):
                add("error", "R14", W, nm=nm, p=disp_pid(d['expands']))
            for x_, k_ in ((a, ka), (b, kb)):
                if k_ == "offpage" and d["expands"] not in (None, x_) and depth(x_) > depth(d["expands"]):
                    add("error", "R15", W, nm=nm, x=disp_pid(x_), parent=disp_pid(x_.split('.')[0]))
            if nm and not m.get("physical") and is_medium(nm):
                add("info", "N09.flow", W, nm=nm)
            if f.get("control") and not R["control_flows_allowed"]:
                add("warn", "N10.marked", W, nm=nm)
            if nm and CONTROL.search(" " + norm(nm) + " ") and not (f.get("control") and R["control_flows_allowed"]):
                add("warn", "N10.looks", W, nm=nm)
            if "store" in (ka, kb) and d["expands"] is None and not flat(m) and not R["stores_on_context"]:
                add("error", "R10", W, s=label(m, a if ka == 'store' else b))
            pair = {ka, kb}
            if pair == {"entity"}:
                add("error", "R01", W, a=label(m, a), b=label(m, b))
            elif pair == {"entity", "store"}:
                add("error", "R02", W, a=label(m, a), b=label(m, b))
            elif pair == {"store"}:
                add("error", "R03", W, a=label(m, a), b=label(m, b))
            elif ka == "offpage" and kb == "offpage":
                add("error", "S02", W, nm=nm)
            if not nm:
                if "store" in pair and not R["name_store_flows"]:
                    add("info", "R04.info", W, a=label(m, a), b=label(m, b))
                else:
                    add("error", "R04.error", W, a=label(m, a), b=label(m, b))
            elif len(split_bundle(nm)) > 1:
                add("info", "N05", W, nm=nm)
            if nm and kind(m, d, a) != "store" and kind(m, d, b) != "store" and re.match(r"^(envia|enviar|send|sends|pede|pedir|recebe|receber)\b", nm.lower()):
                add("info", "N02", W, nm=nm)
            key = (a, b, norm(nm))
            if key in seen_pairs: add("warn", "N04", W, a=label(m, a), b=label(m, b), nm=nm)
            seen_pairs.add(key)
            if a in procs: outs[a] += 1
            if b in procs: ins[b] += 1
            if kb == "store": store_in.setdefault(b, set()).add(a)
            if ka == "store": store_out.setdefault(a, set()).add(b)
        for p in procs:
            if ins[p] == 0: add("error", "R05", W, p=label(m, p))
            if outs[p] == 0: add("error", "R06", W, p=label(m, p))

    # hand positions must cover every element the page draws (layout would stop with a traceback otherwise)
    for d in m["diagrams"]:
        if not d.get("positions"): continue
        drawn = {base(x) for f in d["flows"] for x in ((f["from"], f["to"]) if isinstance(f, dict) else (f[0], f[1]))}
        drawn |= set(d["processes"])
        missing = sorted(x for x in drawn if x not in d["positions"] and not any(k.startswith(x + "#") for k in d["positions"]))
        if missing:
            add("error", "S11", diagram_title(m, d), missing=", ".join(missing))

    # ---- engineer annotations (only when the model uses boundaries or flow annotations)
    annotated = bool(m.get("boundaries")) or any(any(k in f for k in ("data", "protocol", "auth", "encrypted"))
                                                  for d in m["diagrams"] for f in d["flows"])
    if annotated:
        seen_e = set()
        for f in flatten(m):
            key = (f["from"], f["to"], norm(f.get("name", "")))
            if key in seen_e: continue
            seen_e.add(key)
            W = diagram_title(m, f["_d"]); nm = f.get("name") or "(record)"
            if crosses(m, f):
                if plain_protocol(f) and f.get("encrypted") is not True and f.get("encrypted") is not False:
                    add("info" if f.get("accepted_risk") else ("error" if f.get("data") else "warn"), "E05.data" if f.get("data") else "E05", W, nm=nm, proto=f['protocol'], data=f.get("data"))
                if f.get("auth") and no_auth(f) and kind_any(m, f["from"]) == "entity":
                    add("info", "E01.accepted", W, nm=nm, frm=label(m, f['from']), auth=f['auth'])
                if f.get("protocol") and not f.get("auth") and kind_any(m, f["from"]) == "entity" and not ai_kind(m, f["from"]):
                    add("warn", "E01.proto", W, nm=nm, frm=label(m, f['from']), proto=f['protocol'])
                if not f.get("protocol") and not f.get("auth"):
                    add("warn", "E01.none", W, nm=nm, frm=label(m, f['from']), to=label(m, f['to']))
        for d in m["diagrams"]:                                   # E02 on every page's own flows: flatten() leaves out decomposed ones
            for f in d["flows"]:
                eff = inherit(m, d, f)
                case = e02_case(m, eff)
                if case is None or e02_repeat(m, d, f): continue
                W = diagram_title(m, d); nm = f.get("name") or "(record)"
                if case == "error": add("error", "E02", W, nm=nm, data=eff["data"])
                elif case == "accepted": add("info", "E02.accepted", W, nm=nm, data=eff["data"], risk=eff["accepted_risk"])
                else: add("info", "E02.risk", W, nm=nm, risk=eff["accepted_risk"])
        for d in m["diagrams"]:
            P = d["expands"]
            if P is None or P not in {x for d2 in m["diagrams"] for x in d2["processes"]}: continue
            parent = next(d2 for d2 in m["diagrams"] if P in d2["processes"])
            for pf in parent["flows"]:
                pdata = inherit(m, parent, pf).get("data")
                if P not in (pf["from"], pf["to"]) or not pdata: continue
                other = pf["to"] if pf["from"] == P else pf["from"]
                for cf in d["flows"]:
                    if other in (cf["from"], cf["to"]) and norm(cf.get("name", "")) in components(m, pf.get("name", "")):
                        cdata = inherit(m, d, cf).get("data")          # a child flow inherits the class unless it sets its own
                        if cdata != pdata:
                            add("warn", "E03" if cdata else "E03.none", diagram_title(m, d), cf=cf.get("name"), pf=pf.get("name"), pdata=pdata, cdata=cdata)

    grouped = {}
    for ag, w, src, path in untrusted_writes(m) if m.get("ai") else []:
        grouped.setdefault((ag, w["to"], w.get("name")), []).append(f"{label(m, src)} ({' → '.join(path)})")
    for (ag, tgt, wn), srcs in grouped.items():
        add("warn", "E04", "model", ag=label(m, ag), wn=wn, tgt=label(m, tgt), srcs="; ".join(srcs))
    known_ids = set(m["entities"]) | set(m["stores"]) | {p for d in m["diagrams"] for p in d["processes"]}
    for x, k in (m.get("ai") or {}).items():
        if k not in AI_KINDS: add("error", "S07", "model", x=x, k=k, kinds=", ".join(AI_KINDS))
        if x not in known_ids: add("error", "S01.ai", "model", x=x)
    zone_seen = {}
    for b in m.get("boundaries", []):
        for x in b.get("members", []):
            if x not in known_ids: add("error", "S01.boundary", "model", x=x, b=b.get("name"))
            if x in zone_seen and zone_seen[x] != b.get("name"):
                add("error", "S09", "model", x=label(m, x), z1=zone_seen[x], z2=b.get("name"))
            zone_seen.setdefault(x, b.get("name"))
    ctx = [d for d in m["diagrams"] if d["expands"] is None]
    if len(ctx) > 1 and not flat(m): add("error", "S06.ctx", "model", n=len(ctx))
    for d in ctx:
        if not flat(m) and len(d["processes"]) == 1 and "0" not in d["processes"]:
            add("error", "S10", diagram_title(m, d), p=next(iter(d["processes"])))

    # ---- ids and structure across the model
    owners = {}
    for x in m["entities"]: owners.setdefault(x, []).append("entity")
    for x in m["stores"]: owners.setdefault(x, []).append("store")
    for d in m["diagrams"]:
        for x in d["processes"]:
            if "process" not in owners.get(x, []): owners.setdefault(x, []).append("process")
    for x, ks in owners.items():
        if len(ks) > 1: add("error", "S05", "model", x=x, ks=kinds_text(ks, lang))
    exp = {}
    for d in m["diagrams"]:
        if d["expands"] is not None: exp[d["expands"]] = exp.get(d["expands"], 0) + 1
    for P, n in exp.items():
        if n > 1: add("error", "S06.decomp", "model", n=n, p=disp_pid(P))
    if not m.get("physical"):                              # every profile: names carry data, technology goes to annotations
        for sid, nm in m["stores"].items():
            if is_medium(nm):
                add("info", "N09.store", "model", sid=sid, nm=nm)
        for e, nm in m["entities"].items():
            if is_medium(nm):
                add("info", "N09.entity", "model", nm=nm)
    seen_names = {}
    for e, nm in m["entities"].items():
        if norm(nm) in seen_names:
            add("warn", "S08", "model", e1=seen_names[norm(nm)], e2=e, nm=nm)
        seen_names[norm(nm)] = e
        if re.search(r"\b(base de dados|bd|database|db|ficheiro|arquivo|registo|cadastro|tabela|table|база данных|реестр|файл)\b", norm(nm)):
            add("info", "N12", "model", nm=nm)
    for sid, nm in m["stores"].items():
        if lang in ("pt", "ru") and looks_like_verb(nm, lang) and len(nm.split()) > 1:      # infinitives are reliable there
            add("info", "N13", "model", sid=sid, nm=nm)
    for k in m["dictionary"]:
        if norm(k) in components(m, k) - {norm(k)} or _cyclic(m, k):
            add("info", "D04", "dictionary", k=k)
    used_ids = {x for d in m["diagrams"] for f in d["flows"] for x in (f["from"], f["to"])}
    for e, nm in m["entities"].items():
        if e not in used_ids: add("warn", "R16", "model", nm=nm)
        if CLOCK.search(" " + norm(nm) + " "):
            add("warn", "T02", "model", nm=nm)
    for s, nm in m["stores"].items():
        if s not in store_in and s not in store_out:
            add("warn", "R07.none", "model", nm=nm)
        elif s not in store_in:
            add("warn", "R07.readonly", "model", nm=nm)
        elif s not in store_out:
            add("warn", "R08", "model", nm=nm)

    if not m["dictionary"] and not flat(m) and any(d["expands"] is not None for d in m["diagrams"]):
        add("warn", "D00", "dictionary")
    for d in m["diagrams"]:
        if d["expands"] is None: continue
        for p in d["processes"]:
            srcs = {kind(m, d, f["from"]) for f in d["flows"] if f["to"] == p}
            if srcs == {"store"}:
                add("info", "T01", diagram_title(m, d), p=label(m, p))
    for d in m["diagrams"]:
        for f in d["flows"]:
            n_ = norm(f.get("name", ""))
            generic_ = r"\b(dados|данные)\b" if lang == "pt" or lang == "ru" else r"\b(data|dados|данные)\b"   # pt 'data' = date
            if n_ not in VAGUE and re.search(generic_, n_):
                add("info", "N07.generic", diagram_title(m, d), nm=f["name"])
            if n_ in VAGUE:
                add("info", "N07.vague", diagram_title(m, d), nm=f["name"])
            if (n_ in SIGNAL or re.search(r"\b(valid[oa]?|ok|aceite|aprovad[oa])$", n_)) and not (f.get("control") and R["control_flows_allowed"]):
                add("info", "N08", diagram_title(m, d), nm=f["name"])

    # ---- data dictionary agrees with the model (only when a dictionary exists)
    if m["dictionary"]:
        dic = {norm(k) for k in m["dictionary"]}
        mentioned = set()
        for v in m["dictionary"].values():
            mentioned |= {norm(re.sub(r"^\d*\s*", "", x).strip()) for x in re.split(r"[+|\[\]{}()=]", re.sub(r"\*[^*]*\*", "", v)) if x.strip()}
        names = {norm(f.get("name", "")) for d in m["diagrams"] for f in d["flows"] if f.get("name")}
        names |= {norm(v) for v in m["stores"].values()}
        for d in m["diagrams"]:
            for f in d["flows"]:
                n_ = norm(f.get("name", ""))
                if n_ and n_ not in dic and n_ not in mentioned and kind(m, d, f["from"]) != "store" and kind(m, d, f["to"]) != "store":
                    add("info", "D01", diagram_title(m, d), nm=f["name"])
                    dic.add(n_)
        for sid, sn in m["stores"].items():
            if norm(sn) not in dic:
                add("info", "D03", "dictionary", sid=sid, sn=sn)
        for k in m["dictionary"]:
            if norm(k) not in names and norm(k) not in mentioned:
                add("info", "D02", "dictionary", k=k)

        # ---- field ledger (grey holes the dictionary can prove)
        decomposed = any(d_["expands"] is not None for d_ in m["diagrams"])
        for d in m["diagrams"]:
            if d["expands"] is None and decomposed: continue      # the context hides the stores: judge G01 one level down
            for p, on, missing in field_ledger(m, d, mentioned):
                add("info", "G01.one" if len(missing) == 1 else "G01.many", diagram_title(m, d), p=label(m, p), on=on, missing=", ".join(missing))

    # ---- balancing: each child diagram against its parent
    for d in m["diagrams"]:
        P = d["expands"]
        if P is None or P not in all_proc or all_proc[P] is d: continue     # a page with its own process '0' is not its parent
        parent = all_proc[P]
        W = diagram_title(m, d)
        pflows = [f for f in parent["flows"] if P in (f["from"], f["to"])]
        cprocs = set(d["processes"])
        cflows = [f for f in d["flows"] if (f["from"] in cprocs) != (f["to"] in cprocs)]
        def ext(f): return f["to"] if f["from"] in cprocs or f["from"] == P else f["from"]
        def dirn(f, inside): return "in" if f["to"] in inside else "out"
        parent_ext = {}
        for f in pflows:
            for nm in split_bundle(f.get("name", "")):
                parent_ext.setdefault((ext(f), dirn(f, {P})), []).append(nm)
        child_ext = {}
        for f in cflows:
            child_ext.setdefault((ext(f), dirn(f, cprocs)), []).append(f.get("name", ""))
        renamed = set()                                            # (external end, direction, child flow) reported as B03.rename
        for (x, dr), pnames in parent_ext.items():
            if kind(m, d, x) == "store" and parent["expands"] is None:
                continue                                           # already reported as R10
            if kind(m, d, x) == "store" and (x, dr) not in child_ext:
                add("warn", "B04.in" if dr == "in" else "B04.out", W, p=disp_pid(P), x=label(m, x))
                continue
            cnames = child_ext.get((x, dr), [])
            pcomps_all = set().union(*(components(m, pn) for pn in pnames))
            miss = [pn for pn in pnames if not any(norm(cn) in components(m, pn) or any(norm(b) in components(m, pn) for b in split_bundle(cn)) for cn in cnames)]
            strays = [cn for cn in cnames if (cn or "").strip() and norm(cn) not in pcomps_all and not all(norm(b) in pcomps_all for b in split_bundle(cn))]
            rename = kind(m, d, x) != "store" and len(miss) == 1 and len(strays) == 1     # one parent flow lost, one stray: a rename
            if rename: renamed.add((x, dr, strays[0]))
            for pn in pnames:
                comps = components(m, pn)
                if pn in miss:
                    arrow = f"{label(m,x)} -> {disp_pid(P)}" if dr == "in" else f"{disp_pid(P)} -> {label(m,x)}"
                    if rename: add("error", "B03.rename", W, cn=strays[0], pn=pn, x=label(m, x))
                    else: add("error", "B01", W, pn=pn, arrow=arrow)
                    continue
                parts = [cn for cn in cnames if norm(cn) in comps and norm(cn) != norm(pn)]
                if parts and not any(norm(cn) == norm(pn) for cn in cnames):
                    need = required_fields(m, pn)
                    got = set().union(*(set(components(m, cn)) for cn in cnames))
                    missing = sorted(f_ for f_ in need if f_ not in got)
                    if missing:
                        arrow = f"{label(m,x)} -> {disp_pid(P)}" if dr == "in" else f"{disp_pid(P)} -> {label(m,x)}"
                        add("error", "B06", W, pn=pn, arrow=arrow, parts=", ".join(repr(c) for c in parts), missing=", ".join(missing))
        reported = set()
        for (x, dr), cnames in child_ext.items():
            if kind(m, d, x) == "store":
                if x in reported: continue
                reported.add(x)
                if P == "0" or any(k[0] == x for k in parent_ext):
                    continue                     # all stores are inside the system / parent shows this store
                others = sorted(q for q in store_in.get(x, set()) | store_out.get(x, set())
                                if q in all_proc and not descends(q, P))
                if others:
                    add("error", "B05", W, x=label(m, x), others=", ".join(disp_pid(o) for o in others), p=disp_pid(P))
                else:
                    add("info", "B05.local", W, x=label(m, x), p=disp_pid(P))
                continue
            if (x, dr) not in parent_ext:
                for cn in cnames:
                    arrow = f"{label(m,x)} -> ..." if dr == "in" else f"... -> {label(m,x)}"
                    add("error", "B02.ctx" if parent["expands"] is None else "B02.parent", W, cn=cn, arrow=arrow, p=disp_pid(P))
                continue
            pcomps = set().union(*(components(m, pn) for pn in parent_ext[(x, dr)]))
            for cn in cnames:
                if (x, dr, cn) in renamed: continue
                if norm(cn) not in pcomps and not all(norm(b) in pcomps for b in split_bundle(cn)):
                    add("error", "B03", W, cn=cn, x=label(m, x), names=" / ".join(parent_ext[(x, dr)]))
    sev = R.get("severity") or {}
    issues = [dict(i, severity=sev.get(i["code"], i["severity"])) for i in issues if sev.get(i["code"]) != "off"]
    order = {"error": 0, "warn": 1, "info": 2}
    issues.sort(key=lambda i: order[i["severity"]])
    return issues

def msg_text(i, lang):
    h = head(i["code"], lang)
    return f"{h}: {i['message']}" if h else i["message"]

def print_report(m, issues):
    lang = (m.get("rules") or {}).get("report_lang") or m.get("lang", "en"); U = ui(lang)
    print(f"DFD check: {m.get('system', '?')}  ({len(m['diagrams'])} diagrams, "
          f"{len(m['entities'])} entities, {len(m['stores'])} stores)")
    if not issues:
        print(U["none"]); return
    cur = None
    names = {"error": U["errors"], "warn": U["warns"], "info": U["infos"]}
    for i in issues:
        if i["severity"] != cur:
            cur = i["severity"]; print(f"\n{names[cur]}")
        print(f"  [{i['code']}] {i['diagram']}: {msg_text(i, lang)}")
    c = {s: sum(1 for i in issues if i["severity"] == s) for s in ("error", "warn", "info")}
    print("\n" + counts_text(lang, "total", c["error"], c["warn"], c["info"]))


# ----------------------------------------------------------------- geometry of lower-level pages (ports + labels)

LABEL_FONT = 12
CTX_LANE = 26          # context page: least distance between parallel arrows (a one-line label, 19 px box, fits between them)
CTX_LANE_GAP = 8       # context page: clear space between a label box and the next parallel arrow (lane = tallest label + this)
ATTACH_GAP = 6         # a label box this close to its own arrow is attached; another arrow nearer than own + this is a rival
LABEL_HUG = 0.35        # side labels may overlap their own arrow by this share of the label height (centre ~9 px from arrow, not ~21-28)

def label_size(text):
    lines = text.split("\n")
    return max(len(l) for l in lines) * LABEL_FONT * 0.56 + 10, 17 * len(lines) + 2

def _box_overlap(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0]); h = min(a[3], b[3]) - max(a[1], b[1])
    return w * h if w > 0 and h > 0 else 0

def _seg_box(p, q, box):
    """Does segment p-q touch the box (x1, y1, x2, y2)? Liang-Barsky clip."""
    x1, y1, x2, y2 = box
    dx, dy = q[0] - p[0], q[1] - p[1]
    t0, t1 = 0.0, 1.0
    for pv, qv in ((-dx, p[0] - x1), (dx, x2 - p[0]), (-dy, p[1] - y1), (dy, y2 - p[1])):
        if pv == 0:
            if qv < 0: return False
        else:
            r = qv / pv
            if pv < 0: t0 = max(t0, r)
            else: t1 = min(t1, r)
            if t0 > t1: return False
    return True

def _dist_seg(pt, p, q):
    dx, dy = q[0] - p[0], q[1] - p[1]
    L2 = dx * dx + dy * dy or 1
    t = max(0, min(1, ((pt[0] - p[0]) * dx + (pt[1] - p[1]) * dy) / L2))
    return math.hypot(pt[0] - p[0] - t * dx, pt[1] - p[1] - t * dy)

def _dist_box_seg(box, p, q):
    """Gap between a box (x1, y1, x2, y2) and segment p-q: 0 when they touch. For disjoint convex shapes the closest
    pair always has a vertex of one of them, so checking the box corners and the segment ends is exact."""
    if _seg_box(p, q, box): return 0.0
    x1, y1, x2, y2 = box
    d = min(_dist_seg(c, p, q) for c in ((x1, y1), (x2, y1), (x2, y2), (x1, y2)))
    for pt in (p, q):
        d = min(d, math.hypot(max(x1 - pt[0], 0, pt[0] - x2), max(y1 - pt[1], 0, pt[1] - y2)))
    return d

def context_ports(m, d, pos, edges, round_):
    """Context page: give every flow its own slot on the system's outline, ordered by the angle of its entity,
    and spread each entity's ends along its face in the same order, so bundles never cross (own method)."""
    sysid = next(iter(d["processes"]))
    if sysid not in pos: return
    X, Y, W, H = pos[sysid]; cx, cy = X + W / 2, Y + H / 2
    def outline(th):
        if round_(sysid): return (cx + W / 2 * math.cos(th), cy + H / 2 * math.sin(th))
        c, s_ = math.cos(th), math.sin(th)
        t = min((W / 2) / abs(c) if abs(c) > 1e-9 else 1e9, (H / 2) / abs(s_) if abs(s_) > 1e-9 else 1e9)
        return (cx + c * t, cy + s_ * t)
    def other(e): return e["b"] if e["a"] == sysid else e["a"]
    mine = [e for e in edges if sysid in (e["a"], e["b"]) and other(e) in pos]
    if not mine: return
    ang = {}
    for e in mine:
        o = other(e); ox, oy = pos[o][0] + pos[o][2] / 2, pos[o][1] + pos[o][3] / 2
        ang[o] = math.atan2(oy - cy, ox - cx)
    by_ent = {}
    for e in mine: by_ent.setdefault(other(e), []).append(e)
    n = len(mine); gap = min(0.22, 2 * math.pi * 0.85 / n)
    ents = sorted(by_ent, key=lambda o: ang[o])
    if len(ents) > 1:                                       # start the sequence after the widest empty arc (no wrap)
        gaps = [((ang[ents[(i + 1) % len(ents)]] - ang[ents[i]]) % (2 * math.pi), i) for i in range(len(ents))]
        i0 = max(gaps)[1] + 1
        ents = ents[i0:] + ents[:i0]
    want, seq = [], []
    base_ = ang[ents[0]]
    for o in ents:
        fl = by_ent[o]; a0 = base_ + ((ang[o] - base_) % (2 * math.pi))
        # order inside the bundle: flows towards the entity's far side first, so lines stay parallel
        for k, e in enumerate(fl):
            want.append(a0 + (k - (len(fl) - 1) / 2) * gap); seq.append(e)
    a_ = want[:]
    for _ in range(30):                                     # keep the order, gaps >= gap, close to the wish
        for i in range(1, len(a_)): a_[i] = max(a_[i], a_[i - 1] + gap)
        shift = sum(x - w for x, w in zip(a_, want)) / len(a_)
        a_ = [x - shift for x in a_]
        for i in range(len(a_) - 2, -1, -1): a_[i] = min(a_[i], a_[i + 1] - gap)
    slots = list(zip(a_, seq))
    theta = {id(e): th for th, e in slots}
    for o, fl in by_ent.items():
        ox, oy, ow, oh = pos[o]; ocx, ocy = ox + ow / 2, oy + oh / 2
        dx, dy = cx - ocx, cy - ocy
        horiz = abs(dx) * oh >= abs(dy) * ow                # the face turned to the system
        pts = {id(e): outline(theta[id(e)]) for e in fl}
        order = sorted(fl, key=lambda e: pts[id(e)][1] if horiz else pts[id(e)][0])
        pitch = max(CTX_LANE, max(e["size"][1] for e in fl) + CTX_LANE_GAP)   # room for the tallest label on its own arrow
        if m.get("lane_pitch"): pitch = max(pitch, float(m["lane_pitch"]))   # model option: wider lanes so a label fits on its own diagonal arrow
        for k, e in enumerate(order):
            lane = (k - (len(fl) - 1) / 2) * pitch             # one lane per flow, centred on the face
            if horiz:
                fx = ox + ow if dx > 0 else ox
                fy = ocy + lane
            else:
                fy = oy + oh if dy > 0 else oy
                fx = ocx + lane
            q = pts[id(e)]
            # straight flows: when the entity is level with the system, end the flow on the system at the same
            # height (or x), so the line is horizontal (vertical) instead of a slant to the radial slot
            X_, Y_, W_, H_ = pos[sysid]; cx_, cy_ = X_ + W_ / 2, Y_ + H_ / 2
            def ext_x(dy):                                  # half-width of the system at height offset dy
                if abs(dy) >= H_ / 2: return None
                return W_ / 2 * math.sqrt(1 - (dy / (H_ / 2)) ** 2) if round_(sysid) else W_ / 2
            def ext_y(dx):
                if abs(dx) >= W_ / 2: return None
                return H_ / 2 * math.sqrt(1 - (dx / (W_ / 2)) ** 2) if round_(sysid) else H_ / 2
            if horiz:
                ex = ext_x(fy - cy_)
                if ex is not None: q = (cx_ - (1 if dx > 0 else -1) * ex, fy)
            else:
                ey = ext_y(fx - cx_)
                if ey is not None: q = (fx, cy_ - (1 if dy > 0 else -1) * ey)
            e["p0"], e["p1"] = ((fx, fy), q) if e["a"] == o else (q, (fx, fy))
            L = math.hypot(e["p1"][0] - e["p0"][0], e["p1"][1] - e["p0"][1]) or 1
            e["u"] = ((e["p1"][0] - e["p0"][0]) / L, (e["p1"][1] - e["p0"][1]) / L)

def zone_outlines(m, pos):
    """The drawn outline of every trust zone that has elements on the page: (name, (x1, y1, x2, y2))."""
    out = []
    for bd in m.get("boundaries", []):
        boxes = [pos[x] for x in pos if zone_of(m, x) == bd.get("name")]
        if not boxes: continue
        x1 = min(b[0] for b in boxes) - 30; y1 = min(b[1] for b in boxes) - 40
        x2 = max(b[0] + b[2] for b in boxes) + 30; y2 = max(b[1] + b[3] for b in boxes) + 25
        out.append((bd.get("name"), (x1, y1, x2, y2)))
    return out

def _box_on_outline(box, rect):
    """Does a label box touch the outline of a zone rectangle (the dashed line), whether or not it is inside?"""
    x1, y1, x2, y2 = rect
    edges = (((x1, y1), (x2, y1)), ((x2, y1), (x2, y2)), ((x2, y2), (x1, y2)), ((x1, y2), (x1, y1)))
    return any(_seg_box(p, q, box) for p, q in edges)

def page_geometry(m, d, pos, flows):
    """Exact port points for every flow (parallel flows as straight lanes) and a label position chosen so that
    labels do not cover shapes, other labels or other flows. Returns one dict per flow."""
    def round_(x): return kind(m, d, base(x)) == "process" and m.get("notation", "yourdon") != "gane-sarson"
    zrects = [r for _, r in zone_outlines(m, pos)]
    groups = {}
    for f in flows:
        if f["from"] in pos and f["to"] in pos:
            groups.setdefault(frozenset((f["from"], f["to"])), []).append(f)
    edges = []
    for fl in groups.values():
        for k, f in enumerate(fl):
            a, b = f["from"], f["to"]
            ax, ay = pos[a][0] + pos[a][2] / 2, pos[a][1] + pos[a][3] / 2
            bx, by = pos[b][0] + pos[b][2] / 2, pos[b][1] + pos[b][3] / 2
            L = math.hypot(bx - ax, by - ay) or 1
            ux, uy = (bx - ax) / L, (by - ay) / L
            span = min(min(pos[a][2], pos[a][3]), min(pos[b][2], pos[b][3])) * 0.8   # lanes must hit both shapes
            gap = min(32, span / (len(fl) - 1)) if len(fl) > 1 else 0
            off = (k - (len(fl) - 1) / 2) * gap
            s_ = 1 if sorted([a, b]) == [a, b] else -1
            nx, ny = -uy * off * s_, ux * off * s_
            def port(x, cx_, cy_, sign):
                x0, y0, w0, h0 = pos[x]
                vx, vy = ux * sign, uy * sign
                if round_(x):
                    r = min(w0, h0) / 2
                    t = math.sqrt(max(r * r - off * off, 1))
                else:
                    ts = []
                    if abs(vx) > 1e-9: ts.append((w0 / 2 - nx * (1 if vx > 0 else -1)) / abs(vx))
                    if abs(vy) > 1e-9: ts.append((h0 / 2 - ny * (1 if vy > 0 else -1)) / abs(vy))
                    t = min(t_ for t_ in ts if t_ > 0)
                return (cx_ + nx + vx * t, cy_ + ny + vy * t)
            p0, p1 = port(a, ax, ay, 1), port(b, bx, by, -1)
            edges.append({"flow": f, "a": a, "b": b, "p0": p0, "p1": p1, "u": (ux, uy),
                          "text": flow_text(f), "size": label_size(flow_text(f))})
    if d["expands"] is None: context_ports(m, d, pos, edges, round_)
    shapes = {x: (b_[0] - 2, b_[1] - 2, b_[0] + b_[2] + 2, b_[1] + b_[3] + 2) for x, b_ in pos.items()}
    roundish = {x for x in pos if round_(x)}
    def shape_overlap(box, x):
        sb = shapes[x]
        if x in roundish:                                    # circle: only count it if the box really touches the disc
            cx_, cy_, r = (sb[0] + sb[2]) / 2, (sb[1] + sb[3]) / 2, (sb[2] - sb[0]) / 2
            qx, qy = min(max(cx_, box[0]), box[2]), min(max(cy_, box[1]), box[3])
            if math.hypot(qx - cx_, qy - cy_) > r: return 0
        return _box_overlap(box, sb)
    # ---- label placement: candidates along the flow, on it or beside it; greedy, then two improvement passes
    def candidates(e):
        (x0, y0), (x1, y1) = e["p0"], e["p1"]
        w, h = e["size"]
        ux, uy = e["u"]
        nx, ny = -uy, ux
        straight = max(abs(ux), abs(uy)) > 0.985             # horizontal or vertical arrow
        ext = (w / 2) * abs(nx) + (h / 2) * abs(ny) + 3      # centre distance that just clears the arrow
        out = []
        ts = [round(-0.8 + 0.1 * i, 2) for i in range(17)]   # fine grid along the arrow; the cost prefers the middle
        pref = e["flow"].get("label_at")                     # a saved position is a preference, not an order
        if pref is not None and float(pref) not in ts: ts.append(float(pref))
        for t in ts:
            cx_, cy_ = x0 + (x1 - x0) * (t + 1) / 2, y0 + (y1 - y0) * (t + 1) / 2
            # 'on': the label sits on its own arrow (white background cuts the line): the only placement that is
            # unambiguous on a diagonal. 'beside': only for straight arrows, where the text stays parallel to them.
            sides = [("on", (0, 0))]
            # beside: a fallback when no clear spot on the arrow exists. On a diagonal it is worse (the text centre
            # sits w/2 * sin(angle) from the arrow), so the cost below makes it lose to any clear 'on' spot.
            sides += [("beside", (nx * ext, ny * ext)), ("beside", (-nx * ext, -ny * ext))]
            for side, (ox, oy) in sides:
                c = (cx_ + ox, cy_ + oy)
                out.append({"t": t, "off": (round(ox), round(oy)), "box": (c[0] - w / 2, c[1] - h / 2, c[0] + w / 2, c[1] + h / 2),
                            "c": c, "side": side, "straight": straight, "pref": pref is not None and float(pref) == t})
        return out
    def cost(e, cand, placed):
        box = cand["box"]
        c = 0.0
        for x in shapes:
            c += shape_overlap(box, x) * 6
        for o in placed:
            if o is not e and "lab" in o: c += _box_overlap(box, o["lab"]["box"]) * 4
        c += 150 * sum(1 for r in zrects if _box_on_outline(box, r))   # a label never sits on a trust-zone outline
        clear = (box[0] - 3, box[1] - 3, box[2] + 3, box[3] + 3)   # keep 3 px from every other arrow
        for o in edges:
            if o is e: continue
            if _seg_box(o["p0"], o["p1"], clear): c += 260
        own = _dist_box_seg(box, e["p0"], e["p1"])             # gap between the label box and its own arrow
        nearest_other = min((_dist_box_seg(box, o["p0"], o["p1"]) for o in edges if o is not e), default=1e9)
        if nearest_other < own + ATTACH_GAP: c += 300          # another arrow as close: the reader could not tell whose label it is
        c += abs(cand["t"]) * 18 + {"on": 0, "beside": 6 if cand.get("straight") else 30}[cand["side"]]
        if cand.get("pref"): c -= 40                           # the saved position wins a tie, never a collision
        return c
    for e in edges: e["cands"] = candidates(e)
    for e in edges: e["_shape_overlap"] = shape_overlap
    order = sorted(edges, key=lambda e: math.hypot(e["p1"][0] - e["p0"][0], e["p1"][1] - e["p0"][1]))
    placed = []
    for e in order:
        e["lab"] = min(e["cands"], key=lambda cd: cost(e, cd, placed)); placed.append(e)
    for _ in range(3):
        changed = False
        for e in order:
            best = min(e["cands"], key=lambda cd: cost(e, cd, edges))
            if best is not e["lab"]: e["lab"] = best; changed = True
        if not changed: break
    if m.get("labels_on_lines") and d["expands"] is None:   # model option: each label sits on its own arrow, at its middle
        seen_pair = {}
        for e in edges:                                    # near the entity end: the lanes are widest there
            (x0, y0), (x1, y1) = e["p0"], e["p1"]
            key_ = frozenset((e["a"], e["b"])); k_ = seen_pair.get(key_, 0); seen_pair[key_] = k_ + 1
            near = 0.3                                     # the text sits 30% of the way from the entity to the system
            frac = near if e["a"] in m["entities"] else 1 - near   # fraction from p0 to the point near the entity
            t_ = -1 + 2 * frac
            c = (x0 + (x1 - x0) * frac, y0 + (y1 - y0) * frac); w, h = e["size"]
            e["lab"] = {"t": round(t_, 3), "off": (0, 0), "box": (c[0] - w / 2, c[1] - h / 2, c[0] + w / 2, c[1] + h / 2),
                         "c": c, "side": "on", "straight": False, "pref": False}
    return edges

def page_metrics(edges, pos, P):
    """Readability numbers for one page (research/05, 07): lower is better except min_angle. P = page_problems(edges, pos)."""
    crossings, angles = 0, []
    for i, e in enumerate(edges):
        for o in edges[i + 1:]:
            if any(math.hypot(p_[0] - q_[0], p_[1] - q_[1]) < 2 for p_ in (e["p0"], e["p1"]) for q_ in (o["p0"], o["p1"])): continue   # same port: they meet there
            if _seg_cross(e["p0"], e["p1"], o["p0"], o["p1"]):
                crossings += 1
                cosang = abs(e["u"][0] * o["u"][0] + e["u"][1] * o["u"][1])
                angles.append(round(math.degrees(math.acos(min(1, cosang)))))
    lab_shape = sum(1 for e in edges for x in pos if e["_shape_overlap"](e["lab"]["box"], x) > 20)
    lengths = [math.hypot(e["p1"][0] - e["p0"][0], e["p1"][1] - e["p0"][1]) for e in edges]
    mean = sum(lengths) / len(lengths) if lengths else 0
    cv = (sum((l - mean) ** 2 for l in lengths) / len(lengths)) ** 0.5 / mean if mean else 0
    dists =[_dist_seg(e["lab"]["c"], e["p0"], e["p1"]) for e in edges]     # label centre to its arrow (informative only)
    return {"flows": len(edges), "crossings": crossings, "min_crossing_angle": min(angles) if angles else None,
            "lines_through_shapes": len(P["through"]), "label_overlaps": len(P["lab_lab"]), "labels_on_shapes": lab_shape,
            "labels_on_other_lines": len(P["lab_line"]), "labels_detached": len(P["detached"]),
            "label_gap_max": round(max(P["gaps"]), 1) if P["gaps"] else 0,
            "length_cv": round(cv, 2), "longest_flow": round(max(lengths or [0])),
            "label_dist_mean": round(sum(dists) / len(dists), 1) if dists else 0,
            "label_dist_max": round(max(dists), 1) if dists else 0}

def page_problems(edges, pos):
    """The lines and labels that page_metrics counts: (edge, shape) for a line through a shape, (label edge, line edge)
    for a label overlap or a label on another line, the edge for a detached label, and each label's gap to its own arrow."""
    shapes = {x: (b_[0] + 3, b_[1] + 3, b_[0] + b_[2] - 3, b_[1] + b_[3] - 3) for x, b_ in pos.items()}
    # attachment: the gap between each label box and its own arrow (0 = the box sits on the arrow); a label is
    # detached when that gap is large, or when another arrow is as close (the reader cannot tell whose label it is)
    gaps = [_dist_box_seg(e["lab"]["box"], e["p0"], e["p1"]) for e in edges]
    return {"gaps": gaps,
            "through": [(e, x) for e in edges for x, sb in shapes.items() if x not in (e["a"], e["b"]) and _seg_box(e["p0"], e["p1"], sb)],
            "lab_lab": [(e, o) for i, e in enumerate(edges) for o in edges[i + 1:] if _box_overlap(e["lab"]["box"], o["lab"]["box"]) > 20],
            "lab_line": [(e, o) for e in edges for o in edges if o is not e and _seg_box(o["p0"], o["p1"], e["lab"]["box"])],
            "detached": [e for i, e in enumerate(edges) if gaps[i] > ATTACH_GAP or
                         any(_dist_box_seg(e["lab"]["box"], o["p0"], o["p1"]) < gaps[i] + ATTACH_GAP for o in edges if o is not e)]}

def metric_flows(P):
    """page_problems as text for the metrics command: "'name' from -> to" per flow, two of them for a label overlap."""
    def item(e):
        f = e["flow"]
        return f"'{f.get('name') or ''}' {disp_pid(f['from'])} -> {disp_pid(f['to'])}"
    def uniq(xs): return list(dict.fromkeys(xs))
    return {"through": uniq(item(e) for e, _ in P["through"]),
            "lab_lab": uniq(item(e) + " / " + item(o) for e, o in P["lab_lab"]),
            "lab_line": uniq(item(e) for e, _ in P["lab_line"]),
            "detached": uniq(item(e) for e in P["detached"])}

# ----------------------------------------------------------------- draw.io output

def flow_tags(f):
    """Optional engineer-mode annotations: data class, protocol, auth, encryption."""
    tags = [str(f[k]) for k in ("data", "protocol", "auth") if f.get(k)]
    if f.get("encrypted") is False: tags.append("plaintext")
    return tags

FLOW_ATTRS = (("data", "dfdData"), ("protocol", "dfdProtocol"), ("auth", "dfdAuth"), ("accepted_risk", "dfdRisk"),
              ("validated", "dfdValidated"), ("human_approval", "dfdHuman"))

PLAIN_PROTO = re.compile(r"^(http|ftp|telnet|smtp|mqtt|ws|ldap|snmp v?[12]c?|snmp|tftp|amqp|coap|modbus|rtsp|pop3|imap)$")
def plain_protocol(f):
    """Protocol written without TLS (HTTP, MQTT, FTP, telnet...)."""
    p_ = norm(f.get("protocol") or "")
    return bool(PLAIN_PROTO.match(p_)) or "plaintext" in p_ or "unencrypted" in p_

def no_auth(f):
    return not f.get("auth") or bool(re.match(r"^(none|no|nenhum[a]?|sem|anonymous|anonimo|public|publico|нет|без)\b", norm(f["auth"])))

def flow_attr_style(f):
    out = "".join(f"{k}={urllib.parse.quote(str(f[a]), safe='')};" for a, k in FLOW_ATTRS if f.get(a))
    if f.get("encrypted") is False: out += "dfdEnc=0;"
    elif f.get("encrypted") is True: out += "dfdEnc=1;"
    if f.get("_inh"): out += "dfdInh=" + ",".join(f["_inh"]) + ";"       # inherited from the parent page: import leaves these out
    return out

def style_val(st, key):
    mm = re.search(r"(?:^|;)" + key + r"=([^;]*)", st or "")
    return urllib.parse.unquote(mm.group(1)) if mm else None

def flow_text(f, sep="\n"):
    t = flow_tags(f)
    return (f.get("name", "") + (sep + "[" + " · ".join(t) + "]" if t else "")).strip()

STYLE = {
    "yourdon": {
        "process": "ellipse;whiteSpace=wrap;html=1;aspect=fixed;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=13;",
        "entity": "rounded=0;whiteSpace=wrap;html=1;fillColor=#f5f5f5;strokeColor=#666666;fontSize=13;fontStyle=1;",
        "store": "shape=partialRectangle;whiteSpace=wrap;html=1;left=0;right=0;top=1;bottom=1;fillColor=none;fontSize=13;",
    },
    "gane-sarson": {
        "process": "rounded=1;arcSize=12;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=12;verticalAlign=top;",
        "entity": "rounded=0;whiteSpace=wrap;html=1;shadow=1;fillColor=#f5f5f5;strokeColor=#666666;fontSize=13;fontStyle=1;",
        "store": "shape=partialRectangle;whiteSpace=wrap;html=1;right=0;fillColor=none;fontSize=13;align=left;spacingLeft=6;",
    },
}
OFFPAGE = "rounded=1;dashed=1;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#999999;fontColor=#666666;fontSize=11;"
EDGE = "endArrow=block;endFill=1;html=1;fontSize=12;labelBackgroundColor=#ffffff;curved=0;"
BOUNDARY = ("rounded=1;arcSize=4;dashed=1;dashPattern=8 6;strokeColor=#b85450;strokeWidth=2;fillColor=none;html=1;"
            "verticalAlign=top;align=left;spacingLeft=8;fontColor=#b85450;fontStyle=2;container=0;")
TITLE = "text;html=1;align=left;verticalAlign=top;fontSize=16;fontStyle=1;dfdTitle=1;"

DUP_AFTER = 4          # an entity linked to more processes than this gets duplicated on the page

def pin_copies(m, d):
    """With manual "positions", copies are the keys 'ID#k'; each flow goes to the copy nearest its other end."""
    P = d["positions"]
    def centre(x):
        w, h = size(m, d, x); return P[x][0] + w / 2, P[x][1] + h / 2
    def pick(e, other):
        cands = [k for k in P if k.split("#")[0] == e]
        if len(cands) < 2 or other not in P: return e if e in P else (cands[0] if cands else e)
        ox, oy = centre(other)
        return min(cands, key=lambda k: math.hypot(centre(k)[0] - ox, centre(k)[1] - oy))
    out = []
    for f in d["flows"]:
        g = drawn(m, d, f)
        g["from"] = pick(f["from"], f["to"]); g["to"] = pick(f["to"], g["from"] if g["from"] in P else f["from"])
        out.append(g)
    return out

def split_heavy(m, d):
    """Duplicate busy entities (classic DFD convention: copies marked with *) so lines do not cross the page.
    Returns a new flow list whose ends may be 'ID#k' copies."""
    if d["expands"] is None:
        return d["flows"]
    nbrs = {}
    for f in d["flows"]:
        for x, y in ((f["from"], f["to"]), (f["to"], f["from"])):
            if kind(m, d, x) == "entity" and y not in nbrs.setdefault(x, []):
                nbrs[x].append(y)
    alias = {}
    for e, ps in nbrs.items():
        if len(ps) > DUP_AFTER:
            groups = math.ceil(len(ps) / 3)
            for i, q in enumerate(sorted(ps)):
                alias[(e, q)] = e if i * groups // len(ps) == 0 else f"{e}#{i * groups // len(ps)}"
    out = []
    for f in d["flows"]:
        g = drawn(m, d, f)
        if (f["from"], f["to"]) in alias: g["from"] = alias[(f["from"], f["to"])]
        if (f["to"], f["from"]) in alias: g["to"] = alias[(f["to"], f["from"])]
        out.append(g)
    return out

def base(x): return x.split("#")[0]

def size(m, d, x):  # noqa
    k = kind(m, d, base(x))
    if k == "process":
        if m.get("notation") == "gane-sarson": return (190, 130) if d["expands"] is None else (150, 100)
        return (180, 180) if d["expands"] is None else (130, 130)
    if k == "store":
        nm_ = m["stores"].get(base(x), "")
        extra = (14 + 8 * len(base(x))) if m.get("notation") == "gane-sarson" else 8 * len(base(x)) + 8
        return (max(200, min(320, extra + int(7.2 * len(nm_)) + 24)), 44)
    if k == "offpage": return (160, 50)
    return (140, 70)

CTX_GAP = 24            # space between two entities on the same side of the context circle
CTX_RUN = 120           # room for a top or bottom entity's arrows (their labels sit beside them)
CTX_W = 140             # width of an entity box on the context page
CTX_SIDE_GAP = 300      # room between a side column and the circle, for the labels of straight arrows

def ctx_pitch(flows, e):
    """Distance between two parallel arrows of entity e on the context page: CTX_LANE, or the tallest label of its
    flows plus CTX_LANE_GAP. Labels are two lines when a flow has tags ('name' and '[protocol · auth]'), and a label
    on its own arrow must not reach the next arrow."""
    hs = [label_size(flow_text(f))[1] for f in flows if e in (f["from"], f["to"])]
    return max(CTX_LANE, max(hs, default=0) + CTX_LANE_GAP)

def context_layout(m, d, flows, used, sysid):
    """Context page without saved positions. The system is a circle in the middle. Entities with more than two
    arrows go left and right: their arrows are horizontal, one lane each, ctx_pitch apart. Entities with two arrows
    or fewer go top and bottom: their arrows are vertical. Busiest first, and the arrows are balanced between the
    two sides. d["sides"] can fix a side: {"MBW": "top", "ENT": "bottom"}. The circle is just big enough for the
    busier side."""
    SIDES = ("left", "right", "top", "bottom")
    cnt = {e: sum(1 for f in flows if e in (f["from"], f["to"])) for e in used}
    hint = {e: v for e, v in d.get("sides", {}).items() if v in SIDES and e in used}
    ents = sorted(used, key=lambda e: (-cnt[e], e))
    def hgt(e): return max(70, ctx_pitch(flows, e) * cnt[e] + 20)
    def zone(e): return zone_of(m, e) if m.get("boundaries") else ""
    def gap(a, b): return CTX_GAP + (40 if zone(a) != zone(b) else 0)     # room for boundary boxes
    side = dict(hint)
    load = [sum(cnt[e] for e in side if side[e] == "left"), sum(cnt[e] for e in side if side[e] == "right")]
    for e in ents:                                                       # busiest first, lighter side
        if e not in side and cnt[e] > 2:
            i = 0 if load[0] <= load[1] else 1
            side[e] = ("left", "right")[i]; load[i] += cnt[e]
    n_top = sum(1 for e in side if side[e] == "top"); n_bot = sum(1 for e in side if side[e] == "bottom")
    for e in ents:                                                       # the small ones: top, then bottom
        if e not in side:
            if n_top <= n_bot: side[e] = "top"; n_top += 1
            else: side[e] = "bottom"; n_bot += 1
    lefts = [e for e in ents if side[e] == "left"]; rights = [e for e in ents if side[e] == "right"]
    tops = [e for e in ents if side[e] == "top"]; bots = [e for e in ents if side[e] == "bottom"]
    def total(col):
        return sum(hgt(e) for e in col) + sum(gap(col[k - 1], col[k]) for k in range(1, len(col)))
    R = max(90, max(total(lefts), total(rights)) / 2 + 16)
    top_h = max((hgt(e) for e in tops), default=0)
    cy = 60 + top_h + (CTX_RUN if tops else 0) + R
    cx = 60 + CTX_W + CTX_SIDE_GAP + R
    pos = {sysid: (cx - R, cy - R, 2 * R, 2 * R)}
    for col, x in ((lefts, 60), (rights, cx + R + CTX_SIDE_GAP)):
        cursor = cy - total(col) / 2
        for k, e in enumerate(col):
            if k: cursor += gap(col[k - 1], e)
            h = hgt(e); pos[e] = (x, cursor, CTX_W, h); cursor += h
    for group, top in ((tops, True), (bots, False)):
        for k, e in enumerate(group):
            h = hgt(e); x = cx - CTX_W / 2 + (k - (len(group) - 1) / 2) * (CTX_W + 60)
            pos[e] = (x, (cy - R - CTX_RUN - h) if top else (cy + R + CTX_RUN), CTX_W, h)
    return pos

def layout(m, d, flows):
    """Return {id: (x, y, w, h)}. A diagram's "positions" ({id: [x, y]}, top-left) win over the automatic layout."""
    if d.get("positions"):
        pos = {}
        for x, v in d["positions"].items():               # [x, y] or [x, y, w, h] (the context page stores its own sizes)
            px, py = v[0], v[1]
            w, h = (v[2], v[3]) if len(v) == 4 else size(m, d, x)
            pos[x] = (px, py, w, h)
        missing = {f[k] for f in flows for k in ("from", "to")} - set(pos)
        if missing: raise SystemExit(f"positions: no position for {', '.join(sorted(missing))} on '{diagram_title(m, d)}'")
        return pos
    procs = list(d["processes"])
    used = []
    for f in flows:
        for x in (f["from"], f["to"]):
            if x not in used and x not in d["processes"]: used.append(x)
    pos = {}
    if d["expands"] is None and len(procs) == 1:          # context: the system in the middle, entities around it
        return context_layout(m, d, flows, used, procs[0])
    # first guess: processes on a grid, entities on the sides, stores below, other processes on top
    cols = 1 if len(procs) <= 2 else 2 if len(procs) <= 6 else 3
    P = {}
    for i, p in enumerate(procs):
        r, c = divmod(i, cols); P[p] = [420 + c * 300, 220 + r * 260]
    ents = [x for x in used if kind(m, d, base(x)) == "entity"]
    for i, e in enumerate(ents): P[e] = [60 if i % 2 == 0 else 420 + cols * 300 + 100, 200 + (i // 2) * 200]
    sts = [x for x in used if kind(m, d, base(x)) == "store"]
    rows = math.ceil(len(procs) / cols)
    for i, s_ in enumerate(sts): P[s_] = [300 + i * 260, 220 + rows * 260 + (i % 2) * 90]
    for i, o in enumerate(x for x in used if kind(m, d, base(x)) == "offpage"): P[o] = [420 + i * 220, 40]
    nodes = list(P)
    W = {n: size(m, d, n) for n in nodes}
    links = {}
    for f in flows:
        if f["from"] in P and f["to"] in P and f["from"] != f["to"]:
            k = tuple(sorted((f["from"], f["to"]))); links[k] = links.get(k, 0) + 1
    # force-directed refinement (Fruchterman-Reingold, deterministic)
    K, T = 175.0, 120.0
    for it in range(400):
        disp = {n: [0.0, 0.0] for n in nodes}
        for i, a_ in enumerate(nodes):
            for b_ in nodes[i + 1:]:
                dx, dy = P[a_][0] - P[b_][0], P[a_][1] - P[b_][1]
                dist = max(math.hypot(dx, dy), 1.0)
                rep = K * K / dist
                if m.get("boundaries") and zone_of(m, a_) != zone_of(m, b_): rep *= 2.2
                disp[a_][0] += dx / dist * rep; disp[a_][1] += dy / dist * rep
                disp[b_][0] -= dx / dist * rep; disp[b_][1] -= dy / dist * rep
        zl = list(links.items())
        if m.get("boundaries"):
            for i, a_ in enumerate(nodes):
                for b_ in nodes[i + 1:]:
                    if zone_of(m, a_) and zone_of(m, a_) == zone_of(m, b_): zl.append(((a_, b_), 0.4))
        for (a_, b_), w in zl:
            dx, dy = P[a_][0] - P[b_][0], P[a_][1] - P[b_][1]
            dist = max(math.hypot(dx, dy), 1.0)
            att = dist * dist / K * (w if w < 1 else 1 + 0.3 * (w - 1))
            disp[a_][0] -= dx / dist * att; disp[a_][1] -= dy / dist * att
            disp[b_][0] += dx / dist * att; disp[b_][1] += dy / dist * att
        cx_ = sum(P[n][0] for n in nodes) / len(nodes); cy_ = sum(P[n][1] for n in nodes) / len(nodes)
        for n in nodes:                                      # gentle gravity keeps the page compact
            disp[n][0] -= (P[n][0] - cx_) * 0.6; disp[n][1] -= (P[n][1] - cy_) * 0.9
        for n in nodes:
            dx, dy = disp[n]; L = max(math.hypot(dx, dy), 1.0)
            P[n][0] += dx / L * min(L, T); P[n][1] += dy / L * min(L, T) * 0.8
        T = max(2.0, T * 0.985)
    for _ in range(60):                                     # keep room between shapes for the flow labels
        moved = False
        for i, a_ in enumerate(nodes):
            for b_ in nodes[i + 1:]:
                ox = (W[a_][0] + W[b_][0]) / 2 + 120 - abs(P[a_][0] - P[b_][0])
                oy = (W[a_][1] + W[b_][1]) / 2 + 90 - abs(P[a_][1] - P[b_][1])
                if ox > 0 and oy > 0:
                    moved = True
                    if ox < oy:
                        sgn = 1 if P[a_][0] >= P[b_][0] else -1
                        P[a_][0] += sgn * ox / 2; P[b_][0] -= sgn * ox / 2
                    else:
                        sgn = 1 if P[a_][1] >= P[b_][1] else -1
                        P[a_][1] += sgn * oy / 2; P[b_][1] -= sgn * oy / 2
        if not moved: break
    if m.get("boundaries"):                                 # keep other zones' shapes outside each zone box
        for _ in range(4):
            for zname in sorted({zone_of(m, n) for n in nodes} - {None}):     # sorted: the set order depends on the hash seed
                mem = [n for n in nodes if zone_of(m, n) == zname]
                x1 = min(P[n][0] - W[n][0] / 2 for n in mem) - 70; x2 = max(P[n][0] + W[n][0] / 2 for n in mem) + 70
                y1 = min(P[n][1] - W[n][1] / 2 for n in mem) - 70; y2 = max(P[n][1] + W[n][1] / 2 for n in mem) + 70
                for n in nodes:
                    if zone_of(m, n) == zname: continue
                    if x1 < P[n][0] + W[n][0] / 2 and P[n][0] - W[n][0] / 2 < x2 and y1 < P[n][1] + W[n][1] / 2 and P[n][1] - W[n][1] / 2 < y2:
                        if P[n][0] >= (x1 + x2) / 2: P[n][0] = x2 + W[n][0] / 2 + 10
                        else: P[n][0] = x1 - W[n][0] / 2 - 10
    for _ in range(6):                                      # no two elements may overlap: the zone and spread steps above can
        changed = False                                     # push one shape onto another (fuzz: a process over an entity)
        for i, a_ in enumerate(nodes):
            for b_ in nodes[i + 1:]:
                ox = (W[a_][0] + W[b_][0]) / 2 + 10 - abs(P[a_][0] - P[b_][0])
                oy = (W[a_][1] + W[b_][1]) / 2 + 10 - abs(P[a_][1] - P[b_][1])
                if ox > 0 and oy > 0:
                    if ox <= oy: P[b_][0] += ox if P[b_][0] >= P[a_][0] else -ox
                    else: P[b_][1] += oy if P[b_][1] >= P[a_][1] else -oy
                    changed = True
        if not changed: break
    minx = min(P[n][0] - W[n][0] / 2 for n in nodes); miny = min(P[n][1] - W[n][1] / 2 for n in nodes)
    for n in nodes:
        w, h = W[n]
        pos[n] = (round((P[n][0] - w / 2 - minx + 40) / 10) * 10, round((P[n][1] - h / 2 - miny + 80) / 10) * 10, w, h)
    return pos


LEGEND_TXT = {
    "pt": ("Legenda", "Processo", "Entidade externa", "Depósito de dados", "Fluxo de dados", "* elemento repetido",
           "Processo noutra página", "Fronteira de confiança", "Fluxo que cruza a fronteira"),
    "en": ("Key", "Process", "External entity", "Data store", "Data flow", "* element drawn twice",
           "Process on another page", "Trust boundary", "Flow crossing a boundary"),
    "ru": ("Обозначения", "Процесс", "Внешняя сущность", "Хранилище данных", "Поток данных", "* элемент повторён",
           "Процесс на другой странице", "Граница доверия", "Поток через границу"),
    "es": ("Leyenda", "Proceso", "Entidad externa", "Almacén de datos", "Flujo de datos", "* elemento repetido",
           "Proceso en otra página", "Límite de confianza", "Flujo que cruza el límite"),
    "fr": ("Légende", "Processus", "Entité externe", "Stock de données", "Flux de données", "* élément répété",
           "Processus sur une autre page", "Frontière de confiance", "Flux traversant la frontière"),
    "de": ("Legende", "Prozess", "Externe Entität", "Datenspeicher", "Datenfluss", "* Element wiederholt",
           "Prozess auf anderer Seite", "Vertrauensgrenze", "Fluss über die Grenze"),
    "it": ("Legenda", "Processo", "Entità esterna", "Archivio dati", "Flusso di dati", "* elemento ripetuto",
           "Processo in un'altra pagina", "Confine di fiducia", "Flusso che attraversa il confine"),
}

def legend_cells(m, x, y, copies, notation, kinds=("process", "entity", "store"), zones=False, crossing=False):
    """Key with only the symbols this page uses (visual.md)."""
    t = LEGEND_TXT.get(m.get("lang", "en"), LEGEND_TXT["en"])
    small = "fontSize=11;"
    txt = f"text;html=1;align=left;{small}"
    rows = [(f"text;html=1;align=left;fontStyle=1;{small}", t[0], x, y, 120, 18)]
    cy = y + 24
    def add_row(shape_style, w, h, label_, edge=None):
        nonlocal cy
        if edge: rows.append(("EDGE", edge, x, cy + 11, 26, 0))
        else: rows.append((shape_style, "", x, cy + (22 - h) / 2, w, h))
        rows.append((txt, label_, x + 34, cy + 1, 150, 20)); cy += 28
    if "process" in kinds:
        g = notation["process"].replace("fontSize=13;", "fontSize=9;").replace("fontSize=12;", "fontSize=9;").replace("aspect=fixed;", "")
        add_row(g, 26, 22 if m.get("notation") != "gane-sarson" else 18, t[1])
    if "entity" in kinds: add_row(notation["entity"].replace("fontSize=13;", ""), 26, 18, t[2])
    if "store" in kinds: add_row(notation["store"].replace("fontSize=13;", ""), 26, 14, t[3])
    if "offpage" in kinds: add_row(OFFPAGE, 26, 16, t[6])
    add_row(None, 0, 0, t[4], edge="endArrow=block;endFill=1;html=1;")
    if crossing: add_row(None, 0, 0, t[8], edge="endArrow=block;endFill=1;html=1;strokeColor=#b85450;")
    if zones: add_row(BOUNDARY.replace("strokeWidth=2;", "strokeWidth=1;dashPattern=4 3;"), 26, 16, t[7])
    if copies: rows.append((txt, t[5], x, cy, 170, 20)); cy += 24
    out = [f'<mxCell id="lg_box" value="" style="dfdLegend=1;rounded=0;html=1;fillColor=#ffffff;strokeColor=#bbbbbb;" vertex="1" parent="1">'
           f'<mxGeometry x="{x - 8}" y="{y - 6}" width="200" height="{cy - y + 10}" as="geometry"/></mxCell>']
    for i, (st, v, a, b, w, h) in enumerate(rows):
        if st == "EDGE":
            out.append(f'<mxCell id="lg{i}" value="" style="dfdLegend=1;{v}" edge="1" parent="1">'
                       f'<mxGeometry relative="1" as="geometry"><mxPoint x="{a}" y="{b:.0f}" as="sourcePoint"/>'
                       f'<mxPoint x="{a + w}" y="{b:.0f}" as="targetPoint"/></mxGeometry></mxCell>')
            continue
        out.append(f'<mxCell id="lg{i}" value="{xesc(v)}" style="dfdLegend=1;{st}" vertex="1" parent="1">'
                   f'<mxGeometry x="{a}" y="{b:.0f}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    return out

def to_drawio(m):
    notation = STYLE.get(m.get("notation", "yourdon"), STYLE["yourdon"])
    out = ['<mxfile host="dfd.py" type="device">']
    for di, d in enumerate(m["diagrams"]):
        title = diagram_title(m, d)
        flows = pin_copies(m, d) if d.get("positions") else split_heavy(m, d)
        # a flow from an element to itself has no line to draw (check reports it as R13); drawing it used to crash
        flows = [f for f in flows if base(f["from"]) != base(f["to"])]
        pos = layout(m, d, flows)
        copies = any("#" in x for x in pos)
        meta = []
        if di == 0:                                   # hidden: dictionary, stories, rules, system name (lossless import)
            keep = {k: m[k] for k in ("system", "dictionary", "stories", "rules", "profile", "physical", "ai") if m.get(k)}
            keep["lang"], keep["levels"], keep["notation"] = m.get("lang", "en"), m.get("levels", "neutral"), m.get("notation", "yourdon")
            meta = [f'<mxCell id="dfd_meta" value="{xesc(json.dumps(keep, ensure_ascii=False), {chr(34): "&quot;"})}" '
                    'style="dfdMeta=1;text;html=0;" vertex="1" parent="1" visible="0">'
                    '<mxGeometry x="0" y="0" width="10" height="10" as="geometry"/></mxCell>']
        cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>', *meta,
                 f'<mxCell id="t" value="{xesc(title, {chr(34): "&quot;"})}" style="{TITLE}" vertex="1" parent="1">'
                 f'<mxGeometry x="40" y="20" width="600" height="30" as="geometry"/></mxCell>']
        def cid(x): return "n_" + re.sub(r"\W", "_", x)
        intruders = 0; zone_rects = zone_outlines(m, pos)
        for bi, bd in enumerate(m.get("boundaries", [])):
            if bd.get("name") not in dict(zone_rects): continue
            x1, y1, x2, y2 = dict(zone_rects)[bd.get("name")]
            intruders += sum(1 for y, (qx, qy, qw, qh) in pos.items() if zone_of(m, y) != bd.get("name")
                             and qx < x2 and qx + qw > x1 and qy < y2 and qy + qh > y1)
            cells.append(f'<mxCell id="tb{bi}" value="{xesc(bd.get("name", "trust boundary"))}" style="{BOUNDARY}dfdZone=1;" vertex="1" parent="1">'
                         f'<mxGeometry x="{x1:.0f}" y="{y1:.0f}" width="{x2-x1:.0f}" height="{y2-y1:.0f}" as="geometry"/></mxCell>')
        for x, (px, py, w, h) in pos.items():
            k = kind(m, d, base(x)); dup = x != base(x) or any(y.startswith(x + "#") for y in pos)
            x0 = x; x = base(x)
            if k == "process":
                nm = d["processes"][x]
                val = (f"<b>{disp_pid(x)}</b><hr>{html.escape(nm)}" if m.get("notation") == "gane-sarson"
                       else (f"<b>{disp_pid(x)}</b><br>{html.escape(nm)}" if x != "0" or d["expands"] is not None
                             else html.escape(nm)))
                st = notation["process"]
            elif k == "entity":
                val, st = html.escape(m["entities"][x]) + (" *" if dup else ""), notation["entity"]
            elif k == "store":
                gs_div = 14 + 8 * len(x) if m.get("notation") == "gane-sarson" else 0    # x of the id/name divider
                val = (f"<b>{html.escape(x)}</b>" + "&nbsp;" * 5 + html.escape(m['stores'][x])
                       if gs_div else f"{html.escape(x)} {html.escape(m['stores'][x])}")
                if dup: val += " *"
                st = notation["store"]
            else:
                val, st = html.escape(label(m, x)), OFFPAGE
            st = st + f"dfdId={urllib.parse.quote(x0, safe='')};dfdKind={k};"        # lets import / sync keep ids and kinds
            cells.append(f'<mxCell id="{cid(x0)}" value="{xesc(val, {chr(34): "&quot;"})}" style="{st}" vertex="1" parent="1">'
                         f'<mxGeometry x="{px:.0f}" y="{py:.0f}" width="{w}" height="{h}" as="geometry"/></mxCell>')
            if k == "store" and gs_div:                     # Gane–Sarson: a real line between id and name
                cells.append(f'<mxCell id="{cid(x0)}_div" value="" style="endArrow=none;html=1;dfdDeco=1;" edge="1" parent="1">'
                             f'<mxGeometry relative="1" as="geometry"><mxPoint x="{px + gs_div:.0f}" y="{py:.0f}" as="sourcePoint"/>'
                             f'<mxPoint x="{px + gs_div:.0f}" y="{py + h:.0f}" as="targetPoint"/></mxGeometry></mxCell>')
        if True:                                        # every page: exact ports + placed labels
            geo = page_geometry(m, d, pos, flows)
            P = page_problems(geo, pos)
            d["_metrics"] = page_metrics(geo, pos, P)
            d["_metric_flows"] = metric_flows(P)
            if m.get("boundaries"):
                d["_metrics"]["zone_intruders"] = intruders
                def _through(e, zn, r):                    # passes through a zone none of its ends belongs to
                    if zn in (zone_of(m, e["a"]), zone_of(m, e["b"])): return False
                    return _seg_box(e["p0"], e["p1"], r)
                d["_metrics"]["flows_through_zones"] = sum(1 for e in geo for zn, r in zone_rects if _through(e, zn, r))
                d["_metrics"]["labels_on_zone_lines"] = sum(1 for e in geo for zn, r in zone_rects
                                                            if _box_on_outline(e["lab"]["box"], r))
            for ei, e in enumerate(geo, 1):
                f = e["flow"]; a, b = e["a"], e["b"]
                (x0, y0), (x1, y1) = e["p0"], e["p1"]
                pa, pb = pos[a], pos[b]
                port_style = (f"exitX={(x0 - pa[0]) / pa[2]:.3f};exitY={(y0 - pa[1]) / pa[3]:.3f};exitDx=0;exitDy=0;exitPerimeter=0;"
                              f"entryX={(x1 - pb[0]) / pb[2]:.3f};entryY={(y1 - pb[1]) / pb[3]:.3f};entryDx=0;entryDy=0;entryPerimeter=0;")
                st_e = EDGE + port_style + ("strokeColor=#b85450;" if crosses(m, f) else "") + flow_attr_style(f) + ("dashed=1;dfdControl=1;" if f.get("control") else "")
                lab = e["lab"]
                val = xesc(e["text"], {chr(34): "&quot;"}).replace("\n", "&#10;")
                cells.append(f'<mxCell id="e{ei}" value="{val}" style="{st_e}" edge="1" parent="1" source="{cid(a)}" target="{cid(b)}">'
                             f'<mxGeometry x="{lab["t"]:.2f}" relative="1" as="geometry">'
                             f'<mxPoint x="{lab["off"][0]:.0f}" y="{lab["off"][1]:.0f}" as="offset"/></mxGeometry></mxCell>')
        if pos and m.get("legend", True):                  # key + version line (C4 / Azure diagram guidance)
            right = max(b_[0] + b_[2] for b_ in pos.values())
            bottom = max(b_[1] + b_[3] for b_ in pos.values())
            kinds_ = {kind(m, d, base(x)) for x in pos}
            zones_ = any(zone_of(m, x) for x in pos) and bool(m.get("boundaries"))
            crossing_ = any(crosses(m, f) for f in d["flows"])
            cells += legend_cells(m, round(right + 60), 90, copies, notation, kinds_, zones_, crossing_)
            stamp = m.get("version") or ""
            foot = " · ".join(dict.fromkeys(x for x in (m.get("system", ""), title, stamp) if x))
            cells.append(f'<mxCell id="foot" value="{xesc(foot)}" style="dfdLegend=1;text;html=1;align=left;fontSize=10;fontColor=#777777;" '
                         f'vertex="1" parent="1"><mxGeometry x="40" y="{round(bottom + 30)}" width="700" height="18" as="geometry"/></mxCell>')
        if copies and not m.get("legend", True):
            note = {"pt": "* elemento repetido para evitar cruzamentos", "en": "* element drawn more than once to avoid crossing lines",
                    "ru": "* элемент нарисован повторно, чтобы линии не пересекались"}[m.get("lang", "en") if m.get("lang") in ("pt", "en", "ru") else "en"]
            cells.append(f'<mxCell id="dupnote" value="{xesc(note)}" style="text;html=1;align=left;fontSize=11;fontColor=#666666;" '
                         f'vertex="1" parent="1"><mxGeometry x="40" y="50" width="420" height="20" as="geometry"/></mxCell>')
        out.append(f'<diagram id="p{di}" name="{xesc(title, {chr(34): "&quot;"})}"><mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" '
                   f'guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1169" '
                   f'pageHeight="827" math="0" shadow="0"><root>' + "".join(cells) + '</root></mxGraphModel></diagram>')
    out.append("</mxfile>")
    return "\n".join(out)

def zone(m, x):
    for b in m.get("boundaries", []):
        if x in b.get("members", []): return b.get("name")
    return None

def crosses(m, f):
    """True when a flow crosses a trust boundary (only if the model declares boundaries)."""
    return bool(m.get("boundaries")) and zone_of(m, f["from"]) != zone_of(m, f["to"])

# ----------------------------------------------------------------- tables for reports and reviews

TABLE_T = {
    "pt": ("Dicionário de dados", "Nome", "Composição", "Tipo", "Matriz CRUD (processo × depósito)", "Processo",
           "Lista de eventos (rascunho - confirmar)", "Evento / gatilho", "Tipo", "Resposta (processo)", "Saídas",
           "fluxo", "depósito", "externo", "temporal?", "C = cria, R = lê, U = atualiza, D = apaga/arquiva, W = escreve (C ou U: confirmar)",
           "Nenhum processo apaga ou arquiva {s}: quanto tempo se guardam os dados?", "Nenhum processo usa",
           "resposta? (a um pedido deste processo: não é um evento)"),
    "en": ("Data dictionary", "Name", "Composition", "Kind", "CRUD matrix (process × store)", "Process",
           "Event list (draft - confirm)", "Event / trigger", "Type", "Response (process)", "Outputs",
           "flow", "store", "external", "temporal?", "C = create, R = read, U = update, D = delete/archive, W = write (C or U: confirm)",
           "No process deletes or archives {s}: how long is the data kept?", "No process uses",
           "reply? (to this process's own request: not an event)"),
    "ru": ("Словарь данных", "Имя", "Состав", "Тип", "Матрица CRUD (процесс × хранилище)", "Процесс",
           "Список событий (черновик - проверить)", "Событие / триггер", "Тип", "Ответ (процесс)", "Выходы",
           "поток", "хранилище", "внешнее", "по времени?", "C = создаёт, R = читает, U = изменяет, D = удаляет/архивирует, W = пишет (C или U: уточнить)",
           "Ни один процесс не удаляет и не архивирует {s}: сколько хранятся данные?", "Не используется процессами",
           "ответ? (на запрос этого процесса: не событие)"),
}
REQUEST = re.compile(r" (request|query|prompt|pedido|consulta|solicita\w*|requisi\w*|запрос|заявка на|inquiry|enquiry|lookup) ")

OP_HINT = [("C", r"\b(new|novo|nova|novos|novas|nov[ыо]|создан|registo novo|inscri)"),
           ("D", r"\b(cancel|delete|remov|apag|elimin|arquiv|archiv|purge|удал|архив|отмен)"),
           ("U", r"\b(updat|atualiz|alter|status|estado|changed|измен|обновл)")]

def crud_op(f, write):
    if f.get("op"): return str(f["op"]).upper()
    if not write: return "R"
    n = norm(f.get("name", ""))
    for op, rx in OP_HINT:
        if re.search(rx, n): return op
    return "W"

def to_tables(m):
    out = []
    t = TABLE_T.get(m.get("lang"), TABLE_T["en"])
    # dictionary
    out += [f"## {t[0]}", "", f"| {t[1]} | {t[2]} | {t[3]} |", "|---|---|---|"]
    names = {}
    for d in m["diagrams"]:
        for f in d["flows"]:
            if f.get("name"):                      # store flows carry data too: they belong in the dictionary
                names.setdefault(f["name"], t[11])
    for v in m["stores"].values(): names[v] = t[12]
    for k in m["dictionary"]: names.setdefault(k, "")
    for n in sorted(names, key=norm):
        comp = next((v for k, v in m["dictionary"].items() if norm(k) == norm(n)), "?")
        out.append(f"| {n} | {comp.replace('|', chr(92) + '|')} | {names[n]} |")
    # CRUD, from the leaf processes
    ops = {}
    for f in flatten(m):
        a, b = f["from"], f["to"]
        if kind_any(m, a) == "process" and b in m["stores"]: ops.setdefault((a, b), set()).add(crud_op(f, True))
        if kind_any(m, b) == "process" and a in m["stores"]: ops.setdefault((b, a), set()).add(crud_op(f, False))
    stores = list(m["stores"])
    procs = sorted({p for p, _ in ops}, key=lambda p: [int(x) for x in p.split(".")] if p.replace(".", "").isdigit() else [0])
    if procs:
        order = "CRUDW"
        out += ["", f"## {t[4]}", "", t[15], "",
                "| " + t[5] + " | " + " | ".join(f"{s_} {m['stores'][s_]}" for s_ in stores) + " |",
                "|---" * (len(stores) + 1) + "|"]
        for p in procs:
            out.append(f"| {label(m, p)} | " + " | ".join("".join(sorted((c for c in ops.get((p, s_), "") if c in order), key=order.index)) for s_ in stores) + " |")
        empty = [s_ for s_ in stores if not any((p, s_) in ops for p in procs)]
        if empty: out.append(f"\n{t[17]}: {', '.join(empty)}")
        for s_ in stores:
            if s_ not in empty and not any("D" in ops.get((p, s_), ()) for p in procs):
                out.append("\n" + t[16].format(s=f"{s_} {m['stores'][s_]}"))
    # events: one row per trigger (each inbound entity flow), plus one per process that only reads stores
    d0 = next((d for d in m["diagrams"] if d["expands"] == "0"), None) or (m["diagrams"][0] if flat(m) else None)
    if d0:
        out += ["", f"## {t[6]}", "", f"| {t[7]} | {t[8]} | {t[9]} | {t[10]} |", "|---|---|---|---|"]
        for p, nm in d0["processes"].items():
            outs = "; ".join(f"{f['name']} → {m['entities'][f['to']]}" for f in d0["flows"] if f["from"] == p and f["to"] in m["entities"]) or "—"
            trig = [f for f in d0["flows"] if f["to"] == p and f["from"] in m["entities"]]
            for f in trig:
                sent = [g for g in d0["flows"] if g["from"] == p and g["to"] == f["from"]]
                asked = any(REQUEST.search(" " + norm(g.get("name", "")) + " ") for g in sent) or (sent and (ai_kind(m, f["from"]) or
                        re.search(r"\b(provider|gateway|bank|banco|api|service|servico|system|sistema|fornecedor|authority|autoridade|"
                                  r"провайдер|банк|сервис|система)\b", norm(m["entities"][f["from"]]))))
                typ = t[18] if asked else t[13]                      # an answer to this process's own request is no event
                out.append(f"| {m['entities'][f['from']]}: {f['name']} | {typ} | {label(m, p)} | {outs} |")
            if not trig:
                out.append(f"| ? | {t[14]} | {label(m, p)} | {outs} |")
    return "\n".join(out) + "\n"

STRIDE = {"entity": "S R", "process": "S T R I D E", "store": "T R I D", "flow": "T I D"}

LINDDUN = {"entity": "L I U", "process": "L I N D Di C", "store": "L I N D Di C", "flow": "L I N D Di C"}

def data_classes(m):
    """Data classes resting in each store: the classes of every flow that writes it (engineer mode)."""
    out = {}
    for f in flatten(m):
        if f["to"] in m["stores"] and f.get("data"): out.setdefault(f["to"], set()).add(str(f["data"]))
    return out

def threat_candidates(m, f):
    """Concrete starting points from the flow's annotations; the analyst confirms or drops each one."""
    t = []
    if f.get("encrypted") is False or (plain_protocol(f) and f.get("encrypted") is not True):
        t.append("I: readable in transit (plaintext" + (f", {f['protocol']}" if plain_protocol(f) else "") + ")"
                 + (f" - carries {f['data']}" if f.get("data") else ""))
        t.append("T: can be changed on the way (no TLS, no signature?)")
    if no_auth(f) and kind_any(m, f["from"]) == "entity":
        t.append(f"S: anyone can pretend to be {label(m, f['from'])} (" + (f"auth: {f['auth']}" if f.get("auth") else "no auth noted") + ")")
    if no_auth(f) and kind_any(m, f["to"]) == "entity":
        t.append(f"T/S: can {label(m, f['to'])} tell a real '{f.get('name', '')}' from a forged one (commands, actuators, payments)?")
    if kind_any(m, f["from"]) == "entity" and kind_any(m, f["to"]) == "process":
        t.append(f"T: untrusted input - validated where it enters {label(m, f['to'])}?")
    if kind_any(m, f["to"]) == "entity" and f.get("data"): t.append(f"I: {f['data']} leaves to {label(m, f['to'])} - needed? minimised?")
    t.append("D: what if it stops or floods?")
    return "; ".join(t)

AI_KINDS = ("llm", "agent", "retrieval")

def ai_kind(m, x):
    return (m.get("ai") or {}).get(base(x))

def ai_candidates(m, x):
    """OWASP Top 10 for LLM Applications (2025) starting points for an element marked in "ai"."""
    k = ai_kind(m, x)
    if not k: return ""
    fl = flatten(m)
    ins = [f for f in fl if f["to"] == x]; outs = [f for f in fl if f["from"] == x]
    t = []
    if k == "llm" and kind_any(m, x) == "entity":                      # an outside model provider
        sent = sorted({str(f["data"]) for f in fl if f["to"] == x and f.get("data")})
        t = ["LLM03 supply chain (model/provider)", "provider retention of prompts (zero-retention? DPA? region?)"]
        if sent: t.append("LLM02 " + ", ".join(sent) + " sent to the provider - minimised? redacted?")
        t.append("LLM10 unbounded consumption (cost, rate limits)")
        return "; ".join(t)
    if k in ("llm", "agent"):
        people = sorted({label(m, src) for ag_, _, src, path in untrusted_writes_all(m, x) if not ai_kind(m, src) and len(path) <= 3}
                        | {label(m, f["from"]) for f in ins if kind_any(m, f["from"]) == "entity" and not ai_kind(m, f["from"])})
        if people: t.append("LLM01 direct prompt injection from " + ", ".join(people))
        if any(kind_any(m, f["from"]) in ("store", "process") or ai_kind(m, f["from"]) for f in ins):
            t.append("LLM01 indirect injection through retrieved/tool/model content")
        if any(f.get("data") for f in ins): t.append("LLM02 sensitive data in prompts/outputs (" + ", ".join(sorted({str(f['data']) for f in ins if f.get('data')})) + ")")
        if any(kind_any(m, f["to"]) in ("process", "store") for f in outs): t.append("LLM05 improper output handling: model output used downstream unchecked")
        t += ["LLM07 system prompt leakage", "LLM10 unbounded consumption (cost, rate limits)"]
        readers = sorted({label(m, f["to"]) for f in outs if kind_any(m, f["to"]) == "entity" and not ai_kind(m, f["to"])})
        if readers: t.append("LLM09 misinformation reaching " + ", ".join(readers))
    if k == "agent":
        w = [f for f in outs if ai_kind(m, f["to"]) is None and (kind_any(m, f["to"]) == "store" and not append_only(m, f["to"])
             or kind_any(m, f["to"]) == "process" and any(g["from"] == f["to"] and (kind_any(m, g["to"]) == "entity" or
                 kind_any(m, g["to"]) == "store" and not append_only(m, g["to"])) for g in fl))]
        if w: t.append("LLM06 excessive agency: writes/calls " + ", ".join(sorted({label(m, f['to']) for f in w})) + " - least privilege? human approval?")
    if k == "llm" and kind_any(m, x) == "entity":
        t += ["LLM03 supply chain (model/provider)", "provider retention of prompts (zero-retention? DPA? region?)"]
    if k == "retrieval":
        t += ["LLM08 vector/embedding weaknesses (access control per document, inversion)"]
        if any(kind_any(m, f["from"]) == "entity" or ai_kind(m, f["from"]) for f in ins): t.append("LLM04 poisoning: who can write what gets retrieved?")
    return "; ".join(t)

def append_only(m, x):
    """Audit/log stores only get appended to: writing there is a control, not a risky action."""
    return x in (m.get("append_only") or []) or (x in m["stores"] and bool(re.search(
        r"\b(log|logs|audit|auditoria|registo de acessos|journal|журнал|аудит)\b", norm(m["stores"][x]))))

def untrusted_writes_all(m, agent):
    """Sources reaching this llm/agent element (writes or not): used for the direct-injection candidate."""
    fl = flatten(m); out, stack = [], [(agent, [], frozenset([agent]))]
    while stack and len(out) < 40:
        node, path, on_path = stack.pop()
        for f in fl:
            if f["to"] != node or f.get("validated") or f.get("human_approval"): continue
            src = f["from"]
            if kind_any(m, src) == "entity": out.append((agent, None, src, [f.get("name", "")] + path))
            elif kind_any(m, src) == "process" and src not in on_path and len(path) < 6:
                stack.append((src, [f.get("name", "")] + path, on_path | {src}))
    return out

def untrusted_writes(m):
    """Own check (taint path): content from an external entity reaches an agent that writes a store or calls a
    process, with no flow on the way marked "human_approval" or "validated". Returns (agent, target, source, path)."""
    fl = flatten(m)
    agents = [x for x, k in (m.get("ai") or {}).items() if k == "agent"]
    out = []
    for ag in agents:
        def side_effect(x):                               # a store, or a tool process that changes a store / tells someone
            if kind_any(m, x) == "store": return not append_only(m, x)
            return kind_any(m, x) == "process" and any(g["from"] == x and (kind_any(m, g["to"]) == "entity" or
                   kind_any(m, g["to"]) == "store" and not append_only(m, g["to"])) for g in fl)
        writes = [f for f in fl if f["from"] == ag and side_effect(f["to"]) and not f.get("human_approval") and ai_kind(m, f["to"]) is None]
        if not writes: continue
        # walk backwards from the agent to entities, stopping at flows marked validated / human_approval
        found, stack = [], [(ag, [], frozenset([ag]))]
        while stack and len(found) < 40:
            node, path, on_path = stack.pop()
            for f in fl:
                if f["to"] != node or f.get("validated") or f.get("human_approval"): continue
                src = f["from"]
                if kind_any(m, src) == "entity":
                    found.append((src, [f.get("name", "")] + path))
                elif src not in on_path and len(path) < 6 and src != ag:
                    stack.append((src, [f.get("name", "")] + path, on_path | {src}))
        uniq = list(dict.fromkeys((src, tuple(p_)) for src, p_ in found))
        for w in writes:
            for src, path in uniq: out.append((ag, w, src, list(path)))
    return out

def privacy_flow(m, f):
    """LINDDUN for one flow: personal data seen by the receiver, and whether it leaves the boundary."""
    t = []
    if f.get("data"): t.append(f"Di/D: {f['data']} reaches {label(m, f['to'])} - needed there? minimised, pseudonymised?")
    if crosses(m, f): t.append("C: data leaves the boundary - processor, country, transfer rule?")
    if f.get("encrypted") is False: t.append("D: readable in transit - someone can see who sends what")
    return "; ".join(t)

def privacy_candidates(m, kind, x, cls=None):
    """LINDDUN starting points (candidates to confirm or drop), the privacy twin of threat_candidates."""
    t = []
    if kind == "entity":
        t.append("U: does the person know what is collected, why and for how long (notice)?")
        t.append("C: is there a legal basis, a processor agreement and a transfer rule for this party?")
    elif kind == "store":
        if cls: t.append(f"L: can records in this store be linked to a person across other stores (same id, same time)? ({cls})")
        t.append("C: retention period and deletion - does anything keep copies (backups, logs, caches)?")
    elif kind == "process":
        t.append("N/D: can a user's action be traced back to them, and is that needed?")
    return "; ".join(t)

def to_stride(m, privacy=False, all_flows=False):
    """Threat-model worksheet: every leaf element + every leaf flow crossing a trust boundary, with candidate threats."""
    cats = LINDDUN if privacy else STRIDE
    head = "LINDDUN to consider" if privacy else "STRIDE to consider"
    out = [f"| # | Element | Kind | Zone | Data | {head} | Threat (candidates: confirm or drop) | Mitigation | Owner / work item |",
           "|---|---|---|---|---|---|---|---|---|"]
    i = 0
    cls = data_classes(m)
    has_log = any(re.search(r"(log|audit|registo de acessos|журнал)", norm(n)) for n in m["stores"].values())
    for e, n in m["entities"].items():
        i += 1
        thr = "" if has_log or privacy else "R: no audit-log store - can their actions be proven later?"
        if ai_kind(m, e) and not privacy: thr = "; ".join(x for x in (thr, ai_candidates(m, e)) if x)
        if privacy: thr = privacy_candidates(m, "entity", e)
        out.append(f"| {i} | {n} | entity | {zone_of(m, e) or '-'} | | {cats['entity']} | {thr} | | |")
    expanded = {d["expands"] for d in m["diagrams"] if d["expands"] is not None}
    for d in m["diagrams"]:
        for p, n in d["processes"].items():
            if p in expanded: continue
            i += 1
            ai_ = ai_candidates(m, p) if not privacy else privacy_candidates(m, "process", p)
            out.append(f"| {i} | {label(m, p)}{' (' + ai_kind(m, p) + ')' if ai_kind(m, p) else ''} | process | {zone_of(m, p) or '-'} | | {cats['process']} | {ai_} | | |")
    for s_, n in m["stores"].items():
        i += 1
        c_ = ", ".join(sorted(cls.get(s_, ())))
        thr = f"I/T: {c_} at rest - encrypted? who can read it? backups?" if c_ else ""
        if ai_kind(m, s_) and not privacy: thr = "; ".join(x for x in (thr, ai_candidates(m, s_)) if x)
        if privacy: thr = privacy_candidates(m, "store", s_, c_)
        out.append(f"| {i} | {s_} {n} | store | {zone_of(m, s_) or '-'} | {c_} | {cats['store']} | {thr} | | |")
    for f in flatten(m):
        if not crosses(m, f) and not all_flows: continue
        i += 1
        out.append(f"| {i} | {label(m, f['from'])} → {label(m, f['to'])}: {flow_text(f, ' ')} | flow{' (crosses boundary)' if crosses(m, f) else ''} | "
                   f"{zone_of(m, f['from']) or '-'} → {zone_of(m, f['to']) or '-'} | {f.get('data', '')} | {cats['flow']} | "
                   f"{threat_candidates(m, f) if not privacy else privacy_flow(m, f)} | | |")
    tp = {}
    for ag, w, src, path in untrusted_writes(m):
        tp.setdefault((ag, w["to"], w.get("name")), []).append(f"{label(m, src)} → " + " → ".join(path))
    for (ag, tgt, wn), paths in tp.items():
        out.append(f"\nTaint paths to agent {label(m, ag)}, which sends '{wn}' to {label(m, tgt)} (LLM01 + LLM06 together):\n"
                   + "\n".join(f"- {p_}" for p_ in paths)
                   + "\nAdd validation or human approval on the way (mark the flow \"validated\" / \"human_approval\") or narrow the agent's permissions.")
    if not m.get("boundaries"):
        out.append("\nNo trust boundaries declared: add \"boundaries\" to the model to list the flows that cross them.")
    if privacy:
        out.append("\nLINDDUN: Linking, Identifying, Non-repudiation, Detecting, Data disclosure, Unawareness, Non-compliance "
                   "(element mapping of the classic LINDDUN table; check linddun.org for the current version).")
    return "\n".join(out) + "\n"

# ----------------------------------------------------------------- mermaid output

def to_mermaid(m):
    parts = []
    def mid(x): return "n_" + re.sub(r"\W", "_", x)          # prefix: ids like end/style/graph are Mermaid keywords
    def q(s): return s.replace('"', "'")
    for d in m["diagrams"]:
        lines = [f"### {diagram_title(m, d)}", "", "```mermaid", "flowchart LR"]
        used = []
        for f in d["flows"]:
            for x in (f["from"], f["to"]):
                if x not in used: used.append(x)
        nodes = list(d["processes"]) + [u for u in used if u not in d["processes"]]
        for bi, bd in enumerate(m.get("boundaries", [])):
            mem = [x for x in nodes if x in bd.get("members", [])]
            if mem:
                lines.append(f'    subgraph TB{bi}["{q(bd.get("name", "trust boundary"))}"]')
                lines += [f"        {mid(x)}" for x in mem]
                lines.append("    end")
                lines.append(f"    style TB{bi} fill:none,stroke:#b85450,stroke-dasharray:6 4")
        for x in nodes:
            k = kind(m, d, x)
            if k == "process":
                txt = d["processes"][x] if d["expands"] is None else f"{disp_pid(x)} {d['processes'][x]}"
                gs = m.get("notation") == "gane-sarson"
                lines.append(f'    {mid(x)}("{q(txt)}")' if gs else f'    {mid(x)}(("{q(txt)}"))')
            elif k == "entity": lines.append(f'    {mid(x)}["{q(m["entities"][x])}"]')
            elif k == "store":
                lines.append(f'    {mid(x)}[/"{q(x + " | " + m["stores"][x])}"/]' if m.get("notation") == "gane-sarson"
                             else f'    {mid(x)}[("{q(x + " " + m["stores"][x])}")]')
            elif k == "offpage": lines.append(f'    {mid(x)}{{{{"{q(label(m, x))}"}}}}')
        for f in d["flows"]:
            nm = flow_text(f, " ")
            lines.append(f'    {mid(f["from"])} -->|"{q(nm)}"| {mid(f["to"])}' if nm else f'    {mid(f["from"])} --> {mid(f["to"])}')
        lines += ["```", ""]
        parts.append("\n".join(lines))
    parts.append("_Mermaid has no DFD shapes: processes, stores and entities are approximated; the .drawio is the exact drawing._\n")
    return "\n".join(parts)

# ----------------------------------------------------------------- draw.io import

def not_utf8(path):
    """True when the file is not UTF-8 text (saved as Latin-1 or Windows-1252): its bytes do not decode as UTF-8,
    or its XML declaration names another encoding. draw.io files usually have no declaration, so the bytes decide."""
    try:
        with open(path, "rb") as f: raw = f.read()
    except OSError:
        return False
    body = raw[3:] if raw.startswith(b"\xef\xbb\xbf") else raw
    decl = re.match(rb"\s*<\?xml[^>]*?encoding=[\"']([\w.-]+)", body)
    if decl and decl.group(1).decode("ascii").lower() not in ("utf-8", "utf8"): return True
    try:
        body.decode("utf-8")
    except UnicodeDecodeError:
        return True
    return False

def read_pages(path):
    try:
        tree = ET.parse(path)
    except FileNotFoundError:
        raise SystemExit(f"no such file: {path}")
    except (ET.ParseError, OSError) as e:
        if isinstance(e, ET.ParseError) and not_utf8(path):
            raise SystemExit(msg("read.utf8", "en", path=path, e=e))         # no language is known before the file is read: English
        raise SystemExit(f"{path}: not a readable draw.io file ({e})")
    root = tree.getroot()
    if root.tag == "mxGraphModel":
        return [("Page-1", root)]
    pages = []
    for dg in root.iter("diagram"):
        gm = dg.find("mxGraphModel")
        if gm is None and (dg.text or "").strip():
            raw = zlib.decompress(base64.b64decode(dg.text.strip()), -15).decode("utf-8")
            gm = ET.fromstring(urllib.parse.unquote(raw))
        if gm is not None:
            pages.append((dg.get("name", f"Page-{len(pages)+1}"), gm))
    return pages

def classify(style, value, gs=False):
    s = style or ""
    if s == "group" or s.startswith("group;"): return "group"
    if "dfdZone=1" in s: return "zone"
    if s.startswith("edgeLabel"): return "edgelabel"
    if s.startswith("text;") or "strokeColor=none" in s and "fillColor=none" in s: return "text"
    if any(k in s for k in ("partialRectangle", "datastore", "dataStorage", "cylinder", "shape=table", "internalStorage")):
        return "store"
    if "rhombus" in s or "shape=hexagon" in s: return "flowchart"
    if "ellipse" in s or "shape=process" in s or "doubleEllipse" in s: return "process"
    if "swimlane" in s or "shape=umlLifeline" in s: return "process"
    if "rounded=1" in s and re.match(r"^\s*(P?\d+(\.\d+)*)", value or ""): return "process"
    if re.match(r"^\s*(D|DS|M|F|T)\d+\s*([|:\-–]|\s)", value or ""): return "store_label"   # 'D1 | Pedidos' as a plain box
    if PLAIN_GS_PROCESS.match(value or "") or (gs and PLAIN_GS_ONELINE.match(value or "")):
        return "process"   # hand-drawn Gane-Sarson: plain box, number first ('1<br>Оформить', or '1 Receber pedido' when the notation is forced)
    return "entity"

TERMINATOR = re.compile(r"^\s*(in[ií]cio|fim|start|end|begin|stop|inicio|fin|comienzo|d[ée]but|anfang|ende|inizio|fine|начало|конец)\s*$", re.I)
PLAIN_GS_PROCESS = re.compile(r"^\s*P?\d+(\.\d+)*\s*\n\S")
PLAIN_GS_ONELINE = re.compile(r"^\s*P?\d+(\.\d+)*[\s.:-]+\S")

PID = re.compile(r"^\s*P?(\d+(?:\.\d+)*)\.?\s*[-:–]?\s*(.*)$", re.S)

def sync_positions(m_raw, path):
    """Own method: the user may drag shapes in draw.io; read their new places back into the model's "positions"
    (cells written by dfd.py carry dfdId). Returns {diagram index: positions} and notes on what could not be matched."""
    out, notes = {}, []
    pages = read_pages(path)
    if len(pages) != len(m_raw["diagrams"]):
        notes.append(f"the file has {len(pages)} pages, the model {len(m_raw['diagrams'])} diagrams: matched in order")
    for di, (name, gm) in enumerate(pages[:len(m_raw["diagrams"])]):
        pos = {}
        for c in gm.iter("mxCell"):
            x = style_val(c.get("style"), "dfdId")
            g = c.find("mxGeometry")
            if x and g is not None and c.get("vertex") == "1":
                pos[x] = [round(float(g.get("x", 0))), round(float(g.get("y", 0)))]
        if not pos:
            notes.append(f"page '{name}': no shapes written by dfd.py (no dfdId): use import instead"); continue
        out[di] = pos
    return out, notes

def guess_label_lang(labels):
    """Own vote over every label, not over one joined text: a page with few words still shows its language in its
    accents, its function words and its verb forms ('Registar encomenda'). Returns (lang, votes for that lang)."""
    votes = {"ru": 0, "pt": 0, "en": 0}
    for lab in labels:
        words = [norm(w) for w in (lab or "").split() if w]
        if not words: continue
        if re.search(r"[а-яё]", lab, re.I): votes["ru"] += 1
        elif re.search(r"[çãõáéíóúâêô]|\b(de|do|da|dos|das|para|n[íi]vel|diagrama)\b", lab, re.I): votes["pt"] += 1
        elif re.search(r"\b(the|of|and|to|with|for)\b", lab, re.I) or (len(words) > 1 and words[0] in VERB_EN): votes["en"] += 1
        elif len(words) > 1 and looks_like_verb(lab, "pt"): votes["pt"] += 1
    best = max(votes, key=lambda k: (votes[k], k == "en"))          # ties go to en, the default
    return best, votes[best]

def page_parent(processes):
    """The process that a decomposition page expands, from the numbers of its processes: the common prefix of its
    dotted numbers (3.1, 3.2 -> 3). An undotted number next to dotted ones is a reference to a process of another
    page, so it does not count. Without dotted numbers the page is a decomposition of 0; numbers that do not
    agree (2.1 and 3.1 on one page) also fall back to 0, which the checker then reports."""
    nums = [p for p in processes if not p.startswith("?")]
    dotted = [p for p in nums if "." in p]
    parents = {p.rsplit(".", 1)[0] for p in dotted} if dotted else {"0"}
    return parents.pop() if len(parents) == 1 else "0"

def import_drawio(paths, notation=None):
    notes = []
    m = {"system": "", "lang": "pt", "levels": "context-is-0", "notation": "yourdon",
         "entities": {}, "stores": {}, "dictionary": {}, "diagrams": []}
    ent_by_name, store_by_name = {}, {}
    gane_votes = 0
    meta_found = {}
    pages = []
    for p in paths:
        for name, gm in read_pages(p):
            pages.append((f"{p.split('/')[-1]}:{name}", gm))
    for pname, gm in pages:
        cells = {}
        for c in gm.iter("mxCell"):
            k_ = c.get("id")
            if k_ in cells:
                notes.append(f"{pname}: two shapes share the cell id '{k_}' (copy-paste between files?): arrows to it are ambiguous;"
                             " re-create one of them in draw.io")
                n_ = 2
                while f"{k_}~{n_}" in cells: n_ += 1
                k_ = f"{k_}~{n_}"
            cells[k_] = c
        geo = {}
        def _origin(cid_):
            ox = oy = 0.0; seen_ = set()
            par = cells.get(cid_, {}).get("parent")
            while par in cells and par not in seen_ and cells[par].get("vertex") == "1":   # children: geometry is relative to the parent
                seen_.add(par); pg = cells[par].find("mxGeometry")
                if pg is not None: ox += float(pg.get("x", 0)); oy += float(pg.get("y", 0))
                par = cells[par].get("parent")
            return ox, oy
        for cid, c in cells.items():
            g = c.find("mxGeometry")
            if g is not None and c.get("vertex") == "1":
                ox_, oy_ = _origin(cid)
                geo[cid] = (float(g.get("x", 0)) + ox_, float(g.get("y", 0)) + oy_, float(g.get("width", 0)), float(g.get("height", 0)))
        verts, texts, edges, elabels = {}, {}, {}, {}
        for cid, c in cells.items():
            if any(k_ in (c.get("style") or "") for k_ in ("dfdLegend=1", "dfdDeco=1", "dfdTitle=1")): continue   # key, footer, dividers, title
            if "dfdMeta=1" in (c.get("style") or ""):
                try: meta_found.update(json.loads(c.get("value", "")))
                except ValueError: pass
                continue
            val = strip_html(c.get("value", ""))
            if c.get("edge") == "1":
                edges[cid] = c
            elif c.get("vertex") == "1":
                k = classify(c.get("style"), val, notation == "gane-sarson")
                own_k = style_val(c.get("style"), "dfdKind")
                if own_k in ("process", "entity", "store") and k not in ("zone", "group"): k = own_k   # written by dfd.py
                # a box written by dfd.py as an off-page reference is a reference to a process drawn on another page:
                # it is not one of this page's own processes (counting it made the page look like a child of 0)
                if own_k == "offpage" and style_val(c.get("style"), "dfdId"): k = "offpage"
                elif own_k == "offpage": k = "process"
                mm = PID.match(val)
                if k == "flowchart" and mm and re.search(r"[^\W\d_]", mm.group(2)):   # a numbered label is a process whatever its shape
                    k = "process"
                    notes.append(("import.shape", {"pg": pname, "v": re.sub(chr(10), ' ', val)}))
                if k == "process" and TERMINATOR.match(val) and not PID.match(val) and not own_k:
                    notes.append(f"{pname}: '{re.sub(chr(10), ' ', val)}' is a start/end terminator (flowchart style): a DFD has no start or end; "
                                 "remove it and keep the flows")
                    continue
                if k == "edgelabel" or (c.get("parent") in cells and cells[c.get("parent")].get("edge") == "1"):
                    elabels.setdefault(c.get("parent"), []).append(val)
                elif k == "text":
                    if val: texts[cid] = val
                elif k == "group":
                    continue
                elif k == "store_label":
                    verts[cid] = ("store", val)
                    if not style_val(c.get("style"), "dfdKind"):
                        notes.append(f"{pname}: box '{re.sub(chr(10), ' ', val)}' is labelled like a data store (D1...), so it was read as one;"
                                     " draw.io has no Gane–Sarson store shape: an open rectangle (Data Store) or partialRectangle keeps it unambiguous")
                else:
                    verts[cid] = (k, val)
        # dashed, unfilled boxes that contain other shapes are trust zones (drawn by hand or by this script)
        def inside(a_, b_):
            ax, ay, aw, ah = geo.get(a_, (0, 0, 0, 0)); bx, by, bw, bh = geo.get(b_, (0, 0, 0, 0))
            cx_, cy_ = ax + aw / 2, ay + ah / 2
            return bx < cx_ < bx + bw and by < cy_ < by + bh and aw * ah < bw * bh
        zones = {}
        for cid, (k, v) in list(verts.items()):
            st = cells[cid].get("style") or ""
            if k == "zone" or ("dashed=1" in st and "fillColor=none" in st and k == "entity"
                                and any(inside(o, cid) for o in verts if o != cid)) \
                    or ("swimlane" in st and k == "process" and not PID.match(v)          # unnumbered swimlane around shapes = a zone
                        and any(inside(o, cid) for o in verts if o != cid)):
                zones[cid] = re.sub(r"\s+", " ", v).strip() or f"Zone {len(zones) + 1}"
                if k == "process" and "swimlane" in st:       # a swimlane may only group shapes: the reader cannot tell, so it says so
                    notes.append(("import.zone", {"pg": pname, "zn": zones[cid]}))
                del verts[cid]
        # a rounded box with no number that touches a store is an (unnumbered) process, not an entity
        nb = {}
        for c in cells.values():
            if c.get("edge") == "1":
                nb.setdefault(c.get("source"), set()).add(c.get("target")); nb.setdefault(c.get("target"), set()).add(c.get("source"))
        for cid, (k, v) in list(verts.items()):
            if k == "entity" and "rounded=1" in (cells[cid].get("style") or "") and \
                    any(verts.get(o, ("",))[0] == "store" for o in nb.get(cid, ())):
                verts[cid] = ("process", v)
                notes.append(f"{pname}: rounded box '{re.sub(chr(10), ' ', v)}' touches a data store, so it was read as a process "
                             "without a number (an entity never touches a store): number it (1.0, 2.0...)")
            elif k == "entity" and "rounded=1" in (cells[cid].get("style") or "") and not PID.match(v):
                # a rounded box with no number between processes, or between two entities, is a process too
                kinds_ = [verts.get(o, ("",))[0] for o in nb.get(cid, ()) if o in verts]
                if kinds_.count("entity") >= 2:
                    verts[cid] = ("process", v)
                    notes.append(f"{pname}: rounded box '{re.sub(chr(10), ' ', v)}' sits between processes or entities, so it was read as a "
                                 "process without a number: number it (1.0, 2.0...), or draw entities as plain boxes")
        if not any(k_ in ("process", "entity", "store", "offpage") for k_, _ in verts.values()):
            notes.append(("import.skipped", {"pg": pname}))   # a page of text only (a note, a title) is not a diagram
            continue
        d = {"expands": None, "processes": {}, "flows": [], "page": pname}
        if not re.match(r"(?i)^(page|p[aá]gina)-?\s*\d+$", pname.split(":")[-1]): d["title"] = pname.split(":")[-1]
        idmap = {}
        procs_found = [(cid, v) for cid, (k, v) in verts.items() if k == "process"]
        for cid, (k, v) in verts.items():
            v1 = re.sub(r"\s+", " ", v)
            if k == "flowchart":
                notes.append(("import.flowchart", {"pg": pname, "v": v1}))
                continue
            if k == "process":
                st_ = cells[cid].get("style") or ""
                gane_votes += 1 if ("rounded=1" in st_ and "ellipse" not in st_) else (-1 if "ellipse" in st_ else (1 if PLAIN_GS_PROCESS.match(v) else 0))
                mm = PID.match(v)
                own = (style_val(st_, "dfdId") or "").split("#")[0]
                if own:                                   # written by dfd.py: the id is exact, the name follows it
                    first, _, rest = v.partition("\n")
                    nm = re.sub(r"\s+", " ", rest if first.strip() in (own, disp_pid(own)) and rest else v).strip()
                    d["processes"][own] = nm or "(no name)"
                    idmap[cid] = own
                    continue
                if mm and mm.group(2):
                    pid, nm = mm.group(1), re.sub(r"\s+", " ", mm.group(2)).strip()
                    if pid.endswith(".0"): pid = pid[:-2]
                    if pid in d["processes"]:
                        notes.append(f"{pname}: two processes are numbered {disp_pid(pid)} ('{d['processes'][pid]}' and '{nm}'):"
                                     " every process needs its own number")
                        k2 = 2
                        while f"{pid}b{k2}" in d["processes"]: k2 += 1
                        pid = f"{pid}b{k2}"
                else:
                    nm = v1
                    pid = "0" if len(procs_found) == 1 else f"?{len(d['processes'])+1}"
                    if len(procs_found) > 1:
                        notes.append(f"{pname}: process '{nm}' has no number (use 1.0, 2.0... or 1.1, 1.2...)")
                d["processes"][pid] = nm or "(no name)"
                idmap[cid] = pid
            elif k == "store":
                v1 = re.sub(r"\s*\|\s*", " ", v1) if (style_val(cells[cid].get("style"), "dfdId")) else v1
                own = (style_val(cells[cid].get("style"), "dfdId") or "").split("#")[0]
                mm = re.match(r"^\s*(D\d+|DS\d+|M\d+|T\d+)\s*[|:\-–]?\s*(.*)$", v1, re.I)
                sid, nm = (mm.group(1).upper(), mm.group(2)) if mm else (None, v1)
                if own:
                    sid = own
                    nm = re.sub(r"^\s*" + re.escape(own) + r"\s*\|?\s*", "", v1)
                nm = re.sub(r"\s*\*$", "", nm)
                key = norm(nm)
                if key not in store_by_name:
                    sid = sid or (style_val(cells[cid].get("style"), "dfdId") or "").split("#")[0] or f"D{len(m['stores'])+1}"
                    store_by_name[key] = sid; m["stores"][sid] = nm
                idmap[cid] = store_by_name[key]
            elif k == "offpage":                                   # reference to a process of another page: keep its id
                idmap[cid] = (style_val(cells[cid].get("style"), "dfdId") or "").split("#")[0]
            else:
                v1 = re.sub(r"\s*[*~]+$", "", v1)                   # 'Cliente *' = duplicated entity
                key = norm(v1)
                if not key:
                    notes.append(f"{pname}: an empty box (no text) - ignored"); continue
                if key not in ent_by_name:
                    want = (style_val(cells[cid].get("style"), "dfdId") or "").split("#")[0]
                    eid = want if want and want not in m["entities"] and want not in m["stores"] else "E" + str(len(m["entities"]) + 1)
                    ent_by_name[key] = eid; m["entities"][eid] = v1
                idmap[cid] = ent_by_name[key]
        if len(d["processes"]) == 1 and not m["diagrams"] and "0" not in d["processes"] and not meta_found.get("profile"):   # first page read (skipped pages do not count)
            (old, nm), = d["processes"].items()
            d["processes"] = {"0": nm}; idmap = {k: ("0" if v == old else v) for k, v in idmap.items()}
        if list(d["processes"]) == ["0"]:
            m["system"] = d["processes"]["0"]
        else:
            d["expands"] = page_parent(d["processes"])
        used_texts = set()
        def center(cid):
            x, y, w, h = geo.get(cid, (0, 0, 0, 0)); return x + w / 2, y + h / 2
        def anchor(cid, st, kx, ky):
            """Point where the arrow leaves/enters a shape (exitX/entryX constraints), else its centre."""
            mx, my = re.search(kx + r"=([\d.]+)", st), re.search(ky + r"=([\d.]+)", st)
            if not (mx and my): return center(cid)
            x, y, w, h = geo.get(cid, (0, 0, 0, 0))
            return x + float(mx.group(1)) * w, y + float(my.group(1)) * h
        def loose_end(e, which):
            for pt in e.iter("mxPoint"):
                if pt.get("as") == which: return float(pt.get("x", 0)), float(pt.get("y", 0))
            return None
        def nearest_shape(pt):
            best = (1e9, None)
            for cid in idmap:
                x, y, w, h = geo.get(cid, (0, 0, 0, 0))
                dx = max(x - pt[0], 0, pt[0] - x - w); dy = max(y - pt[1], 0, pt[1] - y - h)
                best = min(best, (math.hypot(dx, dy), cid))
            return best
        pending = []                                   # (edge id, src, tgt, style, name, path)
        for eid, e in edges.items():
            st = e.get("style", "")
            src, tgt = e.get("source"), e.get("target")
            lbl = strip_html(e.get("value", "")) or " / ".join(x for x in elabels.get(eid, []) if x)
            if src not in idmap or tgt not in idmap:
                ends = "start" if src not in idmap and tgt in idmap else "end" if tgt not in idmap and src in idmap else "both ends"
                guess = []
                for side, which in (("src", "sourcePoint"), ("tgt", "targetPoint")):
                    cur = src if side == "src" else tgt
                    if cur in idmap: continue
                    pt = loose_end(e, which)
                    dist_, cid_ = nearest_shape(pt) if pt else (1e9, None)
                    if cid_ and dist_ < 40:
                        guess.append(verts[cid_][1])
                        if side == "src": src = cid_
                        else: tgt = cid_
                shown = '"' + lbl + '" ' if lbl else ""
                hint = f" (it stops {'next to' if guess else 'away from shapes'}{' ' + ', '.join(repr(g) for g in guess) if guess else ''})"
                notes.append(f"{pname}: an arrow {shown}is not connected at its {ends}{hint}"
                             " - drag its end onto the shape until the outline turns blue"
                             + ("; assumed it goes there for the check" if src in idmap and tgt in idmap else ""))
                if src not in idmap or tgt not in idmap: continue
            pts = [(float(q.get("x", 0)), float(q.get("y", 0))) for q in e.iter("mxPoint") if q.get("as") is None]
            path = [anchor(src, st, "exitX", "exitY")] + pts + [anchor(tgt, st, "entryX", "entryY")]
            pending.append((eid, src, tgt, st, lbl, path))
        def dist(t, path):
            tx, ty = center(t); best = 1e9
            for (x1, y1), (x2, y2) in zip(path, path[1:]):
                L2 = (x2 - x1) ** 2 + (y2 - y1) ** 2 or 1
                u = max(0, min(1, ((tx - x1) * (x2 - x1) + (ty - y1) * (y2 - y1)) / L2))
                best = min(best, math.hypot(tx - x1 - u * (x2 - x1), ty - y1 - u * (y2 - y1)))
            return best
        names = {p_[0]: p_[4] for p_ in pending}
        pairs = sorted((dist(t, p_[5]), p_[0], t) for p_ in pending if not p_[4] for t in texts)
        for dd, eid, t in pairs:                       # closest label-arrow pairs first, each used once
            if dd > 110 or names[eid] or t in used_texts: continue
            used_texts.add(t); names[eid] = re.sub(r"\s+", " ", texts[t])
            pe = next(p_ for p_ in pending if p_[0] == eid)
            ends_ = f"{verts[pe[1]][1]} -> {verts[pe[2]][1]}".replace("\n", " ")
            notes.append(f"{pname}: label '{names[eid]}' (arrow {ends_}) is a loose text box, not the arrow's own label"
                         " - double-click the arrow and type the name there so it moves with the arrow")
        for eid, src, tgt, st, _, path in pending:
            name = names[eid]
            a, b = idmap[src], idmap[tgt]
            start = re.search(r"startArrow=(\w+)", st); end = re.search(r"endArrow=(\w+)", st)
            has_start = start and start.group(1) != "none"; has_end = not end or end.group(1) != "none"
            if has_start and has_end:
                notes.append(f"{pname}: two-headed arrow '{name}' between {a} and {b} - split it into two named flows, one per direction")
                d["flows"].append({"from": a, "to": b, "name": name}); d["flows"].append({"from": b, "to": a, "name": name})
                continue
            if has_start and not has_end: a, b = b, a
            if not has_start and not has_end:
                notes.append(f"{pname}: line without arrowhead '{name}' - a flow needs a direction")
            fl_ = {"from": a, "to": b, "name": name}
            mt = re.match(r"^(.*?)\s*\[([^\]]*)\]\s*$", name or "", re.S)     # 'Order\n[PII · HTTPS]' -> name + tags
            if mt: fl_["name"] = re.sub(r"\s+", " ", mt.group(1)).strip()
            inh_ = set(filter(None, (style_val(st, "dfdInh") or "").split(",")))     # inherited from the parent page: not the flow's own
            for attr, key in FLOW_ATTRS:
                v_ = style_val(st, key)
                if v_ and attr not in inh_: fl_[attr] = v_
            if style_val(st, "dfdEnc") in ("0", "1") and "encrypted" not in inh_: fl_["encrypted"] = style_val(st, "dfdEnc") == "1"
            if "dfdControl=1" in st: fl_["control"] = True
            if mt and not any(style_val(st, k) for _, k in FLOW_ATTRS) and style_val(st, "dfdInh") is None:
                tags = [t_.strip() for t_ in re.split(r"[·|,]", mt.group(2)) if t_.strip()]
                if "plaintext" in tags: fl_["encrypted"] = False; tags.remove("plaintext")
                for attr, t_ in zip(("data", "protocol", "auth"), tags): fl_[attr] = t_
            d["flows"].append(fl_)
        for zc, zn in zones.items():
            mem = sorted({idmap[o] for o in idmap if inside(o, zc)})
            if not mem: continue
            bd = next((b_ for b_ in m.setdefault("boundaries", []) if b_["name"] == zn), None)
            if bd is None: m["boundaries"].append({"name": zn, "members": mem})
            else: bd["members"] = sorted(set(bd["members"]) | set(mem))
        for t, v in texts.items():
            if t not in used_texts and len(v) < 60 and not re.search(r"(?i)\b(dfd|diagrama|n[ií]vel|level|context|контекст|уровень)\b|^\*", v):
                notes.append(f"{pname}: free text '{re.sub(chr(10), ' ', v)}' not attached to anything (title? legend? orphan label?)")
        m["diagrams"].append(d)
    labels = [*m["entities"].values(), *m["stores"].values(),
              *(v for d_ in m["diagrams"] for v in d_["processes"].values()),
              *(f_.get("name", "") for d_ in m["diagrams"] for f_ in d_["flows"]),
              *(d_.get("title", "") for d_ in m["diagrams"])]
    lang_, votes_ = guess_label_lang(labels)
    m["lang"] = lang_
    if votes_ < 3:
        notes.append(f"language guessed: {lang_} (from {votes_} label(s) with a clear sign); set --lang if it is wrong")
    titles = [(d_["expands"], d_.get("title", "") + " " + d_.get("page", "")) for d_ in m["diagrams"]]
    if any(e_ is None and re.search(r"(n[íi]vel|level|уровень)\s*0", t_, re.I) for e_, t_ in titles):
        m["levels"] = "context-is-0"
    elif any(e_ == "0" and re.search(r"(n[íi]vel|level|уровень|diagram)\s*0", t_, re.I) for e_, t_ in titles):
        m["levels"] = "context-then-0"
    else:
        m["levels"] = "neutral"                           # titles say what the page shows; no guessing
    if gane_votes > 0: m["notation"] = "gane-sarson"
    if notation: m["notation"] = notation                 # the user's choice beats detection
    m.update({k: v for k, v in meta_found.items() if v})   # written by dfd.py: exact values beat detection
    notes = [n if isinstance(n, str) else msg(n[0], lang_, **n[1]) for n in notes]   # (key, values) notes are worded in the drawing's language
    return m, notes


# ----------------------------------------------------------------- arrange: minimise crossings on a grid

def _seg_cross(a, b, c, d):
    def o(p, q, r): return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    d1, d2, d3, d4 = o(c, d, a), o(c, d, b), o(a, b, c), o(a, b, d)
    return (d1 > 0) != (d2 > 0) and (d3 > 0) != (d4 > 0)

def _seg_hits_box(a, b, box):
    """Does segment a-b pass through rectangle box (x1, y1, x2, y2)? (sampled, good enough for scoring)"""
    x1, y1, x2, y2 = box
    for k in range(1, 20):
        t = k / 20
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        if x1 < x < x2 and y1 < y < y2: return True
    return False


def orient(m, d, pos):
    """Pick the mirror image (none / horizontal / vertical / both) that reads best: process 1.0 near the top-left,
    process numbers in reading order and process-to-process flows pointing right or down (Purchase 2002:
    consistent flow direction). Mirroring never changes crossings or lengths."""
    sz = {x: size(m, d, x) for x in pos}
    xs = [p[0] + sz[k][0] / 2 for k, p in pos.items()]; ys = [p[1] + sz[k][1] / 2 for k, p in pos.items()]
    W_, H_ = max(xs) + min(xs), max(ys) + min(ys)
    procs = sorted(d["processes"], key=lambda p: [int(t) for t in re.findall(r"\d+", p)])
    def variant(fx, fy):
        out = {}
        for k, (x, y) in pos.items():
            cx, cy = x + sz[k][0] / 2, y + sz[k][1] / 2
            cx, cy = (W_ - cx if fx else cx), (H_ - cy if fy else cy)
            out[k] = [round(cx - sz[k][0] / 2), round(cy - sz[k][1] / 2)]
        return out
    def score(v):
        c = lambda k: (v[k][0] + sz[k][0] / 2, v[k][1] + sz[k][1] / 2)
        sc = 0.0
        for a_, b_ in zip(procs, procs[1:]):
            if a_ in v and b_ in v:
                (ax, ay), (bx, by) = c(a_), c(b_)
                sc += (ax > bx + 20) * 1.0 + (ay > by + 20) * 0.6
        for f in d["flows"]:
            if f["from"] in d["processes"] and f["to"] in d["processes"] and f["from"] in v and f["to"] in v:
                (ax, ay), (bx, by) = c(f["from"]), c(f["to"])
                sc += (bx < ax - 20) * 1.5 + (by < ay - 20) * 1.0
        if procs and procs[0] in v:
            x1, y1 = c(procs[0]); sc += (x1 / max(xs)) * 2 + (y1 / max(ys)) * 1
        return sc
    return min((variant(fx, fy) for fx in (0, 1) for fy in (0, 1)), key=score)

ARRANGE_GRID = (320, 210)
ENTITY_INSIDE_COST = 300     # an entity strictly inside the used area (not on the outside of the page); ~3 crossings
COPY_COST = 90      # a copy must save about one crossing or a long detour to be worth it (dfd-viewer test)   # cell size (px): room for flow labels between shapes

def arrange(m, di, copies=None, cols=None, rows=None, iters=40000, seed=7, grid=None):
    """Place the elements of diagram di on a grid so that flows cross as little as possible.
    copies: {"CLI": 2, "D2": 2} draws extra copies; each flow uses the copy nearest its other end.
    Returns {"id": [x, y]} (top-left corners) for the diagram's "positions"."""
    import random
    rnd = random.Random(seed)
    d = m["diagrams"][di]
    used = []
    for f in d["flows"]:
        for x in (f["from"], f["to"]):
            if x not in used: used.append(x)
    nodes = list(dict.fromkeys(list(d["processes"]) + used))
    for e, n in (copies or {}).items():
        nodes += [f"{e}#{k}" for k in range(1, int(n))]
    n = len(nodes)
    cols = cols or max(5, math.ceil(math.sqrt(n * 1.6)))
    rows = rows or math.ceil(n * 1.35 / cols) + 1
    GX, GY = grid or ARRANGE_GRID
    cells = [(c, r) for r in range(rows) for c in range(cols)]
    sz = {x: size(m, d, x) for x in nodes}
    pairs, mult = [], {}
    for f in d["flows"]:
        key = (f["from"], f["to"]) if f["from"] < f["to"] else (f["to"], f["from"])
        if key not in pairs: pairs.append(key)
        mult[key] = mult.get(key, 0) + 1
    porder = sorted(d["processes"], key=lambda p: [int(t) for t in re.findall(r"\d+", p)])
    groups = {}
    for x in nodes: groups.setdefault(x.split("#")[0], []).append(x)

    def centre(cell): return (cell[0] * GX + GX / 2, cell[1] * GY + GY / 2)
    zmap = {x: zone_of(m, x) for x in nodes}
    ent_nodes = {x for x in nodes if base(x) in m["entities"]}
    zones = {}
    for x, zn in zmap.items():
        if zn: zones.setdefault(zn, []).append(x)

    def score(place):
        C = {x: centre(place[x]) for x in nodes}
        segs = []
        for a, b in pairs:
            ca, cb = groups.get(a, [a]), groups.get(b, [b])
            best = min(((ga, gb) for ga in ca for gb in cb),
                       key=lambda g: math.hypot(C[g[0]][0] - C[g[1]][0], C[g[0]][1] - C[g[1]][1]))
            segs.append(best)
        total = 0.0
        boxes = {x: (C[x][0] - sz[x][0] / 2 - 8, C[x][1] - sz[x][1] / 2 - 8, C[x][0] + sz[x][0] / 2 + 8, C[x][1] + sz[x][1] / 2 + 8)
                 for x in nodes}
        for i, (a, b) in enumerate(segs):
            pa, pb = C[a], C[b]
            ln = math.hypot(pa[0] - pb[0], pa[1] - pb[1])
            w_ = mult[pairs[i]]                                         # parallel pairs: long ones are hard to label
            total += ln * 0.12 * w_ + max(0, ln - 2.2 * GX) * 0.35 * w_   # path length is the 2nd readability factor
            for c_, d_ in segs[i + 1:]:
                if len({a, b, c_, d_}) == 4 and _seg_cross(pa, pb, C[c_], C[d_]):
                    ux1, uy1 = pb[0] - pa[0], pb[1] - pa[1]; ux2, uy2 = C[d_][0] - C[c_][0], C[d_][1] - C[c_][1]
                    cosang = abs(ux1 * ux2 + uy1 * uy2) / ((math.hypot(ux1, uy1) * math.hypot(ux2, uy2)) or 1)
                    total += 100 + 80 * cosang                          # acute crossings are worse (Huang 2008)
            for x in nodes:
                if x not in (a, b) and _seg_hits_box(pa, pb, boxes[x]): total += 160
        if zones:                                                        # a trust zone must hold only its members
            for zn, mem in zones.items():
                cs = [place[x] for x in mem]
                c1, c2 = min(c for c, _ in cs), max(c for c, _ in cs); r1, r2 = min(r for _, r in cs), max(r for _, r in cs)
                for x in nodes:
                    if zmap[x] != zn and c1 <= place[x][0] <= c2 and r1 <= place[x][1] <= r2: total += 400
                zb = (c1 * GX + 10, r1 * GY + 10, (c2 + 1) * GX - 10, (r2 + 1) * GY - 10)
                for a, b in segs:                                        # a flow must not cut through a foreign zone
                    if zn not in (zmap[a], zmap[b]) and _seg_hits_box(C[a], C[b], zb): total += 250
        for p_, q_ in zip(porder, porder[1:]):                          # numbers in reading order (dfd-viewer test)
            (px_, py_), (qx_, qy_) = place[p_], place[q_]
            if (qy_, qx_) < (py_, px_) and (qx_ < px_ or qy_ < py_): total += 15
        c0, c1 = min(c for c, _ in place.values()), max(c for c, _ in place.values())   # the used area, not the grid:
        r0, r1 = min(r for _, r in place.values()), max(r for _, r in place.values())   # the grid has empty margins
        for x in nodes:                                               # entities on the outside (DFD convention)
            if x in ent_nodes:
                c_, r_ = place[x]
                if c0 < c_ < c1 and r0 < r_ < r1: total += ENTITY_INSIDE_COST
        used_copies = {x for s_ in segs for x in s_}
        total += COPY_COST * sum(1 for x in nodes if "#" in x and x in used_copies)   # copies confuse readers
        return total

    # start: processes in the middle columns, the rest around them
    free = cells[:]
    rnd.shuffle(free)
    mid = sorted(cells, key=lambda c: abs(c[0] - (cols - 1) / 2) + 0.3 * abs(c[1] - (rows - 1) / 2))
    place = {}
    for x in nodes:
        pool = mid if x in d["processes"] else free
        cell = next(c for c in pool if c not in place.values())
        place[x] = cell
    cur = score(place); best, bestp = cur, dict(place)
    T = 60.0
    for it in range(iters):
        x = rnd.choice(nodes)
        old = place[x]
        cell = rnd.choice(cells)
        other = next((y for y, c in place.items() if c == cell), None)
        place[x] = cell
        if other: place[other] = old
        new = score(place)
        if new <= cur or rnd.random() < math.exp((cur - new) / T):
            cur = new
            if cur < best: best, bestp = cur, dict(place)
        else:
            place[x] = old
            if other: place[other] = cell
        T = max(0.5, T * 0.9997)
    # compact: drop empty rows/columns
    used_c = sorted({c for c, _ in bestp.values()}); used_r = sorted({r for _, r in bestp.values()})
    out = {}
    for x, (c, r) in bestp.items():
        cx, cy = 40 + used_c.index(c) * GX + GX / 2, 90 + used_r.index(r) * GY + GY / 2
        out[x] = [round(cx - sz[x][0] / 2), round(cy - sz[x][1] / 2)]
    # drop copies that no flow ends up using
    C = {x: (out[x][0] + sz[x][0] / 2, out[x][1] + sz[x][1] / 2) for x in out}
    used = set()
    for a, b in pairs:
        ca, cb = groups.get(a, [a]), groups.get(b, [b])
        used |= set(min(((ga, gb) for ga in ca for gb in cb),
                        key=lambda g: math.hypot(C[g[0]][0] - C[g[1]][0], C[g[0]][1] - C[g[1]][1])))
    out = {x: v for x, v in out.items() if "#" not in x or x in used}
    crossings = round(best // 100)
    return orient(m, d, out), best, crossings

def entities_inside(m, di, pos, grid=None):
    """Entities of an auto-arranged page that sit strictly inside the used grid area (arrange's cell rule)."""
    GX, GY = grid or ARRANGE_GRID
    d = m["diagrams"][di]; cell = {}
    for x, v in pos.items():                 # [x, y] or [x, y, w, h]
        px, py = v[0], v[1]
        w, h = size(m, d, x)
        cell[x] = (round((px + w / 2 - 40 - GX / 2) / GX), round((py + h / 2 - 90 - GY / 2) / GY))
    cs = [c for c, _ in cell.values()]; rs = [r for _, r in cell.values()]
    if not cs: return []
    return [x for x, (c, r) in cell.items() if base(x) in m["entities"] and min(cs) < c < max(cs) and min(rs) < r < max(rs)]

def _metrics_for(m, di, pos):
    """Real page metrics (exact ports, lanes, labels) for diagram di drawn with these positions. The other pages stay
    in the model as bare stubs (their processes decide which references are off-page), so the judged drawing is the
    drawn one; a single-page copy made an off-page box size and route differently (fuzz finding)."""
    import copy
    diagrams = []
    for i, x in enumerate(m["diagrams"]):
        if i == di: diagrams.append(copy.deepcopy(x))
        else: diagrams.append({"expands": x.get("expands"), "processes": copy.deepcopy(x.get("processes", {})), "flows": []})
    mm = copy.deepcopy({k: v for k, v in m.items() if k != "diagrams"}); mm["diagrams"] = diagrams
    d = diagrams[di]
    if pos is None: d.pop("positions", None)
    else: d["positions"] = pos
    try:
        to_drawio(mm)
    except Exception:
        return None
    return d.get("_metrics")

REFINE_MOVES = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))

def _judge_job(args):
    """Worker: the ranking of one set of positions on its page (module level, so a process pool can run it)."""
    m, di, pos, refine = args
    met = _metrics_for(m, di, pos)
    if met is None: return (9e9,), None
    met["entities_inside"] = len(entities_inside(m, di, pos))
    return layout_rank(met, pos, refine), met

def _shapes_apart(m, d, pos, x, gap=16):
    """Does element x keep at least `gap` px between its box and every other element's box?"""
    ax, ay = pos[x][0], pos[x][1]; aw, ah = size(m, d, x)
    for y, v in pos.items():
        if y == x: continue
        bx, by = v[0], v[1]; bw, bh = size(m, d, y)
        dx = max(bx - (ax + aw), ax - (bx + bw), 0); dy = max(by - (ay + ah), ay - (by + bh), 0)
        if math.hypot(dx, dy) < gap: return False
    return True

def refine_positions(m, di, pos, step=16, budget=300, workers=None, log=print):
    """Local search from a finished page (its saved positions). Each round moves every element by one step (step px)
    in eight directions, judges all those moves on the real page ranking in parallel, and keeps the best move only if
    it is strictly better. It stops when no move helps or the budget is spent, so the result is never worse than the
    start. Positions are top-left corners, as in the model. Returns (positions, metrics before, metrics after)."""
    import os, time
    from concurrent.futures import ProcessPoolExecutor
    d = m["diagrams"][di]
    cur = {x: list(v) for x, v in pos.items()}               # [x, y] or [x, y, w, h]: a move keeps the size
    rank, met = _judge_job((m, di, cur, True))
    if met is None: raise SystemExit(f"'{diagram_title(m, d)}': the saved positions do not draw, nothing to refine")
    start_met = met
    t0, rounds = time.time(), 0
    ex = ProcessPoolExecutor(max_workers=workers or max(1, (os.cpu_count() or 2) - 1))
    try:
        while time.time() - t0 < budget:
            moves = []
            for x in cur:
                for dx, dy in REFINE_MOVES:
                    p = {k: list(v) for k, v in cur.items()}
                    p[x] = [cur[x][0] + dx * step, cur[x][1] + dy * step] + cur[x][2:]
                    if p[x][0] < 0 or p[x][1] < 0 or not _shapes_apart(m, d, p, x): continue
                    moves.append(p)
            if not moves: break
            judged = list(ex.map(_judge_job, [(m, di, p, True) for p in moves], chunksize=2))
            k = min(range(len(moves)), key=lambda i: judged[i][0])
            if not judged[k][0] < rank: break
            cur, rank, met = moves[k], judged[k][0], judged[k][1]
            rounds += 1
            log(f"  round {rounds}: crossings {met['crossings']}, labels on other lines {met['labels_on_other_lines']}, "
                f"detached {met.get('labels_detached')}, {time.time() - t0:.0f} s")
    finally:
        ex.shutdown(wait=False, cancel_futures=True)
    return cur, start_met, met

def layout_rank(met, pos, refine=False):
    """Lexicographic ranking of a page (visual.md). Automatic search: zone intruders, entities inside the page,
    crossings, lines through shapes, labels on shapes, label overlaps, copies used, labels on other lines, labels
    on zone outlines, detached labels, longest flow. Refinement (refine=True) of a hand-placed page: the drawing
    rules come first and the entity placement after them, so a move never adds a crossing to move an entity."""
    if met is None: return (9e9,)
    copies = sum(1 for x in (pos or {}) if "#" in x)
    zone = met.get("zone_intruders", 0) + met.get("flows_through_zones", 0)
    if refine:
        return (zone, met["crossings"], met["lines_through_shapes"], met["labels_on_shapes"], met["label_overlaps"],
                copies, met["labels_on_other_lines"], met.get("labels_on_zone_lines", 0), met.get("labels_detached", 0),
                met.get("entities_inside", 0), met["longest_flow"] / 400)
    return (zone, met.get("entities_inside", 0),
            met["crossings"], met["lines_through_shapes"], met["labels_on_shapes"], met["label_overlaps"],
            copies, met["labels_on_other_lines"], met.get("labels_on_zone_lines", 0), met.get("labels_detached", 0),
            met["longest_flow"] / 400)

def _arrange_job(args):
    m, di, copies, iters, seed, grid = args
    pos, _, _ = arrange(m, di, copies, iters=iters, seed=seed, grid=grid)
    met = _metrics_for(m, di, pos)
    if met is not None: met["entities_inside"] = len(entities_inside(m, di, pos, grid))
    return copies, seed, pos, met, grid

def copy_candidates(m, di):
    """Copy options worth trying: none, then the busiest entities/stores (4+ flows) one and two at a time."""
    from collections import Counter
    d = m["diagrams"][di]; deg = Counter()
    if d["expands"] is None: return [{}]          # a context diagram with copies confuses beginners
    for f in d["flows"]:
        for x in (f["from"], f["to"]):
            if x not in d["processes"] and kind(m, d, x) in ("entity", "store"): deg[x] += 1
    busy = [x for x, n in deg.most_common() if n >= 4][:3]
    opts = [{}] + [{x: 2} for x in busy]
    if len(busy) >= 2: opts.append({busy[0]: 2, busy[1]: 2})
    if len(busy) >= 3: opts.append({x: 2 for x in busy})
    return opts

def label_grid(m, d):
    """Grid (column pitch, row pitch) for one page (visual.md, item D). Flows between the same two elements are parallel
    lanes whose labels stack in the gap between their shapes: six two-line labels between two 100 px processes overlapped
    each other and the shapes. Rows go as far apart as the largest stack needs; columns go as wide as the widest label
    plus the widest process, so a label beside a horizontal flow does not run over a shape. A page without a label stack
    keeps the default ARRANGE_GRID."""
    need_y = ARRANGE_GRID[1]
    groups = {}
    for f in d["flows"]:
        if f["from"] != f["to"]: groups.setdefault(frozenset((f["from"], f["to"])), []).append(f)
    for k, fl in groups.items():
        a, b = tuple(k)
        stack = sum(label_size(flow_text(f))[1] + ATTACH_GAP for f in fl)
        need_y = max(need_y, stack + (size(m, d, a)[1] + size(m, d, b)[1]) / 2)
    if need_y <= ARRANGE_GRID[1]: return ARRANGE_GRID
    widest = max((label_size(flow_text(f))[0] for f in d["flows"]), default=0)
    proc_w = max((size(m, d, x)[0] for x in d["processes"]), default=0)
    need_x = max(ARRANGE_GRID[0], widest + proc_w + 20)
    return (int(math.ceil(need_x / 10) * 10), int(math.ceil(need_y / 10) * 10))

def _baseline_metrics(m, di):
    """Metrics of the plain automatic layout (saved positions left out), with its entities inside, so that the
    baseline is ranked like the candidates of _arrange_job."""
    met = _metrics_for(m, di, None)
    if met is not None:
        d0 = {k: v for k, v in m["diagrams"][di].items() if k != "positions"}
        met["entities_inside"] = len(entities_inside(m, di, layout(m, d0, split_heavy(m, d0))))
    return met

def auto_layout(m, di, tries=4, iters=15000, workers=None, log=print, budget=150):
    """Multi-start arrange (seeds x copy options) in parallel, each result judged by the real page metrics.
    The plain automatic layout is a candidate too. Results are ranked in job order, so the same input gives the same
    layout on every run; the early stop counts jobs, and `budget` seconds is only a safety limit.
    Returns (positions or None, metrics)."""
    import os, time
    from concurrent.futures import ProcessPoolExecutor, TimeoutError as FTimeout
    opts = copy_candidates(m, di)
    opts = opts[:1] + opts[1:][::-1]                     # no copies, then the richest copy sets first: dense pages need them
    grids = [ARRANGE_GRID]
    wide = label_grid(m, m["diagrams"][di])             # label-heavy page: room for its label stacks and labels
    if wide != ARRANGE_GRID: grids.append(wide)
    jobs = [(m, di, c, iters, s, g) for s in range(1, tries + 1) for c in opts for g in grids]   # every option gets a seed early
    base_met = _baseline_metrics(m, di)
    best = (layout_rank(base_met, None), None, base_met, "automatic layout")
    t0, done = time.time(), 0
    ex = ProcessPoolExecutor(max_workers=workers or max(1, (os.cpu_count() or 2) - 1))
    futs = [ex.submit(_arrange_job, j) for j in jobs]
    deadline = t0 + budget                              # a safety limit only; nothing else in the search reads the clock
    try:
        for fu in futs:                                 # job order, never completion order: the same input gives the same layout
            copies, seed, pos, met, grid = fu.result(timeout=max(0.0, deadline - time.time())); done += 1
            r = layout_rank(met, pos)
            if r < best[0]:                             # strictly better only, so the first job in order wins a tie
                best = (r, pos, met, f"arrange copies={copies or 'none'} seed={seed} grid={grid[0]}x{grid[1]}")
            print(f"\r  {done}/{len(jobs)} layouts tried, best: {best[2]['crossings'] if best[2] else '?'} crossings, "
                  f"{time.time() - t0:.0f} s", end="", file=sys.stderr, flush=True)
            if best[2] and best[0][:4] == (0, 0, 0, 0) and done >= len(jobs) // 2:
                break                                                     # perfect enough: stop early
    except FTimeout:
        log(f"\n  time budget of {budget} s reached after {done}/{len(jobs)} layouts (--budget to change)")
    finally:
        for p_ in list(getattr(ex, "_processes", {}).values()):
            try: p_.terminate()
            except Exception: pass
        ex.shutdown(wait=False, cancel_futures=True)
    print(file=sys.stderr)
    log(f"  {done + 1} candidates; kept {best[3]}: {json.dumps(best[2])}")
    return best[1], best[2]

def save_model(path, raw, lang="en"):
    """Write a model file. If the file on disk has saved positions, it is first kept as <path>.bak (same folder) and one
    line says where it went: a new layout must not silently replace positions someone placed (the old file is the undo)."""
    with open(path, "rb") as f: old = f.read()
    if any(d.get("positions") for d in json.loads(old.decode("utf-8")).get("diagrams", [])):
        with open(path + ".bak", "wb") as f: f.write(old)
        print(msg("LAY.bak", lang, path=path + ".bak"))
    with open(path, "w", encoding="utf-8") as f: json.dump(raw, f, ensure_ascii=False, indent=2)

TARGETS = ("zone_intruders", "flows_through_zones", "crossings", "lines_through_shapes", "label_overlaps",
           "labels_on_shapes", "labels_on_other_lines", "labels_detached")     # the targets of `metrics`, all 0

def report_misses(m, d, met, log=print):
    """One warning line for a page whose kept layout misses a target: every miss is named with its number (item B).
    Returns the misses as [(name, number)]."""
    miss = [(k, met[k]) for k in TARGETS if met and met.get(k)]
    if miss: log(msg("LAY.miss", m.get("lang", "en"), page=diagram_title(m, d), misses=", ".join(f"{k} {v}" for k, v in miss)))
    return miss

# ----------------------------------------------------------------- own methods: lineage, stories, diff

INHERITED = ("data", "protocol", "auth", "encrypted", "accepted_risk")
E02_KEYS = ("data", "encrypted", "accepted_risk")        # what E02 reads on a flow: its class, its plaintext, its recorded risk

def refines(m, child_name, parent_name):
    """The child flow's name is the parent flow's name, one of its dictionary parts or one part of a bundle (balancing's rule)."""
    comps = components(m, parent_name)
    return norm(child_name) in comps or any(norm(b) in comps for b in split_bundle(child_name))

def source(m, d, f):
    """Engineer mode: the parent-page flow that a flow on a decomposition page belongs to, as (diagram, flow), or None. That is
    the flow with the same external end and direction and the decomposed process at its other end. Several candidates: the
    name decides; a single candidate with another name is the same flow renamed (B03)."""
    P = d["expands"]
    if P is None or P in (f["from"], f["to"]): return None
    ends = [x for x in (f["from"], f["to"]) if x in d["processes"]]
    if len(ends) != 1: return None                                # inside the page, or not touching it
    c = ends[0]
    x = f["to"] if f["from"] == c else f["from"]                  # the external end
    into = f["to"] == c
    cands = [(pd, pf) for pd in m["diagrams"] if P in pd["processes"] for pf in pd["flows"]
             if P in (pf["from"], pf["to"]) and (pf["to"] == P) == into
             and (pf["to"] if pf["from"] == P else pf["from"]) == x]
    named = [cp for cp in cands if refines(m, f.get("name", ""), cp[1].get("name", ""))]
    return named[0] if len(named) == 1 else (cands[0] if len(cands) == 1 and not named else None)

def inherit_taken(m, d, f, _seen=frozenset()):
    """The flow with the annotations it inherits, and the names of those: (f, []) when it inherits nothing. A flow on a
    decomposition page takes protocol, auth, encrypted and data from its source (source()), unless it sets its own value."""
    s = source(m, d, f)
    if s is None or id(d) in _seen: return f, []
    up, _ = inherit_taken(m, s[0], s[1], _seen | {id(d)})
    take = {k: up[k] for k in INHERITED if up.get(k) not in (None, "") and f.get(k) in (None, "")}
    return (dict(f, **take), sorted(take)) if take else (f, [])

def inherit(m, d, f):
    """Engineer mode, one place for check, stride and the drawing (through flatten()): the flow with its inherited annotations."""
    return inherit_taken(m, d, f)[0]

def e02_case(m, f):
    """What E02 says about a flow with its effective values: 'error' (classified data in plaintext across a boundary),
    'accepted' (the same, with a recorded risk), 'risk' (only a recorded risk) or None."""
    if crosses(m, f) and f.get("encrypted") is False and f.get("data"):
        return "accepted" if f.get("accepted_risk") else "error"
    return "risk" if f.get("accepted_risk") else None

def e02_repeat(m, d, f):
    """True when a child flow sets none of the E02 values itself and its parent-page flow already reports E02 for it: the owner
    decided about the flow once, so the child page does not say it again."""
    if any(f.get(k) not in (None, "") for k in E02_KEYS): return False
    s = source(m, d, f)
    return s is not None and e02_case(m, inherit(m, s[0], s[1])) is not None

def drawn(m, d, f):
    """A copy of a flow as the drawing shows it: the inherited annotations included, and their names in _inh, so that the
    style says dfdInh and import reads those values back as inherited, not as the flow's own."""
    eff, taken = inherit_taken(m, d, f)
    return dict(eff, _inh=taken) if taken else dict(f)

def flatten(m):
    """The model as one graph of leaf processes: every flow from the deepest diagram that shows it, with the
    annotations it inherits (inherit()). A flow whose process end is decomposed elsewhere is replaced by the child's flows."""
    expanded = {d["expands"] for d in m["diagrams"] if d["expands"] is not None}
    out, seen = [], set()
    for d in m["diagrams"]:
        for f in d["flows"]:
            if f["from"] in expanded or f["to"] in expanded: continue
            key = (f["from"], f["to"], norm(f.get("name", "")))
            if key in seen: continue
            seen.add(key); out.append(dict(inherit(m, d, f), _d=d))
    return out

def flow_data(m, f):
    """Name of the data a flow carries (an unnamed store flow carries the store's record)."""
    if f.get("name"): return f["name"]
    for x in (f["from"], f["to"]):
        if x in m["stores"]: return m["stores"][x]
    return ""

def kind_any(m, x):
    if x in m["entities"]: return "entity"
    if x in m["stores"]: return "store"
    return "process"

def lineage(m, target, field=None, max_chains=6):
    """Own method: trace every elementary field of an output back to where it enters the system
    (an external entity), through processes and stores. Fields that come from nowhere are grey holes."""
    flows = flatten(m)
    mentioned = set()
    for v in m["dictionary"].values():
        mentioned |= {norm(re.sub(r"^\d*\s*", "", x).strip()) for x in re.split(r"[+|\[\]{}()=]", re.sub(r"\*[^*]*\*", "", v)) if x.strip()}
    starts = [f for f in flows if norm(f.get("name", "")) == norm(target)]
    if not starts: raise SystemExit(f"no flow named '{target}' (names: {', '.join(sorted({f['name'] for f in flows if f.get('name')}))})")
    start = starts[0]
    fields = [norm(field)] if field else sorted(field_leaves(m, flow_data(m, start)))
    def carries(f, fld):
        n = flow_data(m, f)
        if not n: return "?"
        if fld in field_leaves(m, n): return "yes"
        return "?" if not known_data(m, n, mentioned) else "no"
    def lab(x): return label(m, x)
    result = {}
    for fld in fields:
        chains = []
        def walk(f, path, seen, sure, chain_sure=True):
            if len(chains) >= max_chains * 3: return
            src = f["from"]; step = f"{lab(src)} --{flow_data(m, f) or '(record)'}--> "
            path = [step] + path
            k = kind_any(m, src)
            if k == "entity":
                tag = "" if chain_sure else "  [uncertain: the dictionary does not say what these flows carry]"
                chains.append((0 if chain_sure else 2, "".join(path) + f"  [enters from {lab(src)}]{tag}")); return
            if src in seen:
                chains.append((2, "".join(path) + "  [loop]")); return
            seen = seen | {src}
            feeders = [g for g in flows if g["to"] == src]
            yes = [g for g in feeders if carries(g, fld) == "yes"]
            if not yes and k == "process" and made_inside(m, fld):        # made here: no input brings it
                chains.append((0, "".join(path) + f"  [calculated in {lab(src)}]")); return
            hits = yes or [g for g in feeders if carries(g, fld) == "?"]
            if not hits:
                why = "no process writes it" if k == "store" else "no input carries it"
                if sure: chains.append((1, "".join(path) + f"  [GREY HOLE at {lab(src)}: {why}]"))
                else: chains.append((3, "".join(path) + f"  [dead end at {lab(src)}: the dictionary does not say what the flows carry]"))
                return
            for g in hits: walk(g, path, seen, bool(yes), chain_sure and bool(yes))
        walk(start, [lab(start["to"])], frozenset(), True, True)
        good = [c for c in chains if c[0] <= 1]
        chains = [c for _, c in sorted(good or chains)][:max_chains]
        result[fld] = chains
    return start, result

def _replay(m, names, flows):
    """One story over one set of flows. Returns (problems, outside notes, flows used)."""
    def find(n): return [f for f in flows if norm(f.get("name", "")) == norm(n)]
    def same(x, y):
        if x == y: return True
        if kind_any(m, x) == kind_any(m, y) == "process": return descends(x, y) or descends(y, x)
        return False
    problems, notes_, used = [], [], []
    at, written = set(), set()
    for k, n in enumerate(names):
        F = find(n)
        if not F: problems.append(f"'{n}' is not a flow here"); at = set(); continue
        used += F
        if k == 0 and all(kind_any(m, f["from"]) == "process" and kind_any(m, f["to"]) == "entity" for f in F):
            problems.append(f"'{n}' starts with a reply ({', '.join(sorted({label(m, f['from']) for f in F}))} -> "
                            f"{', '.join(sorted({label(m, f['to']) for f in F}))}): a story starts from the request "
                            "(an entity or event) that makes the process answer")
        if k == 0 or not at:
            at = {f["to"] for f in F}; written |= {f["to"] for f in F if f["to"] in m["stores"]}; continue
        nxt, ok = set(), False
        for f in F:
            if any(same(f["from"], x) for x in at) or f["from"] in written:
                ok = True; nxt.add(f["to"])
                if f["to"] in m["stores"]: nxt.add(f["from"])      # the writer is still where the story is: 'write record, then reply'

            elif f["from"] in m["stores"] and any(same(f["to"], x) for x in at):
                ok = True; nxt |= at
            elif f["from"] in m["entities"]:
                ok = True; nxt.add(f["to"])
                notes_.append(f"'{n}' starts at {label(m, f['from'])}: an outside step (fine if the case continues outside the system)")
        if not ok:
            ends = ", ".join(sorted({label(m, x) for x in at})); starts = ", ".join(sorted({label(m, f["from"]) for f in F}))
            problems.append(f"break before '{n}': the story is at {ends}, but '{n}' starts at {starts}")
            nxt = {f["to"] for f in F}
        written |= {x for x in nxt if x in m["stores"]}
        at = nxt
    return problems, notes_, used

def check_stories(m):
    """Own method 'story replay': each story lists the flow names one real case travels through, in order.
    It is replayed on the leaf-level graph and on every single diagram; it passes if it walks through on any of
    them (so a story can be written at the level of detail the user thinks in). A step continues if it leaves where
    the story is, is a store read into the current process (side input), or starts at an external entity (outside step)."""
    leaf = flatten(m)
    decomposed = any(d["expands"] is not None for d in m["diagrams"])
    levels = [("leaf", leaf)] + [(diagram_title(m, d), [dict(f, _d=d) for f in d["flows"]]) for d in m["diagrams"]
                                 if not (decomposed and d["expands"] is None)]   # on the context everything meets at 0
    report, outside, used_flows = [], {}, []
    for st in m.get("stories", []):
        names = st.get("flows", [])
        best = None
        for lvl, fl in levels:
            pr, nt, us = _replay(m, names, fl)
            if best is None or len(pr) < len(best[0]): best = (pr, nt, us, lvl)
            if not pr: break
        pr, nt, us, lvl = best
        if pr and all("is not a flow here" in x for x in pr):
            pr = [x.replace("is not a flow here", "is not a flow in the model") for x in pr]
        report.append((st.get("name", "?"), pr)); outside[st.get("name", "?")] = nt; used_flows += us
    used = {norm(f.get("name", "")) for f in used_flows}
    touched = {x for f in leaf if norm(f.get("name", "")) in used for x in (f["from"], f["to"]) if kind_any(m, x) == "process"}
    leafp = {x for f in leaf for x in (f["from"], f["to"]) if kind_any(m, x) == "process"}
    unused = sorted(label(m, p) for p in leafp - touched)
    return report, unused, outside

def diff_models(a, b, by="name"):
    """Compare two models by names (ids may differ): versions, or a reader's transcription of a picture
    against the source model (round-trip test)."""
    def bare(t):                       # drop ids and copy marks: '5.0 Провести приём *' -> 'провести приём'
        t = re.sub(r"\s*\*\s*$", "", t.strip())
        t = re.sub(r"^(\d+(\.\d+)*|D\d+|F\d+|M\d+)\s*[|:.-]?\s*", "", t, flags=re.I)
        return norm(t)
    alias = {}
    for mm_ in (a, b):
        if "_pairs" in mm_: continue
        for d in mm_["diagrams"]:
            for p_, nm_ in d["processes"].items():
                alias[norm(disp_pid(p_))] = bare(nm_); alias[norm(p_)] = bare(nm_)
        for sid, nm_ in mm_["stores"].items(): alias[norm(sid)] = bare(nm_)
    def ref(t):                        # '3.0' or 'D2' alone -> that element's name in the other model
        k_ = norm(re.sub(r"\s*\*\s*$", "", t.strip()))
        return alias.get(k_) or bare(t) or k_
    def side(m):
        if "_pairs" in m:              # a plain transcription: from | to | label
            fl = {(ref(a_), ref(b_), norm(l_)) for a_, b_, l_ in m["_pairs"]}
            return {x for f in fl for x in f[:2]}, fl
        procs = {}
        for d in m["diagrams"]:
            for p, nm in d["processes"].items(): procs[p] = nm
        def nm(x):
            if x in m["entities"]: return bare(m["entities"][x])
            if x in m["stores"]: return bare(m["stores"][x])
            if x == "0": return "(the system)"                      # the context process, whatever it is called
            if by == "id" and re.fullmatch(r"\d+(\.\d+)*", x): return "#" + x
            return bare(procs.get(x, x))
        els = {nm(x) for x in list(m["entities"]) + list(m["stores"]) + list(procs)}
        fl = {(nm(f["from"]), nm(f["to"]), norm(f.get("name", ""))) for d in m["diagrams"] for f in d["flows"]}
        return els, fl
    ea, fa = side(a); eb, fb = side(b)
    import difflib
    def sim(u, v): return difflib.SequenceMatcher(None, u, v).ratio()
    def closest(x, pool):              # same ends and a similar label, or the same label and one end in common
        ok = [y for y in pool if (x[:2] == y[:2] and sim(x[2], y[2]) > 0.6)
              or (x[2] == y[2] and (x[0] == y[0] or x[1] == y[1])) or (sim(x[0], y[0]) > 0.8 and sim(x[1], y[1]) > 0.8 and sim(x[2], y[2]) > 0.8)]
        return max(ok, key=lambda y: sim(" ".join(x), " ".join(y)), default=None)
    near = {x: closest(x, fb - fa) for x in fa - fb}
    return {"near_matches": {" -> ".join(k[:2]) + f" '{k[2]}'": " -> ".join(v[:2]) + f" '{v[2]}'" for k, v in near.items() if v},"elements_only_in_first": sorted(ea - eb), "elements_only_in_second": sorted(eb - ea),
            "flows_only_in_first": sorted(fa - fb), "flows_only_in_second": sorted(fb - fa),
            "flow_recall": round(len(fa & fb) / len(fa), 2) if fa else 1.0}

# what a student should fix first: meaning before form (boundary, flow logic, balancing, then numbering and names)
TEACH_ORDER = ["R01", "R02", "R03", "R05", "R06", "R09", "R10", "B01", "B02", "B03", "B06", "B05", "R13", "R14", "R15", "S05", "S06",
               "R04", "E02", "E05", "E04", "B04", "R07", "R08", "R16", "T02", "N10", "E01", "E03", "R11", "S03", "R12", "N03", "N04", "D00"]

def teach_weight(i):
    c = i["code"]
    return (TEACH_ORDER.index(c) if c in TEACH_ORDER else len(TEACH_ORDER), {"error": 0, "warn": 1, "info": 2}[i["severity"]])

def grade(paths, rules=None, reference=None, top=3, lang=None, notation=None):
    """Teacher mode: check many submissions (.drawio or .json) with the same house rules.
    Returns (per-student reports, class summary) as Markdown strings, in lang (else the rules' report_lang,
    else the language detected in each file)."""
    import os
    from collections import Counter
    ref = apply_rules(load(reference), rules) if reference else None
    per, hist, rows, example = {}, Counter(), [], {}
    class_lang = lang
    for pth in paths:
        name = os.path.splitext(os.path.basename(pth))[0]
        notes = []
        try:
            if pth.endswith(".json"): m = load(pth)
            else:
                m, notes = import_drawio([pth], notation)
                for d in m["diagrams"]: d.pop("page", None)
            apply_rules(m, rules)
            iss = check(m)
        except (SystemExit, ValueError, KeyError, TypeError, AttributeError, zlib.error) as e:
            U = ui(class_lang or "en")
            per[name] = f"# {name}\n\n{U['unreadable']}: {e}\n"; rows.append((name, "-", "-", "-", U["unreadable"])); continue
        L = lang or (m.get("rules") or {}).get("report_lang") or m.get("lang", "en")
        class_lang = class_lang or L
        U = ui(L)
        codes_ = Counter(i["code"] for i in iss if i["code"] not in ("S03", "B05", "T01", "D01", "D03"))
        hist.update(set(codes_))
        for i in iss: example.setdefault(i["code"], msg_text(i, class_lang))
        n_err = sum(1 for i in iss if i["severity"] == "error"); n_warn = sum(1 for i in iss if i["severity"] == "warn")
        r = None
        if ref:
            r = max((diff_models(ref, m, by=b_) for b_ in ("name", "id")), key=lambda x: x["flow_recall"])
        recall = f"{r['flow_recall']:.0%}" if r else ""
        def clean(t): return re.sub(r"\?(\d+)(?:\.0)?", r"(no number)", t)
        seen_l = set()
        def once(lst):
            out_ = []
            for i in lst:
                k_ = (i["code"], i["message"])
                if k_ not in seen_l: seen_l.add(k_); out_.append(i)
            return out_
        lines = [f"# {name}", "", counts_text(lang, "counts", n_err, n_warn, len(notes)) + (f", {U['match']}: {recall}" if r else ""), ""]
        main = once(sorted((i for i in iss if i["severity"] in ("error", "warn")), key=teach_weight))[:top]
        if main:
            lines += [f"## {U['main']}", ""] + [f"- **{i['code']}** ({i['diagram']}): {clean(msg_text(i, L))}" for i in main] + [""]
        rest = once(i for i in iss if i not in main and i["severity"] != "info")
        if rest: lines += [f"## {U['also']}", ""] + [f"- {i['code']} ({i['diagram']}): {clean(msg_text(i, L))}" for i in rest] + [""]
        infos = once(i for i in iss if i["severity"] == "info" and i["code"] not in ("S03", "B05", "T01", "D01", "D03"))
        if infos: lines += [f"## {U['names']}", ""] + [f"- {i['code']} ({i['diagram']}): {clean(msg_text(i, L))}" for i in infos] + [""]
        if notes: lines += [f"## {U['drawing']}", ""] + [f"- {n}" for n in notes] + [""]
        if r and r["flows_only_in_first"]:
            lines += [f"## {U['ref_missing']}", ""] + [f"- {a} -> {b}: '{c}'" for a, b, c in r["flows_only_in_first"]] + [""]
        per[name] = "\n".join(lines)
        rows.append((name, n_err, n_warn, f"{len(notes)} / {len(infos)}", recall))
    U = ui(class_lang or "en")
    summ = [f"# {U['class']}", "", f"| {U['student']} | {U['cols']} |", "|---|---|---|---|---|"]
    summ += [f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in rows]
    summ += ["", f"## {U['common']}", "", "| Code | # | |", "|---|---|---|"]
    def cut(t, n=140): return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + " …"
    summ += [f"| {c} | {n} | {U['eg']} {cut(example[c])} |" for c, n in hist.most_common()]
    return per, "\n".join(summ) + "\n"

# ----------------------------------------------------------------- cli

def check_note(m, strict):
    """drawio and mermaid still write their output; with check errors they say so on stderr, and --strict makes it exit 1."""
    n = sum(1 for i in check(m) if i["severity"] == "error")
    if n:
        lang = (m.get("rules") or {}).get("report_lang") or m.get("lang", "en")
        print(msg("CLI.errors", lang, n=n), file=sys.stderr)
    return bool(strict and n)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check"); c.add_argument("model"); c.add_argument("--json", action="store_true")
    c.add_argument("--strict", action="store_true", help="exit 1 on errors and warnings (default: errors only)")
    g = sub.add_parser("drawio"); g.add_argument("model"); g.add_argument("-o", "--out", required=True)
    g.add_argument("--strict", action="store_true", help="exit 1 when check finds errors; warnings never fail this (default: exit 0, one line on stderr)")
    mm = sub.add_parser("mermaid"); mm.add_argument("model"); mm.add_argument("-o", "--out")
    mm.add_argument("--strict", action="store_true", help="exit 1 when check finds errors; warnings never fail this (default: exit 0, one line on stderr)")
    tb = sub.add_parser("tables"); tb.add_argument("model"); tb.add_argument("-o", "--out")
    sr = sub.add_parser("stride"); sr.add_argument("model"); sr.add_argument("-o", "--out")
    sr.add_argument("--privacy", action="store_true", help="LINDDUN privacy categories instead of STRIDE")
    sr.add_argument("--all-flows", action="store_true", help="also list flows inside one zone, not only boundary crossings")
    mt = sub.add_parser("metrics"); mt.add_argument("model")
    orp = sub.add_parser("orient"); orp.add_argument("model"); orp.add_argument("--diagram", type=int, required=True)
    orp.add_argument("--write", action="store_true")
    ar = sub.add_parser("arrange"); ar.add_argument("model"); ar.add_argument("--diagram", type=int, required=True)
    ar.add_argument("--copies", default="", help="e.g. CLI=2,D2=2"); ar.add_argument("--iters", type=int, default=40000)
    ar.add_argument("--seed", type=int, default=7); ar.add_argument("--write", action="store_true")
    lo = sub.add_parser("layout"); lo.add_argument("model"); lo.add_argument("--diagram", type=int)
    lo.add_argument("--tries", type=int, default=4); lo.add_argument("--iters", type=int, default=15000)
    lo.add_argument("--budget", type=int, default=150, help="seconds per page (best result so far is kept)")
    lo.add_argument("--all", action="store_true", help="also redo pages that already have positions")
    lo.add_argument("--write", action="store_true")
    lo.add_argument("--refine", action="store_true", help="polish the saved positions of a page by single-element moves; "
                                                          "a move is kept only if the page ranking gets better")
    li = sub.add_parser("lineage"); li.add_argument("model"); li.add_argument("flow"); li.add_argument("--field")
    so = sub.add_parser("stories"); so.add_argument("model")
    df = sub.add_parser("diff"); df.add_argument("first"); df.add_argument("second")
    df.add_argument("--diagram", type=int, help="compare only this page of JSON models (round-trip of one picture)")
    sy = sub.add_parser("sync"); sy.add_argument("model"); sy.add_argument("drawio"); sy.add_argument("--write", action="store_true")
    gr = sub.add_parser("grade"); gr.add_argument("files", nargs="+"); gr.add_argument("-o", "--out", required=True, help="output folder")
    gr.add_argument("--rules"); gr.add_argument("--reference", help="the teacher's own model (JSON), compared by names")
    gr.add_argument("--lang", choices=["pt", "en", "ru"], help="language of the reports (default: rules report_lang, else each file's)")
    gr.add_argument("--notation", choices=["yourdon", "gane-sarson"], help="force the notation when hand-drawn shapes are ambiguous")
    im = sub.add_parser("import"); im.add_argument("files", nargs="+"); im.add_argument("-o", "--out")
    im.add_argument("--check", action="store_true")
    im.add_argument("--lang", choices=["pt", "en", "ru", "es", "fr", "de", "it"], help="override the detected label language")
    im.add_argument("--levels", choices=["context-is-0", "context-then-0", "neutral"], help="override the detected level naming")
    im.add_argument("--notation", choices=["yourdon", "gane-sarson"], help="override the detected notation")
    for sp in (c, g, mm, tb, sr, mt, li, im, lo, ar, so, orp):
        sp.add_argument("--rules", help="house rules of the course/team (JSON), see references/house-rules.md")
    a = ap.parse_args()
    if a.cmd == "import":
        m, notes = import_drawio(a.files, a.notation)
        if a.lang: m["lang"] = a.lang
        if a.levels: m["levels"] = a.levels
        apply_rules(m, a.rules)
        if a.out:
            with open(a.out, "w", encoding="utf-8") as f: json.dump(m, f, ensure_ascii=False, indent=2)
            print(f"model written to {a.out}")
        else:
            print(json.dumps(m, ensure_ascii=False, indent=2))
        print("\nREAD FROM THE FILE")
        for d in m["diagrams"]:
            ks = {}
            for f in d["flows"]:
                for x in (f["from"], f["to"]): ks.setdefault(kind(m, d, x), set()).add(x)
            print(f"  {d.get('page')}: {len(d['processes'])} process(es) {sorted(d['processes'])}, "
                  f"{len(ks.get('entity', ()))} entities, {len(ks.get('store', ()))} stores, {len(d['flows'])} flows"
                  f" -> treated as {'context diagram' if d['expands'] is None else 'decomposition of ' + disp_pid(d['expands'])}")
        print("  Check this classification; edit the JSON if a shape was read as the wrong element.")
        print("\nDRAWING NOTES (from the .drawio itself)")
        for n in notes or ["none"]: print("  - " + n)
        if a.check:
            print()
            for d in m["diagrams"]: d.pop("page", None)
            iss = check(m); print_report(m, iss)
            sys.exit(1 if any(i["severity"] == "error" for i in iss) else 0)
        return
    if a.cmd == "grade":
        import os
        per, summ = grade(a.files, a.rules, a.reference, lang=a.lang, notation=a.notation)
        os.makedirs(a.out, exist_ok=True)
        for n_, txt in per.items():
            with open(os.path.join(a.out, n_ + ".md"), "w", encoding="utf-8") as f: f.write(txt)
        with open(os.path.join(a.out, "_class.md"), "w", encoding="utf-8") as f: f.write(summ)
        print(summ); print(f"per-student reports in {a.out}/")
        return
    if a.cmd == "sync":
        raw = json.load(open(a.model, encoding="utf-8"))
        pos, notes = sync_positions(raw, a.drawio)
        for di, p_ in pos.items():
            if raw["diagrams"][di].get("expands") is None: continue     # the context page never keeps saved positions
            raw["diagrams"][di]["positions"] = p_
        for n_ in notes: print("note: " + n_)
        print(f"positions read for {len(pos)} page(s)")
        mi, _ = import_drawio([a.drawio])
        r = diff_models(load(a.model), mi)
        if r["flows_only_in_first"] or r["flows_only_in_second"]:
            print("the drawing also differs in content (apply these to the model by hand, then re-run check):")
            for k in ("flows_only_in_first", "flows_only_in_second"):
                for x in r[k]: print(f"  {'only in model  ' if k.endswith('first') else 'only in drawing'}: {x[0]} -> {x[1]}  '{x[2]}'")
        if a.write:
            save_model(a.model, raw, raw.get("lang", "en"))           # sync runs before the model is loaded: no m here
            print(f"positions written into {a.model}")
        else: print("(dry run: add --write to save)")
        return
    if a.cmd == "diff":
        def ld(path, di):
            if not path.endswith(".json"):
                pairs, skipped = [], []
                for ln in open(path, encoding="utf-8"):
                    ln = ln.strip()
                    if not ln or set(ln) <= set("|-: "): continue
                    mm_ = re.match(r"^\s*(?:\d+[.)]\s+)?(.+?)\s*(?:->|→)\s*(.+?)\s*:\s*(.+)$", ln)   # A -> B : label
                    r_ = [c.strip() for c in ln.strip("|").split("|")]
                    if len(r_) >= 3 and r_[0]: pairs.append(r_[:3])
                    elif mm_: pairs.append([mm_.group(1), mm_.group(2), mm_.group(3)])
                    else: skipped.append(ln)
                for sk in skipped: print(f"note: line not read (use 'from | to | label' or 'from -> to : label'): {sk}")
                return {"_pairs": pairs}
            m_ = load(path)
            if di is not None: m_["diagrams"] = [m_["diagrams"][di]]
            return m_
        r = diff_models(ld(a.first, a.diagram), ld(a.second, a.diagram))
        for k, v in r.items():
            if isinstance(v, dict):
                if v: print(f"{k} (probably the same flow, read or named differently)")
                for x, y in v.items(): print(f"  {x}  ~  {y}")
                continue
            if isinstance(v, list):
                print(f"{k} ({len(v)})")
                for x in v: print("  " + (" -> ".join(x[:2]) + f"  '{x[2]}'" if isinstance(x, tuple) else x))
            else: print(f"{k}: {v}")
        return
    m = apply_rules(load(a.model), getattr(a, "rules", None))
    if a.cmd == "lineage":
        start, res = lineage(m, a.flow, a.field)
        print(f"Where the data in '{a.flow}' ({label(m, start['from'])} -> {label(m, start['to'])}) comes from:")
        for fld, chains in res.items():
            print(f"\n  {fld}")
            for c in chains: print("    " + c)
        return
    if a.cmd == "stories":
        rep, unused, outside = check_stories(m)
        if not rep: print("no \"stories\" in the model (see references/approaches.md)"); return
        for name, probs in rep:
            print(f"{'OK  ' if not probs else 'FAIL'} {name}")
            for p_ in probs: print("       " + p_)
            for n_ in outside.get(name, []): print("       note: " + n_)
        if unused: print("\nprocesses no story passes through (add a story for their event, or ask why they exist):\n  " + "\n  ".join(unused))
        sys.exit(1 if any(p for _, p in rep) else 0)
    if a.cmd == "check":
        iss = check(m)
        if a.json: print(json.dumps(iss, ensure_ascii=False, indent=2))
        else: print_report(m, iss)
        failing = ("error", "warn") if a.strict else ("error",)
        sys.exit(1 if any(i["severity"] in failing for i in iss) else 0)
    if a.cmd == "drawio":
        with open(a.out, "w", encoding="utf-8") as f: f.write(to_drawio(m))
        print(f"wrote {a.out} ({len(m['diagrams'])} pages)")
        if check_note(m, a.strict): sys.exit(1)
    if a.cmd == "metrics":
        to_drawio(m)
        lang = (m.get("rules") or {}).get("report_lang") or m.get("lang", "en")
        for d in m["diagrams"]:
            if "_metrics" in d:
                print(diagram_title(m, d)); print("  " + json.dumps(d["_metrics"], ensure_ascii=False))
                for k in ("through", "lab_lab", "lab_line", "detached"):
                    if d["_metric_flows"][k]: print("  " + msg("METRIC." + k, lang, flows="; ".join(d["_metric_flows"][k])))
        print("Targets: zone_intruders 0, crossings 0 (else angle near 90), lines_through_shapes 0, label_overlaps 0, labels_on_shapes 0, "
              "labels_on_other_lines 0, labels_detached 0 (a label must sit on its own arrow). See references/visual.md")
        return
    if a.cmd in ("orient", "arrange", "layout") and a.diagram is not None and not 0 <= a.diagram < len(m["diagrams"]):
        raise SystemExit(f"--diagram {a.diagram}: the model has diagrams 0..{len(m['diagrams']) - 1} (index in \"diagrams\")")
    if a.cmd == "orient":
        raw = json.load(open(a.model, encoding="utf-8"))
        d = m["diagrams"][a.diagram]
        if not d.get("positions"):
            raise SystemExit("orient mirrors existing \"positions\"; this page has none: run layout first")
        pos = orient(m, d, d["positions"])
        if a.write:
            raw["diagrams"][a.diagram]["positions"] = pos
            save_model(a.model, raw, m.get("lang", "en"))
            print("positions re-oriented and written")
        else: print(json.dumps(pos, ensure_ascii=False)); print("(dry run: add --write to save)")
        return
    if a.cmd == "layout":
        raw = json.load(open(a.model, encoding="utf-8"))
        idx = [a.diagram] if a.diagram is not None else range(len(m["diagrams"]))
        for di in idx:
            d = m["diagrams"][di]
            if a.refine:
                if d["expands"] is None or not d.get("positions"):
                    print(f"{diagram_title(m, d)}: nothing to refine (needs saved positions on a lower-level page)"); continue
                print(diagram_title(m, d))
                pos, before, after = refine_positions(m, di, d["positions"], budget=a.budget)
                keys = ("crossings", "lines_through_shapes", "labels_on_shapes", "label_overlaps", "labels_on_other_lines",
                        "labels_detached", "labels_on_zone_lines", "longest_flow")
                print("  before: " + json.dumps({k: before.get(k) for k in keys}))
                print("  after:  " + json.dumps({k: after.get(k) for k in keys}))
                report_misses(m, d, after)
                raw["diagrams"][di]["positions"] = pos
                continue
            if d.get("positions") and not a.all and a.diagram is None:
                print(f"{diagram_title(m, d)}: has positions, kept (use --all to redo)")
                try: saved = _metrics_for(m, di, d["positions"])
                except SystemExit: saved = None          # positions that do not draw: nothing to judge
                report_misses(m, d, saved); continue
            if d["expands"] is None: continue          # the context page has its own radial layout
            print(diagram_title(m, d))
            pos, met = auto_layout(m, di, tries=a.tries, iters=a.iters, budget=a.budget)
            report_misses(m, d, met)
            if pos is not None: raw["diagrams"][di]["positions"] = pos
            else: raw["diagrams"][di].pop("positions", None)
        if a.write:
            save_model(a.model, raw, m.get("lang", "en"))
            print(f"positions written into {a.model}")
        else: print("(dry run: add --write to save)")
        return
    if a.cmd == "arrange":
        cp = {k: int(v) for k, v in (x.split("=") for x in a.copies.split(",") if x)}
        pos, sc, _ = arrange(m, a.diagram, cp, iters=a.iters, seed=a.seed)
        print(f"score {sc:.0f} (100 per crossing, 160 per line through a shape, plus length)")
        print(json.dumps(pos, ensure_ascii=False))
        if a.write:
            raw = json.load(open(a.model, encoding="utf-8"))
            raw["diagrams"][a.diagram]["positions"] = pos
            save_model(a.model, raw, m.get("lang", "en"))
            print(f"positions written into {a.model}")
        return
    if a.cmd in ("tables", "stride"):
        txt = to_tables(m) if a.cmd == "tables" else to_stride(m, privacy=a.privacy, all_flows=a.all_flows)
        if a.out:
            with open(a.out, "w", encoding="utf-8") as f: f.write(txt)
            print(f"wrote {a.out}")
        else: print(txt)
    if a.cmd == "mermaid":
        txt = to_mermaid(m)
        if a.out:
            with open(a.out, "w", encoding="utf-8") as f: f.write(txt)
            print(f"wrote {a.out}")
        else: print(txt)
        if check_note(m, a.strict): sys.exit(1)

if __name__ == "__main__":
    main()
