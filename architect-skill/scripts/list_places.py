"""List the places in a tool that need a second look. It only reads. Python standard library only.

python list_places.py <folder>

It names each place as file:line and what kind it is. Only Python argument flags can show text from a file. It also says what
it left out. A file closed because of its name is only counted, unless every word in the name is an ordinary
one. It does not decide what is wrong: a person or the AI does that.
"""
import ast, json, os, re, sys, warnings
from pathlib import Path

CODE = {".py", ".js", ".ts", ".ps1", ".sh"}
SETTINGS = {".ini", ".cfg", ".conf", ".toml"}
NAMED = {".json", ".yaml", ".yml"}
SETTING_WORDS = set("config configuration settings setting preferences".split())
CHECK_WORDS = set("check checks validate validation verify require".split())
OFF = {"false", "no", "off", "0"}
EMPTY = {"none", "null", ""}
WAY = "a way past a check"
SWITCH_WORDS = set("force skip override ignore allow bypass no without confirmed checked approved yes assume".split())
SWITCH = re.compile(r"(?<![\w-])(?:--?[a-zA-Z][\w-]*|\$[a-zA-Z][\w]*)")
SPLIT = r"[^a-zA-Z]+|(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])"
CLOSED = re.compile(r"(^|[^a-z])(\.?env|secrets?|passwords?|credentials?|tokens?|logins?|private|clients?|outputs?|exports?|mail)([^a-z]|$)", re.I)
# A closed name is shown only if every word in it is on this list. Anything else could be a client, so it is only counted.
HARMLESS = set("""all batch build check common copy csv data docx draft drafts email excel export exports file files format formatter from
    helper helpers html js json main make mail mailer md out output outputs parse pdf post print ps1 py read render report reports run
    schema script scripts send sender sh src test tests to tool tools ts txt upload util utils word write writer xlsx""".split())
BIG = 2_000_000
SKIP = {".git", "node_modules", "__pycache__", ".venv", "venv"}
# Folders that keep old copies. They are not the tool in use, so they are only counted.
RETIRED = {"superseded", "_superseded", "retired", "_retired", "archive", "_archive", "archived", "_archived"}
SAVES = {"write_text", "write_bytes", "to_excel", "to_csv", "to_json", "save", "store", "commit"}
DELETES = {"unlink", "rmtree", "remove", "rmdir", "removedirs"}
MOVES = {"rename", "move", "copy", "copy2", "copyfile", "copytree"}
SENDS = {"sendmail", "send_message", "Send", "post", "urlopen"}
OTHER = [("saves", r"writeFile(Sync)?\(|Set-Content|Out-File|\.store\(|(?<![<>=\-0-9&])>\s*[\"'$\w./]+\s*$"), ("deletes", r"unlink(Sync)?\(|Remove-Item|\brm -|DELETE FROM|DROP TABLE"),
         ("sends", r"sendMail|\.Send\(|Send-MailMessage|method:\s*[\"']POST|Invoke-(RestMethod|WebRequest)|\bcurl\b")]


def harmless(name):
    words = re.findall(r"[^\W_]+", name)  # letters of every alphabet, so no part of a name is dropped
    return bool(words) and all(w.lower() in HARMLESS for w in words)


def show(root, p):
    """The path if every part of it is harmless, the bare name if only that is, or nothing."""
    path = p.relative_to(root)
    return path.as_posix() if all(map(harmless, path.parts)) else p.name if harmless(p.name) else None


def private_plain_name(name):
    if re.search(r"password|passwd|secret|credential|login", name, re.I):
        return True
    # Split at separators, digits and capitals, keeping acronyms together (APIKey).
    words = re.split(SPLIT, name)
    if CLOSED.search(" ".join(words)):
        return True
    return any(re.fullmatch(r"(api|private|access|secret|ssh|encryption)?keys?|keystores?|(access|auth|refresh)tokens?", word, re.I) for word in words)


def words(name):
    return {w.lower() for w in re.split(SPLIT, name)}


def is_setting(p):
    ext = p.suffix.lower()
    return ext in SETTINGS or (ext in NAMED and bool(words(p.stem) & SETTING_WORDS))


