# Nova: language documentation

Nova is a small language with one instruction per line. Blocks end with `done`. Files use `.nova`.

## Keywords
| Word | Meaning |
|---|---|
| `num` `dec` `word` `bool` | types: integer, decimal, string, Boolean |
| `get x` | read input into x |
| `show e` | print a value |
| `when c` ... `other` ... `done` | if / else |
| `again c` ... `done` | while loop |
| `true` `false` | Boolean values |

## Tokens
    IDENTIFIER = [A-Za-z_][A-Za-z0-9_]*   (not a reserved word)
    INTEGER    = [0-9]+
    DECIMAL    = [0-9]+ "." [0-9]+
    STRING     = '"' any characters except '"' and newline '"'
    OPERATOR   = + - * / %
    COMPARISON = == != < > <= >=
    ASSIGN     = =
    SEPARATOR  = ( )
    NEWLINE    ends an instruction;  # starts a comment

## Grammar (EBNF)
    program    = block EOF ;
    block      = { NEWLINE | statement } ;
    statement  = declare | assign | input | output | when | again ;
    end        = NEWLINE | EOF ;
    declare    = TYPE IDENTIFIER [ "=" expression ] end ;
    assign     = IDENTIFIER "=" expression end ;
    input      = "get" IDENTIFIER end ;
    output     = "show" expression end ;
    when       = "when" expression end block [ "other" end block ] "done" end ;
    again      = "again" expression end block "done" end ;
    expression = sum [ COMPARISON sum ] ;
    sum        = term { ("+" | "-") term } ;
    term       = factor { ("*" | "/" | "%") factor } ;
    factor     = INTEGER | DECIMAL | STRING | "true" | "false" | IDENTIFIER
               | "(" expression ")" | "-" factor ;

The parser is recursive descent with one token of lookahead: one function per rule.

## Semantic rules
- A variable is declared before use, and only once among the visible variables.
- A variable has a value (`=` or `get`) before it is read. After `when`, both branches must set it;
  a value set only inside `again` does not count, because the loop may not run.
- Variables declared inside a block exist only in that block.
- A `dec` accepts a `num`. No other conversion happens.
- `+ - * /` work on numbers, `+` also joins two words, `%` needs two `num`.
- `< > <= >=` compare numbers. `== !=` compare numbers or two values of the same type.
- Conditions must be `bool`. Division by a literal zero is an error.
