"""Build the calculator copy of the suite into calc/.

The TI-84 Evo gives Python about 57 KB, and compiling a source file
needs about twice its size in temporary memory. The readable source in
the repo loads far more than that, so this build rewrites it:

  * every exam-tool menu item becomes its own small module, loaded only
    when the item is picked (ZZUI.run unloads it again afterwards);
  * support code is regrouped by which menu items use it, so an item
    loads only the functions it actually needs, in files of a few KB;
  * imports move inside the functions that use them;
  * comments, docstrings and blank lines are stripped.

Logic is untouched: each function body is copied verbatim apart from the
import lines added at its top. ASTART, ZZMENU and the thermo table parts
(ZZTDAT1..4) are copied stripped. The picture programs are not built:
the Evo has no ti_draw module.

Run:  python tools/build_calc.py            (writes calc/)
"""

import ast
import io
import os
import sys
import symtable
import tokenize
import builtins

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "calc")

PROGRAMS = ["MOLAR", "STOICH", "GAS", "GASMIX", "EMPIRIC", "BONDS", "SIGMAPI",
            "RXN", "QNUM", "SHAPE", "THERMO", "HEAT", "MEASURE"]
LIB = ["ZZNUM", "ZZELEM", "ZZION", "ZZEQN", "ZZGASL", "ZZSTO", "ZZEMP", "ZZQN",
       "ZZCHEM", "ZZATOM", "ZZBOND", "ZZRXN", "ZZTHERM", "ZZHEAT", "ZZMEAS",
       "ZZNAME", "ZZHESS", "ZZRYD"]
CORE = "ZZUI"                       # kept whole: programs and ASTART need it
COPY = ["ASTART", "ZZMENU", "ZZTDAT1", "ZZTDAT2", "ZZTDAT3", "ZZTDAT4"]          # picture programs need ti_draw: not on the Evo
GROUP_LIMIT = 3500                  # bytes of stripped code per module
MODE = "pack"                       # "exact": one file per set of menu items
SMALL_CONST = 160                   # literal constants this short are copied
BUILTINS = set(dir(builtins)) | {"__name__"}


# ----------------------------------------------------------------------
# stripping
# ----------------------------------------------------------------------

def compact(src):
    """Re-emit code with one space per indent level and only the spaces
    tokens need. Every stored byte costs Python memory on the Evo (about
    a third of a byte each), so this matters. The parse tree must come
    out identical, or the build stops."""
    toks = list(tokenize.generate_tokens(io.StringIO(src).readline))
    out = []
    depth = 0
    paren = 0
    line = []
    prev = None
    word = (tokenize.NAME, tokenize.NUMBER, tokenize.STRING)

    def flush():
        if line:
            out.append("".join(line))
        del line[:]

    for t in toks:
        tt = t.type
        if tt == tokenize.INDENT:
            depth += 1
            continue
        if tt == tokenize.DEDENT:
            depth -= 1
            continue
        if tt in (tokenize.NEWLINE, tokenize.NL):
            if paren == 0:
                flush()
                prev = None
            continue
        if tt in (tokenize.COMMENT, tokenize.ENDMARKER):
            continue
        if not line:
            line.append(" " * depth)
        elif prev is not None:
            # a space only where two words would otherwise merge
            if prev.type in word and tt in word:
                line.append(" ")
            elif prev.type == tokenize.NUMBER and t.string[:1] == ".":
                line.append(" ")
            elif prev.type == tokenize.OP and prev.string == "." and tt == tokenize.NUMBER:
                line.append(" ")
        line.append(t.string)
        if tt == tokenize.OP:
            if t.string in "([{":
                paren += 1
            elif t.string in ")]}":
                paren -= 1
        prev = t
    flush()
    res = "\n".join(out) + "\n"
    if ast.dump(ast.parse(res)) != ast.dump(ast.parse(src)):
        raise SystemExit("compact changed the code")
    return res