def files(root, closed, big, candidates=None):
    """Code, instructions, schemas and plain settings. Private names and data stay closed."""
    for folder, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP and not (Path(folder) / d).is_symlink()
                         and not getattr(Path(folder) / d, "is_junction", lambda: False)() and d.lower() not in RETIRED)
        closed += [show(root, Path(folder) / d) for d in dirs if CLOSED.search(d)]
        dirs[:] = [d for d in dirs if not CLOSED.search(d)]
        for name in sorted(names):
            p = Path(folder) / name
            setting = is_setting(p)
            if p.is_symlink():
                continue
            if not (p.suffix in CODE or p.suffix == ".md" or name.endswith(".schema.json") or setting):
                if candidates is not None and p.suffix.lower() in NAMED and not CLOSED.search(name):
                    if not any(private_plain_name(part) for part in p.relative_to(root).parts) and p.is_file():
                        candidates.add(p)
                continue
            if CLOSED.search(name) or (setting and any(private_plain_name(part) for part in p.relative_to(root).parts)):
                closed.append(show(root, p))
            elif p.stat().st_size >= BIG:
                big.append(p.relative_to(root).as_posix())
            else:
                yield p


def left_out(root):
    """How many folders of old copies were skipped, and how many closed folders hold instructions or code. It opens nothing."""
    old = parts = 0
    for folder, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP and not (Path(folder) / d).is_symlink()
                   and not getattr(Path(folder) / d, "is_junction", lambda: False)()]
        old += sum(d.lower() in RETIRED for d in dirs)
        dirs[:] = [d for d in dirs if d.lower() not in RETIRED]
        for d in [d for d in dirs if CLOSED.search(d)]:
            dirs.remove(d)
            parts += any(n.endswith((".md", *CODE)) for _, _, inside in os.walk(Path(folder) / d) for n in inside)
    return old, parts


def last(node):
    return node.attr if isinstance(node, ast.Attribute) else node.id if isinstance(node, ast.Name) else ""


def switch_name(name):
    return bool(words(name) & SWITCH_WORDS)


def flag_id(flag):
    return flag.lstrip("-$").replace("-", "_").lower()


def text_switches(text, known, instructions=False):
    for line_no, line in enumerate(text.splitlines(), 1):
        for match in SWITCH.finditer(line):
            flag = match.group()
            if instructions and (not flag.startswith("--") or flag_id(flag) in known):
                continue
            if switch_name(flag):
                yield line_no, WAY, "a switch"
                if not instructions:
                    known.add(flag_id(flag))


def settings(p, text, top=False):
    if p.suffix.lower() == ".json":
        # Match whole strings, including escaped quotes, before looking for a colon.
        string = r'"(?:\\.|[^"\\])*"'
        line, start, depth = 1, 0, 0
        for match in re.finditer(rf'({string})(?:\s*:\s*({string}|[\w.+-]*))?|[{{}}\[\]]', text):
            key, value = match.groups()
            if key is None:
                depth += 1 if match.group() in "[{" else -1
            elif value is not None and (not top or depth == 1):
                line += text.count("\n", start, match.start())
                start = match.start()
                yield line, json.loads(key), json.loads(value) if value.startswith('"') else value
    else:
        for line, raw in enumerate(text.splitlines(), 1):
            if top and (raw[:1].isspace() or raw.startswith("-") or ":" not in raw):
                continue
            match = re.match(r"""^\s*(?:-\s+)?("[^"]+"|'[^']+'|[^=:#;]+?)\s*[:=]\s*(.*)""", raw)
            if match:
                key, value = match.groups()
                yield line, key, re.split(r"\s*[#;]", value, maxsplit=1)[0]


def setting_places(p, text):
    for line, key, value in settings(p, text):
        name = words(key)
        value = value.strip().strip("\"'").strip().lower()
        if name & SWITCH_WORDS:
            show_switch = value not in OFF and value not in EMPTY
        else:
            show_switch = bool(name & CHECK_WORDS) and value in OFF
        if show_switch:
            yield line, WAY, "a setting"


def stops(body):
    for node in body:
        if isinstance(node, (ast.Raise, ast.Return, ast.Continue)):
            return True
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            func = node.value.func
            owner = last(getattr(func, "value", None))
            if (last(func) == "exit" and owner in ("", "sys")) or (last(func) == "error" and owner == "parser"):
                return True
    return False


