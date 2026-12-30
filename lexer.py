import re

from tokens import Problem, Token

KEYWORDS = {"get", "show", "when", "other", "again", "done"}
TYPES = {"num", "dec", "word", "bool"}

PATTERNS = [
    ("NEWLINE", r"\n"),
    ("SPACE", r"[ \t\r]+"),
    ("COMMENT", r"#[^\n]*"),
    ("NAME", r"[A-Za-z_][A-Za-z0-9_]*"),
    ("NUMBER", r"[0-9][A-Za-z0-9_.]*"),
    ("STRING", r'"[^"\n]*"'),
    ("UNCLOSED", r'"[^\n]*'),
    ("COMPARISON", r"==|!=|<=|>=|<|>"),
    ("ASSIGN", r"="),
    ("OPERATOR", r"[+\-*/%]"),
    ("SEPARATOR", r"[()]"),
    ("UNKNOWN", r"."),
]
MASTER = re.compile("|".join(f"(?P<{name}>{rule})" for name, rule in PATTERNS))


def scan(source, errors):
    tokens = []
    line, line_start = 1, 0
    for match in MASTER.finditer(source):
        kind, text = match.lastgroup, match.group()
        column = match.start() - line_start + 1

        def error(message):
            errors.append(Problem("Lexical", line, column, message))

        if kind in ("SPACE", "COMMENT"):
            continue
        if kind == "NEWLINE":
            tokens.append(Token(kind, "\\n", line, column))
            line, line_start = line + 1, match.end()
            continue
        if kind == "UNKNOWN":
            error(f"unknown character '{text}'")
            continue
        if kind == "NAME":
            if text in KEYWORDS:
                kind = "KEYWORD"
            elif text in TYPES:
                kind = "TYPE"
            elif text in ("true", "false"):
                kind = "BOOLEAN"
            else:
                kind = "IDENTIFIER"
        elif kind == "NUMBER":
            if re.fullmatch(r"[0-9]+", text):
                kind = "INTEGER"
            elif re.fullmatch(r"[0-9]+\.[0-9]+", text):
                kind = "DECIMAL"
            else:
                error(f"badly written number '{text}'")
                kind, text = "INTEGER", "0"
        elif kind == "UNCLOSED":
            error("text is missing its closing quote")
            kind = "STRING"
        tokens.append(Token(kind, text, line, column))
    tokens.append(Token("EOF", "end of file", line, len(source) - line_start + 1))
    return tokens
