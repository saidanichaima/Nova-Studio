import re

from tokens import Problem

LITERALS = {"INTEGER": "num", "DECIMAL": "dec", "STRING": "word", "BOOLEAN": "bool"}
NUMBERS = ("num", "dec")


class SemanticAnalyzer:
    def __init__(self, errors):
        self.errors = errors
        self.scopes = []
        self.ready = set()
        self.symbols = []

    def check(self, program):
        self.block(program)
        return self.symbols

    def block(self, statements):
        self.scopes.append({})
        for statement in statements:
            self.statement(statement)
        for name in self.scopes.pop():
            self.ready.discard(name)

    def statement(self, node):
        kind = node[0]
        if kind == "declare":
            _, type_token, name, value = node
            value_type = None if value is None else self.type_of(value)
            if self.lookup(name.text):
                self.error(name, f"'{name.text}' is already declared")
                return
            self.scopes[-1][name.text] = type_token.text
            self.symbols.append(f"{name.text:<12} {type_token.text:<5} line {name.line}")
            if value is not None:
                self.compatible(name, type_token.text, value_type)
                self.ready.add(name.text)
        elif kind == "assign":
            _, name, value = node
            value_type = self.type_of(value)
            target = self.declared(name)
            if target:
                self.compatible(name, target, value_type)
                self.ready.add(name.text)
        elif kind == "get":
            if self.declared(node[1]):
                self.ready.add(node[1].text)
        elif kind == "show":
            self.type_of(node[1])
        else:
            _, keyword, condition, body, other = node
            condition_type = self.type_of(condition)
            if condition_type and condition_type != "bool":
                self.error(keyword, f"the condition of '{keyword.text}' must be true or false, not {condition_type}")
            before = set(self.ready)
            self.block(body)
            if kind == "when":
                after_body = self.ready
                self.ready = set(before)
                self.block(other)
                self.ready = (self.ready & after_body) | before
            else:
                self.ready = before

    def type_of(self, node):
        kind = node[0]
        if kind == "literal":
            return LITERALS[node[1].kind]
        if kind == "variable":
            name = node[1]
            found = self.declared(name)
            if found and name.text not in self.ready:
                self.error(name, f"'{name.text}' is used before it has a value")
            return found
        if kind == "negate":
            found = self.type_of(node[2])
            if found and found not in NUMBERS:
                self.error(node[1], f"cannot use '-' on a {found}")
                return None
            return found
        _, left_node, operator, right_node = node
        left, right = self.type_of(left_node), self.type_of(right_node)
        if not left or not right:
            return None
        op = operator.text
        numbers = left in NUMBERS and right in NUMBERS
        if op in ("/", "%") and right_node[0] == "literal" and re.fullmatch(r"0+(\.0+)?", right_node[1].text):
            self.error(operator, "division by zero")
        if op in ("==", "!="):
            if numbers or left == right:
                return "bool"
        elif op in ("<", ">", "<=", ">="):
            if numbers:
                return "bool"
        elif op == "%":
            if left == right == "num":
                return "num"
        elif op == "+" and left == right == "word":
            return "word"
        elif numbers:
            return "dec" if "dec" in (left, right) else "num"
        self.error(operator, f"cannot use '{op}' between {left} and {right}")
        return None

    def compatible(self, at, target, value):
        if value is None or target == value or (target == "dec" and value == "num"):
            return
        self.error(at, f"cannot put a {value} into '{at.text}', which is a {target}")

    def lookup(self, name):
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None

    def declared(self, name):
        found = self.lookup(name.text)
        if not found:
            self.error(name, f"'{name.text}' is not declared")
        return found

    def error(self, token, message):
        self.errors.append(Problem("Semantic", token.line, token.column, message))