def strip(src):
    """Drop comments, docstrings and blank lines; code text unchanged."""
    tree = ast.parse(src)
    drop = set()
    lone = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef)):
            b = node.body
            if b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) \
                    and isinstance(b[0].value.value, str):
                if len(b) == 1 and not isinstance(node, ast.Module):
                    lone[b[0].lineno] = (b[0].end_lineno, b[0].col_offset)
                for ln in range(b[0].lineno, b[0].end_lineno + 1):
                    drop.add(ln)
    cut = {}
    for t in tokenize.generate_tokens(io.StringIO(src).readline):
        if t.type == tokenize.COMMENT:
            cut.setdefault(t.start[0], t.start[1])
    out = []
    for i, line in enumerate(src.split("\n"), 1):
        if i in lone:
            out.append(" " * lone[i][1] + "pass")
            continue
        if i in drop:
            continue
        if i in cut:
            line = line[:cut[i]].rstrip()
        if line.strip():
            out.append(line.rstrip())
    res = "\n".join(out) + "\n"
    ast.parse(res)
    return res


# ----------------------------------------------------------------------
# reading the source
# ----------------------------------------------------------------------

class Node:
    def __init__(self, mod, name, kind, ast_node, src_lines):
        self.mod = mod
        self.name = name
        self.kind = kind              # def, class, const, assign
        self.ast = ast_node
        self.lines = src_lines
        self.refs = set()             # (mod, name) used inside functions
        self.toprefs = set()          # (mod, name) needed at module level
        self.local_imports = []       # ImportFrom nodes inside functions
        self.uses_math = False
        self.sig = set()
        self.group = None
        self.size = 0

    @property
    def key(self):
        return (self.mod, self.name)


def is_small_const(node):
    if not isinstance(node, ast.Assign) or len(node.targets) != 1:
        return False
    if not isinstance(node.targets[0], ast.Name):
        return False
    v = node.value
    simple = isinstance(v, ast.Constant) or (
        isinstance(v, ast.UnaryOp) and isinstance(v.operand, ast.Constant))
    if isinstance(v, ast.Tuple):
        simple = all(isinstance(e, ast.Constant) for e in v.elts)
    return simple and len(ast.unparse(node)) <= SMALL_CONST


def global_names_in(table):
    """Global names referenced by a symtable function/class scope and the
    scopes nested inside it (minus names bound in an enclosing scope)."""
    out = set()
    for s in table.get_symbols():
        if s.is_global() and s.is_referenced():
            out.add(s.get_name())
    for child in table.get_children():
        for n in global_names_in(child):
            # a nested scope's free name may be bound by this scope
            try:
                sym = table.lookup(n)
                if sym.is_local() or sym.is_parameter():
                    continue
            except KeyError:
                pass
            out.add(n)
    return out


def load(mod):
    path = os.path.join(ROOT, mod + ".py")
    src = open(path, encoding="utf-8").read()
    tree = ast.parse(src)
    lines = src.split("\n")
    imports = {}                      # local name -> (srcmod, srcname)
    nodes = []
    other = []
    for n in tree.body:
        if isinstance(n, ast.ImportFrom) and (n.module or "").startswith("ZZ"):
            for a in n.names:
                imports[a.asname or a.name] = (n.module, a.name)
        elif isinstance(n, ast.Import):
            for a in n.names:
                if a.name not in ("math", "sys", "gc"):
                    raise SystemExit(mod + ": unexpected import " + a.name)
        elif isinstance(n, ast.FunctionDef):
            nodes.append(Node(mod, n.name, "def", n, lines))
        elif isinstance(n, ast.ClassDef):
            nodes.append(Node(mod, n.name, "class", n, lines))
        elif isinstance(n, ast.Assign):
            names = [t.id for t in n.targets if isinstance(t, ast.Name)]
            if len(names) != 1:
                raise SystemExit(mod + ":" + str(n.lineno) + " unsupported assignment")
            kind = "const" if is_small_const(n) else "assign"
            nodes.append(Node(mod, names[0], kind, n, lines))
        elif isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant):
            pass                      # docstring
        else:
            other.append(n)
    st = symtable.symtable(src, path, "exec")
    scopes = {c.get_name(): c for c in st.get_children()}
    return src, tree, imports, nodes, other, scopes