def control(node, names, sources):
    """Follow option names and simple assignments back to their source."""
    if isinstance(node, ast.Name):
        return names.get(node.id) or (node.id if switch_name(node.id) else None)
    if isinstance(node, ast.Call):
        method = last(node.func)
        key = getattr(node.args[0], "value", "") if node.args else ""
        if method == "getenv":
            return key if isinstance(key, str) and switch_name(key) else "environment"
        if method != "get" or not isinstance(node.func, ast.Attribute):
            return None
        node = node.func.value
    elif isinstance(node, ast.Subscript):
        key = getattr(node.slice, "value", "")
        node = node.value
    elif isinstance(node, ast.Attribute):
        key = node.attr
        node = node.value
    else:
        return None
    while isinstance(node, (ast.Attribute, ast.Subscript, ast.Name)):
        if last(node).lower() in sources:
            return key if isinstance(key, str) and key else "setting"
        node = getattr(node, "value", None)
    return None


def stop_controls(test, names, sources):
    for join in ast.walk(test):
        if not isinstance(join, ast.BoolOp) or not isinstance(join.op, ast.And):
            continue
        for term in join.values:
            if isinstance(term, ast.UnaryOp) and isinstance(term.op, ast.Not):
                choices = [term.operand]
            elif isinstance(term, ast.Compare) and isinstance(term.ops[0], ast.NotEq):
                choices = [term.left, term.comparators[0]]
            else:
                continue
            for choice in choices:
                name = control(choice, names, sources)
                if name:
                    yield name
                    break


def ways_past(tree, known):
    switches, names, used, guarded = {}, {}, set(), set()
    sources = {"args", "arguments", "opts", "options", "flags", "settings", "config", "cfg", "environ", "env", "argv"}
    nodes = list(ast.walk(tree))
    for node in nodes:
        if isinstance(node, ast.Call) and last(node.func) == "add_argument":
            flags = [a.value for a in node.args if isinstance(a, ast.Constant) and isinstance(a.value, str) and a.value.startswith("-")]
            if not flags:
                continue
            kw = {k.arg: getattr(k.value, "value", None) for k in node.keywords}
            flag = next((f for f in flags if f.startswith("--")), flags[0])
            dest = kw.get("dest") or flag.lstrip("-").replace("-", "_")
            if not isinstance(dest, str):
                continue
            names[dest] = dest
            known.update(map(flag_id, flags))
            action = kw.get("action")
            if action in ("store_true", "store_false", "store_const") and (switch_name(dest) or any(map(switch_name, flags))):
                switches[dest] = (node.lineno, WAY, flag)
        elif isinstance(node, ast.arg) and last(node.annotation) == "bool":
            names[node.arg] = node.arg
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            args = node.args
            positional = args.posonlyargs + args.args
            defaults = zip(positional[len(positional) - len(args.defaults):], args.defaults)
            for arg, default in [*defaults, *zip(args.kwonlyargs, args.kw_defaults)]:
                if isinstance(default, ast.Constant) and isinstance(default.value, bool):
                    names[arg.arg] = arg.arg

    for node in nodes:
        if not isinstance(node, ast.Assign):
            continue
        targets = [t.id for t in node.targets if isinstance(t, ast.Name)]
        if isinstance(node.value, ast.Call) and last(node.value.func) == "parse_args":
            sources.update(t.lower() for t in targets)
        origin = control(node.value, names, sources)
        if origin:
            names.update(dict.fromkeys(targets, origin))

    for node in nodes:
        if not isinstance(node, (ast.If, ast.IfExp, ast.While, ast.Assert)):
            continue
        controls = {control(n, names, sources) for n in ast.walk(node.test)} - {None}
        used.update(controls)
        if not isinstance(node, ast.If):
            continue
        active = {name for name in controls if name in switches or switch_name(name)}
        if stops(node.body):
            active.update(stop_controls(node.test, names, sources))
            guarded.update(active)
        if active:
            known.update(map(flag_id, active))
            flag = next((switches[name][2] for name in sorted(active) if name in switches), "a switch or setting")
            yield node.lineno, WAY, flag
    for name in sorted(set(switches) - guarded):  # also one that no `if` uses, such as `return args.force or ok(row)`
        yield switches[name]


