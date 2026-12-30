from tokens import Problem


class SyntaxProblem(Exception):
    pass


class Parser:
    def __init__(self, tokens, errors):
        self.tokens = tokens
        self.errors = errors
        self.pos = 0
        self.depth = 0

    def parse(self):
        program = []
        while True:
            program += self.block()
            if self.peek().kind == "EOF":
                return program
            self.report(f"'{self.peek().text}' has no matching 'when' or 'again'")
            self.skip_line()

    def block(self):
        statements = []
        while True:
            while self.peek().kind == "NEWLINE":
                self.pos += 1
            if self.peek().kind == "EOF" or self.is_word("done") or self.is_word("other"):
                return statements
            try:
                statements.append(self.statement())
            except SyntaxProblem:
                self.skip_line()

    def statement(self):
        token = self.peek()
        if token.kind == "TYPE":
            self.pos += 1
            name = self.expect_name()
            value = None
            if self.peek().kind == "ASSIGN":
                self.pos += 1
                value = self.expression()
            self.end_of_line()
            return ("declare", token, name, value)
        if token.kind == "IDENTIFIER":
            self.pos += 1
            if self.peek().kind != "ASSIGN":
                self.fail(f"expected '=' after '{token.text}'")
            self.pos += 1
            value = self.expression()
            self.end_of_line()
            return ("assign", token, value)
        if self.is_word("get"):
            self.pos += 1
            name = self.expect_name()
            self.end_of_line()
            return ("get", name)
        if self.is_word("show"):
            self.pos += 1
            value = self.expression()
            self.end_of_line()
            return ("show", value)
        if self.is_word("when") or self.is_word("again"):
            return self.compound()
        self.fail(f"an instruction cannot start with '{token.text}'")

    def compound(self):
        keyword = self.advance()
        self.enter("too many nested blocks")
        condition = None
        try:
            condition = self.expression()
            self.end_of_line()
        except SyntaxProblem:
            self.skip_line()
        body = self.block()
        other = []
        if keyword.text == "when" and self.is_word("other"):
            self.pos += 1
            try:
                self.end_of_line()
            except SyntaxProblem:
                self.skip_line()
            other = self.block()
        self.depth -= 1
        if self.is_word("done"):
            self.pos += 1
            self.end_of_line()
        else:
            self.report(f"'{keyword.text}' on line {keyword.line} must be closed with 'done'")
            if self.is_word("other"):
                self.skip_line()
        return (keyword.text, keyword, condition, body, other)

    def expression(self):
        left = self.sum()
        if self.peek().kind == "COMPARISON":
            operator = self.advance()
            left = ("binary", left, operator, self.sum())
        return left

    def sum(self):
        return self.chain(self.term, ("+", "-"))

    def term(self):
        return self.chain(self.factor, ("*", "/", "%"))

    def chain(self, part, operators):
        left = part()
        count = 0
        while self.peek().kind == "OPERATOR" and self.peek().text in operators:
            count += 1
            if count > 200:
                self.fail("expression is too long")
            operator = self.advance()
            left = ("binary", left, operator, part())
        return left

    def factor(self):
        token = self.peek()
        if token.kind in ("INTEGER", "DECIMAL", "STRING", "BOOLEAN"):
            self.pos += 1
            return ("literal", token)
        if token.kind == "IDENTIFIER":
            self.pos += 1
            return ("variable", token)
        if token.text in ("-", "("):
            self.enter("expression is nested too deeply")
            self.pos += 1
            if token.text == "-":
                result = ("negate", token, self.factor())
            else:
                result = self.expression()
                if self.peek().text != ")":
                    self.fail("missing ')'")
                self.pos += 1
            self.depth -= 1
            return result
        self.fail(f"expected a value but found '{self.shown(token)}'")

    def enter(self, message):
        self.depth += 1
        if self.depth > 60:
            self.fail(message)

    def expect_name(self):
        token = self.peek()
        if token.kind != "IDENTIFIER":
            self.fail(f"expected a variable name but found '{self.shown(token)}'")
        self.pos += 1
        return token

    def end_of_line(self):
        token = self.peek()
        if token.kind == "NEWLINE":
            self.pos += 1
        elif token.kind != "EOF":
            self.fail(f"unexpected '{token.text}' at the end of the instruction")

    def skip_line(self):
        while self.peek().kind not in ("NEWLINE", "EOF"):
            self.pos += 1
        if self.peek().kind == "NEWLINE":
            self.pos += 1

    def peek(self):
        return self.tokens[self.pos]

    def advance(self):
        self.pos += 1
        return self.tokens[self.pos - 1]

    def is_word(self, word):
        return self.peek().kind == "KEYWORD" and self.peek().text == word

    def shown(self, token):
        return "end of line" if token.kind == "NEWLINE" else token.text

    def report(self, message):
        token = self.peek()
        self.errors.append(Problem("Syntax", token.line, token.column, message))

    def fail(self, message):
        self.report(message)
        raise SyntaxProblem()
