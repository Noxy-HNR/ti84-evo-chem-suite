"""ASTART.py -- start here. Pick a topic, then (for big topics) a
group, then the kind of question. ASTART opens the right program at the
right step; when you finish that one problem you come back here.

Every list fits one screen (7 choices at most). Option 7 on the first
screen searches by a word such as redox, dilution or Hess.

Memory: the menu text lives in ZZMENU. ASTART unloads it (and every
module the last tool loaded) before opening a tool, so the tool gets
nearly all the memory. Named with an A so it sits at the top of the
file list. Uses only print() and input().
"""

import sys
import gc

_n = [0]
_menu = [None]


def topics():
    if _menu[0] is None:
        import ZZMENU
        _menu[0] = ZZMENU.TOPICS
    return _menu[0]


def unload_all(keep):
    _menu[0] = None
    for k in list(sys.modules.keys()):
        if k not in keep:
            del sys.modules[k]
    gc.collect()


def show(text):
    if _n[0] >= 9:
        input("  ...ENTER")
        _n[0] = 0
    print(text)
    _n[0] += 1


def ask(prompt):
    _n[0] = 0
    return input(prompt).strip()


def head(title):
    t = "-- " + title + " "
    while len(t) < 32:
        t = t + "-"
    show(t[:32])


def launch(entry, keep):
    """entry: 'PROGRAM|item|label|words'. Frees memory, then opens it."""
    parts = entry.split("|")
    name = parts[0]
    item = int(parts[1])
    entry = None
    parts = None
    unload_all(keep)
    try:
        if item:
            import ZZUI
            ZZUI.JUMP[0] = item
            ZZUI.ONCE[0] = True
        gc.collect()
        __import__(name)
    except MemoryError:
        unload_all(keep)
        show("Out of memory opening")
        show(name + ". Exit ASTART (0),")
        show("then run " + name + " from")
        show("the file list" + (", item " + str(item) if item else "") + ".")
        ask("  ...ENTER")
    except ImportError as e:
        show("Can't open " + name + ".")
        show("Send " + name + ".py and its")
        show("ZZ files, or run " + name)
        show("yourself" + (": item " + str(item) if item else "") + ".")
        ask("  ...ENTER")
    except Exception as e:
        show("Error: " + type(e).__name__)
        ask("  ...ENTER")
    unload_all(keep)


def screen(title, labels, more):
    _n[0] = 0
    head(title)
    for i in range(len(labels)):
        show(str(i + 1) + " " + labels[i])
    if more:
        show("8 More...")
    show("0 Back")
    return ask("Pick #? ")


def find(word):
    first = []
    rest = []
    for name, groups in topics():
        for gname, items in groups:
            for e in items:
                p = e.split("|")
                if e in first or e in rest:
                    continue
                if word in p[2].lower():
                    first.append(e)      # word is in the name: list first
                elif word in (p[3] + " " + p[0]).lower():
                    rest.append(e)
    return first + rest


def main():
    keep = list(sys.modules.keys())
    # state: level 0 topics, 1 groups, 2 items (or search results)
    level = 0
    ti = 0
    gi = 0
    word = ""
    page = 0
    while True:
        if level == 0:
            _n[0] = 0
            head("CHEM: pick a topic")
            names = [t[0] for t in topics()]
            for i in range(len(names)):
                show(str(i + 1) + " " + names[i])
            show("7 Search by a word")
            show("0 Exit")
            s = ask("Choice? ")
            if s in ("0", "q", "Q"):
                return
            if s == "7":
                word = ask("Word? ").lower()
                if not word:
                    continue
                if not find(word):
                    show("Nothing for '" + word + "'.")
                    show("Try a shorter word.")
                    ask("  ...ENTER")
                    continue
                level, page = 2, 0
            elif s.isdigit() and 1 <= int(s) <= len(names):
                ti = int(s) - 1
                word = ""
                groups = topics()[ti][1]
                level, gi, page = (2, 0, 0) if len(groups) == 1 else (1, 0, 0)
            continue
        groups = topics()[ti][1]
        if level == 1:
            s = screen(topics()[ti][0], [gr[0] for gr in groups], False)
            if s in ("0", "q", "Q", ""):
                level = 0
            elif s.isdigit() and 1 <= int(s) <= len(groups):
                gi = int(s) - 1
                level, page = 2, 0
            continue
        # level 2: a list of tools, from a group or from a search
        if word:
            items = find(word)
            title = "Found: " + word
        else:
            items = groups[gi][1]
            title = groups[gi][0] or topics()[ti][0]
        size = 7 if len(items) <= 7 else 6
        chunk = items[page * size:page * size + size]
        more = len(items) > page * size + size
        s = screen(title, [e.split("|")[2] for e in chunk], more)
        if s in ("0", "q", "Q", ""):
            if page:
                page -= 1
            elif word or len(groups) == 1:
                level = 0
            else:
                level = 1
        elif s == "8" and more:
            page += 1
        elif s.isdigit() and 1 <= int(s) <= len(chunk):
            pick = chunk[int(s) - 1]
            items = None
            chunk = None
            groups = None
            launch(pick, keep)


main()