def file_checks(tree, root, script):
    """Follow literal paths, loaded mappings and their keys through simple assignments."""
    def path(node, names):
        if isinstance(node, ast.Name):
            return script if node.id == "__file__" else names.get(node.id)
        if isinstance(node, ast.Attribute) and node.attr == "parent":
            base = path(node.value, names)
            return base.parent if isinstance(base, Path) else None
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            base = path(node.left, names)
            if isinstance(base, Path) and isinstance(node.right, ast.Constant) and isinstance(node.right.value, str):
                return base / node.right.value
        if isinstance(node, ast.Call):
            method = last(node.func)
            if method in ("open", "Path") and node.args and isinstance(node.func, ast.Name):
                arg = node.args[0]
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    return root / arg.value
                return path(arg, names)
            if isinstance(node.func, ast.Attribute):
                base = path(node.func.value, names)
                if method in ("read_text", "open", "resolve"):
                    return base
                if method == "with_name" and isinstance(base, Path) and node.args:
                    name = getattr(node.args[0], "value", None)
                    if isinstance(name, str) and Path(name).name == name:
                        return base.parent / name

    def source(node, names):
        if isinstance(node, ast.Name):
            return names.get(node.id)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.args:
            owner, method = node.func.value, node.func.attr
            if last(owner) in ("json", "yaml") and method in ("load", "loads", "safe_load", "full_load"):
                p = path(node.args[0], names)
                if isinstance(p, Path) and p.suffix.lower() in NAMED:
                    return p, None
            if method == "get":
                key = getattr(node.args[0], "value", None)
                node = owner
            else:
                return path(node, names)
        elif isinstance(node, ast.Subscript):
            key = getattr(node.slice, "value", None)
            node = node.value
        else:
            return path(node, names)
        mapping = names.get(node.id) if isinstance(node, ast.Name) else None
        if isinstance(mapping, tuple) and mapping[1] is None and isinstance(key, str):
            return mapping[0], key

    def keys(test, names):
        if isinstance(test, ast.BoolOp):
            for term in test.values:
                yield from keys(term, names)
        elif isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not):
            yield from keys(test.operand, names)
        elif isinstance(test, ast.Compare) and len(test.ops) == 1:
            if isinstance(test.ops[0], (ast.Is, ast.IsNot, ast.Eq, ast.NotEq)):
                left, right = test.left, test.comparators[0]
                for literal, other in ((left, right), (right, left)):
                    if isinstance(literal, ast.Constant) and isinstance(literal.value, bool):
                        yield from keys(other, names)
        else:
            ref = source(test, names)
            if isinstance(ref, tuple) and ref[1] is not None:
                yield ref

    def stopping(body):
        return stops(body) or any(isinstance(n, ast.If) and (stopping(n.body) or stopping(n.orelse)) for n in body)

    def visit(node, names):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.If, ast.For, ast.While)):
            names = names.copy()
        if isinstance(node, ast.If) and (stopping(node.body) or stopping(node.orelse)):
            for p, key in keys(node.test, names):
                yield node.lineno, p, key
        if isinstance(node, ast.withitem) and isinstance(node.optional_vars, ast.Name):
            names[node.optional_vars.id] = path(node.context_expr, names)
            return
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            value = source(node.value, names)
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for target in targets:
                for part in ast.walk(target):  # a name set in a pair can't be followed, so forget it
                    if isinstance(part, ast.Name) and isinstance(part.ctx, ast.Store):
                        names.pop(part.id, None)
                if isinstance(target, ast.Name):
                    names[target.id] = value
            return
        if isinstance(node, ast.arg):
            names.pop(node.arg, None)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            names.pop(node.id, None)
        for child in ast.iter_child_nodes(node):
            yield from visit(child, names)

    yield from visit(tree, {})


