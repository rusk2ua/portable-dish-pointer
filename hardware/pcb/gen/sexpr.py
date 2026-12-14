"""A small S-expression reader and writer for KiCad files (symbol libraries, netlists).

Lists come back as Python lists; atoms as str. Quoted strings keep a marker so
they can be written back quoted: they are returned as Q (a str subclass).
"""
import re

_TOK = re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+')


class Q(str):
    """A string that was quoted in the source."""


def parse(text):
    stack, cur = [], []
    for m in _TOK.finditer(text):
        t = m.group(0)
        if t == "(":
            stack.append(cur)
            cur = []
        elif t == ")":
            done = cur
            cur = stack.pop()
            cur.append(done)
        elif t[0] == '"':
            cur.append(Q(t[1:-1].replace('\\"', '"').replace("\\\\", "\\")))
        else:
            cur.append(t)
    return cur[0] if len(cur) == 1 else cur


def find(node, key):
    return [n for n in node if isinstance(n, list) and n and n[0] == key]


def first(node, key):
    f = find(node, key)
    return f[0] if f else None


def dump(node, indent=0):
    """Write a node back out, one list per line when it holds lists."""
    if not isinstance(node, list):
        if isinstance(node, Q):
            return '"' + node.replace("\\", "\\\\").replace('"', '\\"') + '"'
        return str(node)
    if not any(isinstance(n, list) for n in node):
        return "(" + " ".join(dump(n) for n in node) + ")"
    pad = "\t" * (indent + 1)
    head = [dump(n) for n in node if not isinstance(n, list)]
    out = "(" + " ".join(head)
    for n in node:
        if isinstance(n, list):
            out += "\n" + pad + dump(n, indent + 1)
    return out + "\n" + "\t" * indent + ")"
