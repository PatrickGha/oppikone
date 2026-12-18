"""Check requested Python constructs without executing learner code."""
import ast
import sys


NODE_LABELS = {
    "Add": "+", "Sub": "-", "Mult": "*", "Div": "/", "FloorDiv": "//",
    "Mod": "%", "Pow": "**", "Eq": "==", "NotEq": "!=", "Lt": "<",
    "LtE": "<=", "Gt": ">", "GtE": ">=", "And": "and", "Or": "or", "Not": "not",
    "Assign": "muuttujaan sijoittaminen", "AugAssign": "muuttujan päivittäminen",
    "If": "if-ehto", "For": "for-silmukka", "While": "while-silmukka",
    "Break": "break", "Return": "return", "List": "lista", "Tuple": "tuple",
    "Dict": "sanakirja", "Set": "joukko", "Subscript": "indeksointi",
    "Slice": "viipale", "JoinedStr": "f-merkkijono", "With": "with-rakenne",
    "Try": "try/except", "ExceptHandler": "except", "ClassDef": "class",
    "ListComp": "listakooste", "DictComp": "sanakirjakooste", "GeneratorExp": "generaattorilauseke",
    "Yield": "yield", "Lambda": "lambda", "Import": "import", "ImportFrom": "from ... import",
    "Assert": "assert", "Raise": "raise", "Global": "global",
    "IfExp": "ehdollinen lauseke", "In": "in", "Is": "is", "USub": "negatiivinen luku",
}


def missing(code, requirements):
    nodes = list(ast.walk(ast.parse(code)))
    absent = []
    for requirement in requirements:
        kind, _, name = requirement.partition(":")
        if kind == "call":
            found = any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                        and n.func.id == name for n in nodes)
            label = f"{name}()-kutsu"
        elif kind == "method":
            found = any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                        and n.func.attr == name for n in nodes)
            label = f".{name}()-kutsu"
        elif kind == "function":
            found = any(isinstance(n, ast.FunctionDef) and n.name == name for n in nodes)
            label = f"def {name}"
        elif kind == "class":
            found = any(isinstance(n, ast.ClassDef) and n.name == name for n in nodes)
            label = f"class {name}"
        elif kind == "attribute":
            found = any(isinstance(n, ast.Attribute) and n.attr == name for n in nodes)
            label = f".{name}"
        elif kind == "else":
            found = any(isinstance(n, ast.If) and n.orelse for n in nodes)
            label = "else tai elif"
        elif kind == "import":
            found = any((isinstance(n, ast.Import) and any(a.name == name for a in n.names))
                        or (isinstance(n, ast.ImportFrom) and n.module == name) for n in nodes)
            label = f"import {name}"
        elif kind in {"node", "operator", "for", "return"}:
            node = {"for": "For", "return": "Return"}.get(kind, name)
            found = any(type(n).__name__ == node for n in nodes)
            label = NODE_LABELS.get(node, node)
        else:
            raise ValueError(f"Unknown requirement: {requirement}")
        if not found:
            absent.append(label)
    return absent


if __name__ == "__main__":
    try:
        absent = missing(sys.stdin.buffer.read(), sys.argv[1:])
        if absent:
            print("\n".join(absent))
    except (SyntaxError, ValueError):
        sys.exit(1)