def python_places(tree, used):
    out = list(ways_past(tree, used["flags"]))
    looks = any(isinstance(n, ast.Call) and last(n.func) in {"exists", "is_file", "isfile"} for n in ast.walk(tree))
    note = "the file has an exists check, so see what it covers" if looks else "no exists check anywhere in this file"
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            name = last(n.func)
            words = [a.value for a in n.args if isinstance(a, ast.Constant) and isinstance(a.value, str)]
            # open("a.txt", "w") and io.open("a.txt", "w") have the mode second. Path("a.txt").open("w") has it first.
            file_first = isinstance(n.func, ast.Name) or last(getattr(n.func, "value", None)) in {"io", "codecs", "builtins", "gzip"}
            modes = [k.value for k in n.keywords if k.arg == "mode"] + n.args[file_first:]
            writes = any(isinstance(m, ast.Constant) and re.fullmatch(r"[wa][bt+]*", str(m.value)) for m in modes)
            if name in SAVES or (name == "open" and writes):
                out.append((n.lineno, "saves", f"{name}: {note}"))
            elif name in DELETES:
                out.append((n.lineno, "deletes", name))
            elif name in MOVES:
                out.append((n.lineno, "moves or copies over", f"{name}: {note}"))
            elif name in SENDS:
                out.append((n.lineno, "sends", name))
            elif name == "add_argument" and words and words[0].startswith("-"):
                kw = {k.arg: getattr(k.value, "value", None) for k in n.keywords}
                if not kw.get("required") and not str(kw.get("action", "")).startswith(("store_", "count", "version", "help")):
                    flag = next((w for w in words if w.startswith("--")), words[0])
                    out.append((n.lineno, "input that can be left out", f"{flag}: {'named' if flag in used['md'] else 'NOT named'} in the instructions"))
        elif isinstance(n, (ast.For, ast.comprehension)):
            it = n.iter
            if isinstance(it, ast.BoolOp) and isinstance(it.op, ast.Or) and isinstance(it.values[-1], (ast.List, ast.Dict, ast.Tuple)):
                keys = [c.value for c in ast.walk(it) if isinstance(c, ast.Constant) and isinstance(c.value, str)]
                out.append((it.lineno, "check that does nothing when its list is empty", keys[0] if keys and re.fullmatch(r"[a-z_]{2,40}", keys[0]) else "a loop"))
        elif isinstance(n, (ast.If, ast.IfExp)):
            keys = []
            for c in ast.walk(n.test):
                if isinstance(c, ast.Compare) and any(isinstance(x, ast.Constant) and x.value is None for x in c.comparators):
                    keys += [a.value for a in ast.walk(c.left) if isinstance(a, ast.Constant) and isinstance(a.value, str)]
            keys = sorted({k for k in keys if re.fullmatch(r"\w{2,40}", k)})
            if keys:
                out.append((n.lineno, "math or check that changes when a value is missing", ", ".join(keys)))
        elif isinstance(n, ast.Assert):
            out.append((n.lineno, "check that can be turned off", "assert"))
        elif isinstance(n, ast.ExceptHandler) and all(isinstance(b, (ast.Pass, ast.Continue)) for b in n.body):
            out.append((n.lineno, "error that is ignored", "except"))
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if used["names"].get(n.name, 0) < 2 and not n.name.startswith("__") and n.name != "main" and not n.name.startswith("test"):
                out.append((n.lineno, "written but never called", n.name))
            read = {x.id for x in ast.walk(n) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Load)}
            for x in ast.walk(n):
                if isinstance(x, ast.Assign) and len(x.targets) == 1 and isinstance(x.targets[0], ast.Name) and x.targets[0].id not in read and not x.targets[0].id.startswith("_"):
                    out.append((x.lineno, "value that is set but never used", x.targets[0].id))
    return out


def schema_places(node, text, where=""):
    out = []
    if isinstance(node, dict):
        if isinstance(node.get("properties"), dict):
            needed = node.get("required") if isinstance(node.get("required"), list) else []
            for key in node["properties"]:
                if key not in needed:
                    out.append((text[:text.find(f'"{key}"')].count("\n") + 1, "field that can be left out", key))
        for value in node.values():
            out += schema_places(value, text)
    elif isinstance(node, list):
        for value in node:
            out += schema_places(value, text)
    return out


def switch_lines(p, text):
    is_json = p.suffix.lower() == ".json"
    if is_json and not isinstance(json.loads(text), dict):
        return {}
    lines = {}
    for line, key, value in settings(p, text, top=True):
        if not is_json:
            key, value = key.strip("\"'"), value.strip().strip("\"'")
        if value.lower() in {"true", "false", "yes", "no", "on", "off"}:
            lines[key] = line
        else:
            lines.pop(key, None)
    return lines


