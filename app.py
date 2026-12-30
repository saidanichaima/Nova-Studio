import sys
from pathlib import Path

from compiler import analyze

SAMPLE = """num age = 0
get age

when age > 18
    show "adult"
other
    show "child"
done

again age > 0
    age = age - 1
done
"""

PURPLE, DARK, LIGHT = "#5B3DF5", "#1E1B2E", "#F5F3FF"


def run_app(start_text=SAMPLE, on_ready=None):
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    root = tk.Tk()
    root.title("Nova Studio")
    root.geometry("1100x720")
    mono = ("Courier", 12)
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Treeview", rowheight=24)
    style.configure("Treeview.Heading", background=LIGHT)

    def button(parent, text, command, background, foreground):
        tk.Button(parent, text=text, command=command, bg=background, fg=foreground,
                  relief="flat", padx=16, pady=6).pack(side="right", padx=4)

    def table(parent, columns, widths):
        frame = ttk.Frame(parent)
        view = ttk.Treeview(frame, columns=columns, show="headings", height=6)
        for column, width in zip(columns, widths):
            view.heading(column, text=column)
            view.column(column, width=width)
        bar = ttk.Scrollbar(frame, command=view.yview)
        view.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        view.pack(side="left", fill="both", expand=True)
        return frame, view

    top = tk.Frame(root, bg=DARK, padx=12, pady=10)
    top.pack(fill="x")
    tk.Label(top, text="Nova Studio", bg=DARK, fg="white", font=("Helvetica", 18, "bold")).pack(side="left")

    bottom = ttk.LabelFrame(root, text="Errors (click one to jump to its line)")
    bottom.pack(side="bottom", fill="x", padx=6, pady=6)
    error_frame, error_view = table(bottom, ("Phase", "Line", "Column", "Message"), (110, 70, 70, 750))
    error_frame.pack(fill="x")

    middle = ttk.PanedWindow(root, orient="horizontal")
    middle.pack(fill="both", expand=True, padx=6, pady=6)

    code = ttk.Frame(middle)
    numbers = tk.Text(code, width=4, font=mono, bg=LIGHT, fg="gray", bd=0, state="disabled")
    numbers.pack(side="left", fill="y")
    editor = tk.Text(code, width=50, font=mono, wrap="none", undo=True, padx=8)
    editor.pack(side="left", fill="both", expand=True)
    middle.add(code, weight=1)

    tabs = ttk.Notebook(middle)
    token_frame, token_view = table(tabs, ("Token", "Type", "Line", "Column"), (150, 140, 60, 70))
    results = tk.Text(tabs, width=50, font=mono, padx=8, pady=8, state="disabled")
    tabs.add(token_frame, text="Tokens")
    tabs.add(results, text="Analysis results")
    middle.add(tabs, weight=1)

    def renumber(event=None):
        count = int(editor.index("end-1c").split(".")[0])
        numbers.configure(state="normal")
        numbers.delete("1.0", "end")
        numbers.insert("1.0", "\n".join(str(i) for i in range(1, count + 1)))
        numbers.configure(state="disabled")
        numbers.yview_moveto(editor.yview()[0])
        editor.edit_modified(False)

    def scrolled(first, last):
        numbers.yview_moveto(first)

    def run_analysis(event=None):
        result = analyze(editor.get("1.0", "end-1c"))
        token_view.delete(*token_view.get_children())
        for token in result.tokens:
            if token.kind not in ("NEWLINE", "EOF"):
                token_view.insert("", "end", values=(token.text.replace("\\", "\\\\"), token.kind, token.line, token.column))
        error_view.delete(*error_view.get_children())
        for problem in result.errors:
            error_view.insert("", "end", values=tuple(problem))
        text = result.summary()
        if not result.errors:
            text += "\n\nProgram is valid."
        if result.symbols:
            text += "\n\nSymbol table\n" + "\n".join(result.symbols)
        results.configure(state="normal")
        results.delete("1.0", "end")
        results.insert("1.0", text)
        results.configure(state="disabled")
        return "break"

    def jump(event):
        selected = error_view.selection()
        if selected:
            line = int(error_view.item(selected[0], "values")[1])
            editor.tag_remove("sel", "1.0", "end")
            editor.tag_add("sel", f"{line}.0", f"{line}.end")
            editor.see(f"{line}.0")
            editor.focus_set()

    def open_file():
        path = filedialog.askopenfilename(filetypes=[("Nova files", "*.nova"), ("All files", "*.*")])
        if path:
            try:
                text = Path(path).read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError) as problem:
                messagebox.showerror("Open", f"Could not open the file: {problem}")
                return
            editor.delete("1.0", "end")
            editor.insert("1.0", text)

    def save_file():
        path = filedialog.asksaveasfilename(defaultextension=".nova")
        if path:
            try:
                Path(path).write_text(editor.get("1.0", "end-1c"), encoding="utf-8")
            except OSError as problem:
                messagebox.showerror("Save", f"Could not save the file: {problem}")

    button(top, "Analyze  (Ctrl+Enter)", run_analysis, PURPLE, "white")
    button(top, "Save", save_file, "white", DARK)
    button(top, "Open", open_file, "white", DARK)
    editor.bind("<<Modified>>", renumber)
    editor.bind("<Control-Return>", run_analysis)
    editor.configure(yscrollcommand=scrolled)
    error_view.bind("<<TreeviewSelect>>", jump)
    editor.insert("1.0", start_text)
    renumber()
    if on_ready:
        on_ready(root, run_analysis, tabs)
    root.mainloop()


def main():
    if len(sys.argv) > 1:
        result = analyze(Path(sys.argv[1]).read_text(encoding="utf-8"))
        print(result.summary())
        for problem in result.errors:
            print(problem)
        sys.exit(1 if result.errors else 0)
    run_app()


if __name__ == "__main__":
    main()
