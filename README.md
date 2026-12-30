# Nova Studio
A mini programming language (Nova) with a lexical, syntax and semantic analyzer, and a Python desktop app (Tkinter).
It analyzes programs; it does not execute them.

## Run
    python app.py
    python app.py valid.nova
    python tests.py

## Docker (runs the tests)
    docker build -t nova .
    docker run --rm nova
    docker run --rm nova python app.py invalid.nova

The desktop window runs outside Docker.

## Files
| File | Role |
|---|---|
| lexer.py, tokens.py | lexical analysis |
| parser.py | syntax analysis |
| semantic.py | semantic analysis |
| compiler.py | runs the three phases |
| app.py | desktop application |
| tests.py, valid.nova, invalid.nova | tests |