def list_places(root):
    root, rows, unread = Path(root), [], []
    texts, closed, big = {}, [], []
    candidates, checks = set(), {}
    for p in files(root, closed, big, candidates):
        try:
            texts[p] = p.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            unread.append(p.relative_to(root).as_posix())
    used = {"md": "\n".join(t for p, t in texts.items() if p.suffix == ".md"), "names": {}, "flags": set()}
    for p, t in texts.items():
        if p.suffix in CODE:
            for word in re.findall(r"[A-Za-z_]\w*", t):
                used["names"][word] = used["names"].get(word, 0) + 1
    for p, t in texts.items():
        name = p.relative_to(root).as_posix()
        if p.suffix == ".md":
            continue
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                tree = ast.parse(t) if p.suffix == ".py" else None
            if tree:
                found = python_places(tree, used)
                for line, target, key in file_checks(tree, root, p):
                    checks.setdefault(target, []).append((name, line, key))
            elif name.lower().endswith(".schema.json"):
                found = schema_places(json.loads(t), t)
            elif is_setting(p):
                found = list(setting_places(p, t))
            else:
                found = list(text_switches(t, used["flags"]))
        except (SyntaxError, ValueError, RecursionError):
            unread.append(name)
            continue
        if p.suffix in CODE:  # also the short scripts that sit inside a Python file as text
            seen = {(line, kind) for line, kind, _ in found}
            for i, line in enumerate(t.splitlines(), 1):
                for kind, pattern in OTHER:
                    if (p.suffix != ".py" or kind == "deletes" or ".store(" in line) and (i, kind) not in seen and re.search(pattern, line):
                        found.append((i, kind, "in a script or a text"))
        rows += [(kind, name, line, what) for line, kind, what in sorted(set(found))]
    seen = {(name, line) for kind, name, line, _ in rows if kind == WAY}
    for p, uses in checks.items():
        if p not in candidates and (p not in texts or not is_setting(p)):
            continue
        name = p.relative_to(root).as_posix()
        try:
            if p in candidates and p.stat().st_size >= BIG:
                big.append(name)
                continue
            lines = switch_lines(p, texts[p] if p in texts else p.read_text(encoding="utf-8"))
        except (OSError, ValueError, RecursionError):
            unread.append(name)
            continue
        for script, line, key in uses:
            if key in lines:
                if (script, line) not in seen:
                    rows.append((WAY, script, line, "a switch or setting"))
                    seen.add((script, line))
                rows.append((WAY, name, lines[key], "a setting"))
    for p, t in texts.items():
        if p.suffix == ".md":
            name = p.relative_to(root).as_posix()
            rows.extend((kind, name, line, what) for line, kind, what in text_switches(t, used["flags"], True))
    return sorted(set(rows)), sorted(set(unread)), sum(p.suffix in CODE for p in texts), closed, sorted(big)


if __name__ == "__main__":
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
        sys.exit("Give one folder: python list_places.py <folder>")
    sys.stdout.reconfigure(encoding="utf-8")
    rows, unread, scripts, closed, big = list_places(sys.argv[1])
    print(f"{len(rows)} places in {scripts} script(s). Judge each one. A place on this list is not a problem yet.")
    if closed:
        print(f"{len(closed)} file(s) or folder(s) stayed closed because of their names. This list does not cover them.")
        for name in sorted(filter(None, closed)):
            print(f"- closed: {name}")
    old, parts = left_out(sys.argv[1])
    if parts:
        print(f"{parts} closed folder(s) hold instructions or code. If one is part of the tool, and not private or client data, "
              "run this again on that folder.")
    if old:
        print(f"{old} folder(s) of old copies were left out.")
    if big:
        print(f"{len(big)} file(s) were too big to read. This list does not cover them.")
        for name in big:
            print(f"- too big: {name}")
    kind = ""
    for k, name, line, what in rows:
        if k != kind:
            kind = k
            print(f"\n{k}")
        print(f"- {name}:{line} {what}")
    for name in unread:
        print(f"\ncould not read: {name}")