# ----------------------------------------------------------------------
# build
# ----------------------------------------------------------------------

class Build:
    def __init__(self):
        self.nodes = {}               # (mod, name) -> Node
        self.mods = {}
        self.items = []               # (prog, idx, handler, label)
        self.menus = {}               # prog -> (title, labels, handlers)

    def read(self):
        for mod in LIB + [CORE] + PROGRAMS:
            src, tree, imports, nodes, other, scopes = load(mod)
            self.mods[mod] = {"imports": imports, "nodes": nodes, "scopes": scopes,
                              "src": src}
            for nd in nodes:
                self.nodes[nd.key] = nd
            if mod in PROGRAMS:
                calls = [o for o in other if isinstance(o, ast.Expr)
                         and isinstance(o.value, ast.Call)
                         and getattr(o.value.func, "id", "") == "run"]
                if len(calls) != 1 or len(other) != 1:
                    raise SystemExit(mod + ": expected exactly one run(...) call")
                args = calls[0].value.args
                title = ast.literal_eval(args[0])
                labels = ast.literal_eval(args[1])
                handlers = [e.id for e in args[2].elts]
                self.menus[mod] = (title, labels, handlers)
                for i, h in enumerate(handlers):
                    self.items.append((mod, i + 1, h, labels[i]))
            elif other:
                raise SystemExit(mod + ": unexpected top-level code")

    def resolve(self, mod, name):
        """Name as seen in module mod -> defining (mod, name) or None."""
        seen = 0
        while seen < 10:
            seen += 1
            info = self.mods.get(mod)
            if info is None:
                return None
            if (mod, name) in self.nodes:
                return (mod, name)
            imp = info["imports"].get(name)
            if not imp:
                return None
            mod, name = imp
        return None

    def analyse(self):
        for mod, info in self.mods.items():
            for nd in info["nodes"]:
                n = nd.ast
                fn_globals = set()
                top = set()
                if nd.kind in ("def", "class"):
                    table = info["scopes"].get(nd.name)
                    fn_globals = global_names_in(table)
                    if nd.kind == "def":
                        for d in n.args.defaults + n.args.kw_defaults:
                            if d is not None:
                                top |= {x.id for x in ast.walk(d) if isinstance(x, ast.Name)}
                    for sub in ast.walk(n):
                        if isinstance(sub, ast.ImportFrom) and (sub.module or "").startswith("ZZ"):
                            nd.local_imports.append(sub)
                else:
                    top = {x.id for x in ast.walk(n.value) if isinstance(x, ast.Name)}
                local_imported = set()
                for li in nd.local_imports:
                    for a in li.names:
                        local_imported.add(a.asname or a.name)
                for name in fn_globals:
                    if name == "math":
                        nd.uses_math = True
                        continue
                    if name in BUILTINS or name in ("sys", "gc"):
                        continue
                    if name in local_imported:
                        continue
                    r = self.resolve(mod, name)
                    if r is None:
                        raise SystemExit(mod + "." + nd.name + ": unresolved " + name)
                    nd.refs.add(r)
                for name in top:
                    if name == "math":
                        nd.uses_math = True
                        continue
                    if name in BUILTINS:
                        continue
                    r = self.resolve(mod, name)
                    if r is None:
                        raise SystemExit(mod + "." + nd.name + ": unresolved top " + name)
                    nd.toprefs.add(r)
                # locally imported names are reached too
                for li in nd.local_imports:
                    for a in li.names:
                        r = self.resolve(li.module, a.name)
                        if r is None:
                            raise SystemExit(mod + ": bad local import " + a.name)
                        nd.refs.add(r)

    def signatures(self):
        def reach(start, tag):
            todo = [start]
            seen = set()
            while todo:
                k = todo.pop()
                if k in seen or k not in self.nodes:
                    continue
                seen.add(k)
                nd = self.nodes[k]
                nd.sig.add(tag)
                todo += list(nd.refs) + list(nd.toprefs)
        for prog, idx, h, label in self.items:
            reach((prog, h), (prog, idx))
        # the menu itself (ZZUI.run and what it calls) is needed by every item
        reach((CORE, "run"), ("MENU", 0))
        for nd in self.nodes.values():
            if nd.mod in LIB and not nd.sig:
                nd.sig.add(("UNUSED", 0))

    # ---- text of one node, with imports placed inside its functions ----

    def node_text(self, nd, home):
        """Source text of nd for module `home`; returns (text, top_needs)."""
        lines = nd.lines
        n = nd.ast
        text_lines = lines[n.lineno - 1:n.end_lineno]
        base = n.lineno
        edits = []                   # (line_index, remove_count, new_lines)

        def insert_imports(fn):
            names = self.fn_refs(fn, nd)
            body = fn.body
            first = body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) \
                    and isinstance(first.value.value, str) and len(body) > 1:
                first = body[1]
            ind = " " * first.col_offset
            new = self.import_lines(names, home, ind)
            if new:
                edits.append((first.lineno - base, 0, new))

        if nd.kind == "def":
            insert_imports(n)
        elif nd.kind == "class":
            for m in n.body:
                if isinstance(m, ast.FunctionDef):
                    insert_imports(m)
        if nd.kind in ("def", "class"):
            for li in nd.local_imports:
                ind = " " * li.col_offset
                by = {}
                for a in li.names:
                    r = self.resolve(li.module, a.name)
                    g = self.nodes[r].group
                    by.setdefault(g, []).append(a.name + (" as " + a.asname if a.asname else ""))
                new = [ind + "from " + g + " import " + ", ".join(v) for g, v in sorted(by.items())]
                edits.append((li.lineno - base, li.end_lineno - li.lineno + 1, new))
        # bottom-up; at the same line replace the old import before inserting
        for at, rm, new in sorted(edits, key=lambda e: (-e[0], 0 if e[1] else 1)):
            text_lines[at:at + rm] = new
        return "\n".join(text_lines)

    def fn_refs(self, fn, nd):
        """Cross-module names one function (with its nested scopes) uses."""
        info = self.mods[nd.mod]
        src = ast.unparse(fn)
        try:
            st = symtable.symtable(src, "x", "exec")
            table = st.get_children()[0]
            names = global_names_in(table)
        except Exception:
            names = {x.id for x in ast.walk(fn) if isinstance(x, ast.Name)}
        local_imported = set()
        for sub in ast.walk(fn):
            if isinstance(sub, ast.ImportFrom) and (sub.module or "").startswith("ZZ"):
                for a in sub.names:
                    local_imported.add(a.asname or a.name)
        out = []
        for name in sorted(names):
            if name in BUILTINS or name in ("math", "sys", "gc") or name in local_imported:
                continue
            r = self.resolve(nd.mod, name)
            if r is None:
                continue
            out.append((name, r))
        return out

    def import_lines(self, names, home, ind):
        by = {}
        for local, r in names:
            tgt = self.nodes[r]
            if tgt.group == home:
                continue
            if tgt.kind == "const" and home not in (CORE,):
                continue            # small literals are copied into the module
            src_name = r[1]
            by.setdefault(tgt.group, []).append(
                src_name if src_name == local else src_name + " as " + local)
        out = []
        for g in sorted(by):
            out.append(ind + "from " + g + " import " + ", ".join(sorted(set(by[g]))))
        return out

    # ---- grouping ----

    def group(self):
        self.groups = {}              # name -> [nodes]
        counter = {}

        def new_group(prefix):
            counter[prefix] = counter.get(prefix, 0) + 1
            return prefix + str(counter[prefix])

        for nd in self.nodes.values():
            nd.size = len(strip(ast.unparse(nd.ast)))

        def first_use(nd):
            items = sorted(s for s in nd.sig if s[0] not in ("MENU", "UNUSED"))
            return items[0] if items else ("~", 0)

        for mod in LIB + PROGRAMS:
            nodes = [nd for nd in self.mods[mod]["nodes"]]
            # functions used by the same menu items sit next to each other,
            # then files are packed up to GROUP_LIMIT bytes
            nodes.sort(key=lambda nd: (tuple(sorted(nd.sig)), first_use(nd)))
            prefix = ("ZZ" + mod[2:5]) if mod in LIB else ("ZY" + mod[:4])
            cur = None
            size = 0
            cur_sig = None
            for nd in nodes:
                sig = tuple(sorted(nd.sig))
                fits = cur is not None and size + nd.size <= GROUP_LIMIT
                if not fits or (MODE == "exact" and sig != cur_sig):
                    cur = new_group(prefix)
                    self.groups[cur] = []
                    size = 0
                    cur_sig = sig
                self.groups[cur].append(nd)
                nd.group = cur
                size += nd.size
        for nd in self.mods[CORE]["nodes"]:
            nd.group = CORE

    def emit_group(self, gname, nodes):
        home = gname
        parts = []
        top_imports = {}
        consts = []
        need_math = any(nd.uses_math for nd in nodes)
        for nd in nodes:
            # constants used by functions here are copied in, not imported
            for r in sorted(nd.refs | nd.toprefs):
                tgt = self.nodes[r]
                if tgt.group != home and tgt.kind == "const" and r not in consts:
                    consts.append(r)
                elif tgt.group != home and r in nd.toprefs:
                    top_imports.setdefault(tgt.group, set()).add(r[1])
        head = []
        if need_math:
            head.append("import math")
        for g in sorted(top_imports):
            head.append("from " + g + " import " + ", ".join(sorted(top_imports[g])))
        for r in consts:
            c = self.nodes[r]
            local_names = [c.name]
            head.append(ast.unparse(c.ast))
        for nd in nodes:
            parts.append(self.node_text(nd, home))
        return "\n".join(head + [""] + parts) + "\n"

    def emit_core(self):
        info = self.mods[CORE]
        src_lines = info["src"].split("\n")
        parts = ["import math"] if any(nd.uses_math for nd in info["nodes"]) else []
        consts = []
        for nd in info["nodes"]:
            for r in sorted(nd.toprefs):
                tgt = self.nodes[r]
                if tgt.group != CORE:
                    if tgt.kind == "const":
                        consts.append(ast.unparse(tgt.ast))
                    else:
                        raise SystemExit("ZZUI needs " + str(r) + " at import time")
        parts += consts
        for nd in info["nodes"]:
            parts.append(self.node_text(nd, CORE))
        return "\n".join(parts) + "\n"

    def emit_program(self, prog):
        title, labels, handlers = self.menus[prog]
        out = ["from ZZUI import run", ""]
        stubs = []
        for i, h in enumerate(handlers):
            g = self.nodes[(prog, h)].group
            out.append("def _" + str(i + 1) + "():")
            out.append("    from " + g + " import " + h)
            out.append("    " + h + "()")
            stubs.append("_" + str(i + 1))
        out.append("run(" + repr(title) + ", " + repr(labels) + ", [" + ", ".join(stubs) + "])")
        return "\n".join(out) + "\n"

    def write(self):
        if os.path.isdir(OUT):
            for f in os.listdir(OUT):
                if f.endswith(".py"):
                    os.remove(os.path.join(OUT, f))
        else:
            os.makedirs(OUT)
        files = {}
        for g, nodes in self.groups.items():
            if all(("UNUSED", 0) in nd.sig and len(nd.sig) == 1 for nd in nodes):
                continue
            files[g] = self.emit_group(g, nodes)
        files[CORE] = self.emit_core()
        for p in PROGRAMS:
            files[p] = self.emit_program(p)
        for c in COPY:
            files[c] = open(os.path.join(ROOT, c + ".py"), encoding="utf-8").read()
        sizes = {}
        for name, text in files.items():
            text = compact(strip(text))
            path = os.path.join(OUT, name + ".py")
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
            sizes[name] = len(text.encode("utf-8"))
        return sizes


def main():
    b = Build()
    b.read()
    b.analyse()
    b.signatures()
    b.group()
    sizes = b.write()
    total = sum(sizes.values())
    print(str(len(sizes)) + " files, " + str(total) + " bytes -> " + OUT)
    big = sorted(sizes.items(), key=lambda kv: -kv[1])[:8]
    print("largest: " + ", ".join(k + " " + str(v) for k, v in big))


if __name__ == "__main__":
    main()
