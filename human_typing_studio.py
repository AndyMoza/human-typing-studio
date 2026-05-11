#!/usr/bin/env python3
"""Human Typing Studio: local OBS helper with human-like typing simulation."""

from __future__ import annotations

import random
import re
import time
import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk, messagebox

APP_NAME = "Human Typing Studio"


@dataclass
class TypeEvent:
    kind: str
    value: str = ""
    delay_ms: int = 0


class HumanTypingStudio:
    LANGUAGES = [
        "Python",
        "HTML",
        "CSS",
        "JavaScript",
        "TypeScript",
        "Go",
        "PostgreSQL / SQL",
        "C++",
        "Rust",
        "Text",
    ]

    WRAP_MODES = {
        "По словам": "word",
        "По символам": "char",
        "Без переноса": "none",
    }

    MISTAKE_LEVELS = {
        "Без опечаток": {"char": 0.0, "word": 0.0, "line": 0.0, "pause": 1.0},
        "Лёгкие": {"char": 0.008, "word": 0.005, "line": 0.0015, "pause": 1.0},
        "Средние": {"char": 0.018, "word": 0.010, "line": 0.0035, "pause": 1.18},
        "Много опечаток": {"char": 0.034, "word": 0.020, "line": 0.0070, "pause": 1.34},
    }

    KEYWORDS = {
        "Python": {
            "False", "None", "True", "and", "as", "assert", "async", "await", "break", "class",
            "continue", "def", "del", "elif", "else", "except", "finally", "for", "from", "global",
            "if", "import", "in", "is", "lambda", "nonlocal", "not", "or", "pass", "raise", "return",
            "try", "while", "with", "yield", "self", "int", "float", "str", "bool", "list", "dict", "set",
        },
        "JavaScript": {
            "const", "let", "var", "function", "return", "if", "else", "for", "while", "class", "new",
            "this", "await", "async", "import", "export", "from", "true", "false", "null", "undefined",
            "try", "catch", "finally", "throw", "switch", "case", "break", "continue", "default", "typeof",
        },
        "TypeScript": {
            "const", "let", "var", "function", "return", "if", "else", "for", "while", "class", "new",
            "this", "await", "async", "import", "export", "from", "true", "false", "null", "undefined",
            "type", "interface", "implements", "extends", "public", "private", "protected", "readonly", "number",
            "string", "boolean", "void", "unknown", "never", "any", "Record", "Promise",
        },
        "Go": {
            "break", "default", "func", "interface", "select", "case", "defer", "go", "map", "struct",
            "chan", "else", "goto", "package", "switch", "const", "fallthrough", "if", "range", "type",
            "continue", "for", "import", "return", "var", "nil", "true", "false", "string", "int", "error",
        },
        "C++": {
            "alignas", "alignof", "and", "asm", "auto", "bool", "break", "case", "catch", "char", "class",
            "const", "constexpr", "continue", "decltype", "default", "delete", "do", "double", "else", "enum",
            "explicit", "export", "extern", "false", "float", "for", "friend", "if", "inline", "int", "long",
            "namespace", "new", "nullptr", "operator", "private", "protected", "public", "return", "short",
            "signed", "sizeof", "static", "struct", "switch", "template", "this", "throw", "true", "try",
            "typedef", "typename", "using", "virtual", "void", "while", "std", "include",
        },
        "Rust": {
            "as", "async", "await", "break", "const", "continue", "crate", "dyn", "else", "enum", "extern",
            "false", "fn", "for", "if", "impl", "in", "let", "loop", "match", "mod", "move", "mut", "pub",
            "ref", "return", "Self", "self", "static", "struct", "super", "trait", "true", "type", "unsafe",
            "use", "where", "while", "i32", "i64", "u32", "u64", "usize", "String", "Result", "Option",
        },
        "PostgreSQL / SQL": {
            "select", "from", "where", "insert", "into", "values", "update", "set", "delete", "create", "table",
            "alter", "drop", "index", "primary", "key", "foreign", "references", "constraint", "not", "null",
            "unique", "default", "serial", "bigserial", "uuid", "jsonb", "text", "varchar", "integer", "bigint",
            "boolean", "timestamp", "timestamptz", "with", "without", "time", "zone", "join", "left", "right",
            "inner", "outer", "on", "group", "by", "order", "limit", "offset", "returning", "and", "or", "as",
            "case", "when", "then", "else", "end", "true", "false", "grant", "revoke", "user", "role",
        },
    }

    NEAR_KEYS = {
        "q": "wa", "w": "qase", "e": "wsdr", "r": "edft", "t": "rfgy", "y": "tghu", "u": "yhji",
        "i": "ujko", "o": "iklp", "p": "ol", "a": "qwsz", "s": "awedxz", "d": "serfcx",
        "f": "drtgvc", "g": "ftyhbv", "h": "gyujbn", "j": "huikmn", "k": "jiolm", "l": "kop",
        "z": "asx", "x": "zsdc", "c": "xdfv", "v": "cfgb", "b": "vghn", "n": "bhjm", "m": "njk",
        "1": "2", "2": "13", "3": "24", "4": "35", "5": "46", "6": "57", "7": "68", "8": "79",
        "9": "80", "0": "9",
        "-": "=0", "=": "-", "[": "]p", "]": "[", ";": "'l", "'": ";", ",": ".m", ".": ",/", "/": ".",
    }

    SAMPLE = '''package main

import "fmt"

func calculateBonus(score int, multiplier float64) int {
    if score <= 0 {
        return 0
    }

    result := int(float64(score) * multiplier)
    fmt.Println("Bonus:", result)
    return result
}
'''

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("1320x780")
        self.root.minsize(920, 560)

        self.font_family = "Ubuntu Mono"
        self.events: list[TypeEvent] = []
        self.event_index = 0
        self.after_id: str | None = None
        self.running = False
        self.paused = False
        self.record_mode = False
        self.started_at = 0.0

        self.speed_var = tk.IntVar(value=26)
        self.jitter_var = tk.IntVar(value=42)
        self.font_size_var = tk.IntVar(value=20)
        self.delay_var = tk.IntVar(value=3)
        self.language_var = tk.StringVar(value="Go")
        self.mistake_var = tk.StringVar(value="Лёгкие")
        self.wrap_var = tk.StringVar(value="По словам")
        self.hide_comments_var = tk.BooleanVar(value=False)
        self.auto_scroll_var = tk.BooleanVar(value=True)
        self.show_source_var = tk.BooleanVar(value=True)

        self.build_ui()
        self.configure_tags()
        self.bind_shortcuts()
        self.source_text.insert("1.0", self.SAMPLE)
        self.status_var.set("Готово. Ctrl+A/C/V работают. Перегородку между окнами можно двигать мышкой.")

    def build_ui(self) -> None:
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=0)
        self.root.rowconfigure(1, weight=1)
        self.root.rowconfigure(2, weight=0)

        self.toolbar = ttk.Frame(self.root, padding=(10, 8))
        self.toolbar.grid(row=0, column=0, sticky="ew")
        self.toolbar.columnconfigure(15, weight=1)

        ttk.Label(self.toolbar, text="Язык:").grid(row=0, column=0, padx=(0, 4))
        ttk.Combobox(self.toolbar, textvariable=self.language_var, values=self.LANGUAGES, width=17, state="readonly").grid(row=0, column=1, padx=(0, 12))

        ttk.Label(self.toolbar, text="Скорость:").grid(row=0, column=2, padx=(0, 4))
        ttk.Scale(self.toolbar, from_=5, to=90, variable=self.speed_var, command=lambda _v: self.update_numbers()).grid(row=0, column=3, sticky="ew", padx=(0, 4))
        self.speed_label = ttk.Label(self.toolbar, width=8)
        self.speed_label.grid(row=0, column=4, padx=(0, 12))

        ttk.Label(self.toolbar, text="Опечатки:").grid(row=0, column=5, padx=(0, 4))
        ttk.Combobox(self.toolbar, textvariable=self.mistake_var, values=list(self.MISTAKE_LEVELS.keys()), width=16, state="readonly").grid(row=0, column=6, padx=(0, 12))

        ttk.Label(self.toolbar, text="Разброс:").grid(row=0, column=7, padx=(0, 4))
        ttk.Scale(self.toolbar, from_=0, to=90, variable=self.jitter_var, command=lambda _v: self.update_numbers()).grid(row=0, column=8, sticky="ew", padx=(0, 4))
        self.jitter_label = ttk.Label(self.toolbar, width=7)
        self.jitter_label.grid(row=0, column=9, padx=(0, 12))

        ttk.Label(self.toolbar, text="Старт:").grid(row=0, column=10, padx=(0, 4))
        ttk.Spinbox(self.toolbar, from_=0, to=20, textvariable=self.delay_var, width=4).grid(row=0, column=11, padx=(0, 3))
        ttk.Label(self.toolbar, text="сек").grid(row=0, column=12, padx=(0, 12))

        buttons = ttk.Frame(self.toolbar)
        buttons.grid(row=1, column=0, columnspan=16, sticky="w", pady=(8, 0))
        ttk.Button(buttons, text="Старт", command=self.start_typing).grid(row=0, column=0, padx=3)
        ttk.Button(buttons, text="Пауза", command=self.pause_resume).grid(row=0, column=1, padx=3)
        ttk.Button(buttons, text="Сброс", command=self.reset).grid(row=0, column=2, padx=3)
        ttk.Button(buttons, text="Режим записи", command=self.toggle_record_mode).grid(row=0, column=3, padx=3)

        self.paned = ttk.Panedwindow(self.root, orient=tk.HORIZONTAL)
        self.paned.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 8))

        self.source_frame = ttk.LabelFrame(self.paned, text="Текст / код для набора", padding=8)
        self.preview_frame = ttk.LabelFrame(self.paned, text="Окно записи OBS", padding=8)
        self.source_frame.columnconfigure(0, weight=1)
        self.source_frame.rowconfigure(0, weight=1)
        self.preview_frame.columnconfigure(0, weight=1)
        self.preview_frame.rowconfigure(0, weight=1)
        self.paned.add(self.source_frame, weight=1)
        self.paned.add(self.preview_frame, weight=2)

        self.source_text = tk.Text(
            self.source_frame,
            wrap="word",
            undo=True,
            maxundo=200,
            font=(self.font_family, 13),
            bg="#1f2328",
            fg="#d6d6d6",
            insertbackground="#ffffff",
            selectbackground="#4b5d78",
            padx=12,
            pady=12,
            borderwidth=0,
            highlightthickness=1,
            highlightbackground="#555555",
            highlightcolor="#8ab4f8",
        )
        self.source_text.grid(row=0, column=0, sticky="nsew")
        self.add_scrollbars(self.source_frame, self.source_text)

        self.preview = tk.Text(
            self.preview_frame,
            wrap="word",
            undo=False,
            font=(self.font_family, self.font_size_var.get()),
            bg="#1b1d1e",
            fg="#d7d7d7",
            insertbackground="#f5f5f5",
            selectbackground="#465a74",
            padx=24,
            pady=24,
            spacing1=1,
            spacing2=1,
            spacing3=4,
            borderwidth=0,
            highlightthickness=1,
            highlightbackground="#555555",
            highlightcolor="#8ab4f8",
        )
        self.preview.grid(row=0, column=0, sticky="nsew")
        self.add_scrollbars(self.preview_frame, self.preview)

        self.options = ttk.Frame(self.root, padding=(10, 0, 10, 8))
        self.options.grid(row=2, column=0, sticky="ew")

        ttk.Checkbutton(self.options, text="Скрыть комментарии", variable=self.hide_comments_var).pack(side="left", padx=(0, 14))
        ttk.Checkbutton(self.options, text="Автопрокрутка", variable=self.auto_scroll_var).pack(side="left", padx=(0, 14))
        ttk.Checkbutton(self.options, text="Показывать исходник", variable=self.show_source_var, command=self.toggle_source_panel).pack(side="left", padx=(0, 14))

        ttk.Label(self.options, text="Перенос:").pack(side="left")
        wrap_box = ttk.Combobox(self.options, textvariable=self.wrap_var, values=list(self.WRAP_MODES.keys()), width=13, state="readonly")
        wrap_box.pack(side="left", padx=(5, 14))
        wrap_box.bind("<<ComboboxSelected>>", lambda _e: self.apply_wrap_mode())

        ttk.Label(self.options, text="Шрифт:").pack(side="left")
        ttk.Scale(self.options, from_=14, to=36, variable=self.font_size_var, command=lambda _v: self.apply_font_size(), length=120).pack(side="left", padx=(5, 16))
        ttk.Label(self.options, text="F11 — режим записи, Esc — выйти, Ctrl+Enter — старт").pack(side="left")

        self.status_var = tk.StringVar()
        ttk.Label(self.options, textvariable=self.status_var).pack(side="right")

        self.context_menu = tk.Menu(self.root, tearoff=False)
        self.context_menu.add_command(label="Вырезать", command=lambda: self.focus_event("<<Cut>>"))
        self.context_menu.add_command(label="Копировать", command=lambda: self.focus_event("<<Copy>>"))
        self.context_menu.add_command(label="Вставить", command=lambda: self.focus_event("<<Paste>>"))
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Выделить всё", command=self.select_all_focused)
        self.source_text.bind("<Button-3>", self.show_context_menu)
        self.preview.bind("<Button-3>", self.show_context_menu)

        self.update_numbers()
        self.apply_wrap_mode()

    def add_scrollbars(self, frame: ttk.Frame, text: tk.Text) -> None:
        ybar = ttk.Scrollbar(frame, orient="vertical", command=text.yview)
        xbar = ttk.Scrollbar(frame, orient="horizontal", command=text.xview)
        text.configure(yscrollcommand=ybar.set, xscrollcommand=xbar.set)
        ybar.grid(row=0, column=1, sticky="ns")
        xbar.grid(row=1, column=0, sticky="ew")

    def bind_shortcuts(self) -> None:
        self.root.bind_all("<Control-KeyPress>", self.global_ctrl_shortcuts, add="+")
        self.root.bind("<F11>", lambda _e: self.toggle_record_mode())
        self.root.bind("<Escape>", lambda _e: self.exit_record_mode())
        self.root.bind("<Control-Return>", lambda _e: self.start_typing())
        self.root.bind("<Control-r>", lambda _e: self.reset())
        self.language_var.trace_add("write", lambda *_: self.highlight_syntax())

    def global_ctrl_shortcuts(self, event) -> str | None:
        widget = self.root.focus_get()
        if not isinstance(widget, tk.Text):
            return None

        keysym = str(event.keysym).lower()
        mapping = {
            "a": "select_all", "cyrillic_ef": "select_all",
            "c": "copy", "cyrillic_es": "copy",
            "v": "paste", "cyrillic_em": "paste",
            "x": "cut", "cyrillic_che": "cut",
        }
        action = mapping.get(keysym)
        if action == "select_all":
            self.select_all(widget)
            return "break"
        if action == "copy":
            widget.event_generate("<<Copy>>")
            return "break"
        if action == "paste":
            widget.event_generate("<<Paste>>")
            return "break"
        if action == "cut":
            widget.event_generate("<<Cut>>")
            return "break"
        return None

    def select_all(self, widget: tk.Text) -> None:
        widget.tag_add("sel", "1.0", "end-1c")
        widget.mark_set("insert", "1.0")
        widget.see("insert")

    def select_all_focused(self) -> None:
        widget = self.root.focus_get()
        if isinstance(widget, tk.Text):
            self.select_all(widget)

    def focus_event(self, sequence: str) -> None:
        widget = self.root.focus_get()
        if isinstance(widget, tk.Text):
            widget.event_generate(sequence)

    def show_context_menu(self, event) -> str:
        event.widget.focus_set()
        self.context_menu.tk_popup(event.x_root, event.y_root)
        return "break"

    def configure_tags(self) -> None:
        size = int(self.font_size_var.get())
        mono = self.font_family
        tag_styles = {
            "keyword": {"foreground": "#ffb86c", "font": (mono, size, "bold")},
            "type": {"foreground": "#8be9fd", "font": (mono, size, "bold")},
            "string": {"foreground": "#9ece6a"},
            "comment": {"foreground": "#7f848e", "font": (mono, size, "italic")},
            "number": {"foreground": "#bd93f9"},
            "function": {"foreground": "#ffd866"},
            "html_tag": {"foreground": "#ffb86c"},
            "html_attr": {"foreground": "#8be9fd"},
            "css_prop": {"foreground": "#8be9fd"},
            "css_value": {"foreground": "#9ece6a"},
            "sql_keyword": {"foreground": "#ffb86c", "font": (mono, size, "bold")},
        }
        for tag, options in tag_styles.items():
            self.preview.tag_configure(tag, **options)

    def update_numbers(self) -> None:
        self.speed_label.configure(text=f"{int(float(self.speed_var.get()))} зн/с")
        self.jitter_label.configure(text=f"{int(float(self.jitter_var.get()))}%")

    def apply_font_size(self) -> None:
        size = int(float(self.font_size_var.get()))
        self.preview.configure(font=(self.font_family, size))
        self.configure_tags()
        self.highlight_syntax()

    def apply_wrap_mode(self) -> None:
        mode = self.WRAP_MODES.get(self.wrap_var.get(), "word")
        self.preview.configure(wrap=mode)
        self.source_text.configure(wrap=mode)

    def toggle_source_panel(self) -> None:
        if self.show_source_var.get():
            try:
                panes = [str(pane) for pane in self.paned.panes()]
                if str(self.source_frame) not in panes:
                    self.paned.insert(0, self.source_frame, weight=1)
            except tk.TclError:
                try:
                    self.paned.add(self.source_frame, weight=1)
                except tk.TclError:
                    pass
        else:
            try:
                self.paned.forget(self.source_frame)
            except tk.TclError:
                pass

    def start_typing(self) -> None:
        source = self.source_text.get("1.0", "end-1c").replace("\r\n", "\n").replace("\r", "\n")
        if self.hide_comments_var.get():
            source = self.strip_comments(source, self.language_var.get())
        if not source.strip():
            messagebox.showwarning(APP_NAME, "Сначала вставь текст или код.")
            return

        self.stop_timer()
        self.preview.configure(state="normal")
        self.preview.delete("1.0", "end")
        self.preview.mark_set("insert", "1.0")
        self.preview.focus_set()
        self.events = self.build_events(source)
        self.event_index = 0
        self.running = True
        self.paused = False
        delay = max(0, int(self.delay_var.get()))
        if delay:
            self.countdown(delay)
        else:
            self.begin_playback()

    def countdown(self, seconds_left: int) -> None:
        if not self.running:
            return
        if seconds_left <= 0:
            self.begin_playback()
            return
        self.status_var.set(f"Старт через {seconds_left} сек. Включай OBS.")
        self.after_id = self.root.after(1000, lambda: self.countdown(seconds_left - 1))

    def begin_playback(self) -> None:
        self.started_at = time.time()
        self.status_var.set(f"Печатаю... событий: {len(self.events)}")
        self.play_next()

    def pause_resume(self) -> None:
        if not self.running:
            return
        self.paused = not self.paused
        self.status_var.set("Пауза." if self.paused else "Продолжаю.")
        if not self.paused:
            self.play_next()

    def reset(self) -> None:
        self.stop_timer()
        self.running = False
        self.paused = False
        self.events = []
        self.event_index = 0
        self.preview.configure(state="normal")
        self.preview.delete("1.0", "end")
        self.preview.mark_set("insert", "1.0")
        self.status_var.set("Сброшено.")

    def stop_timer(self) -> None:
        if self.after_id is not None:
            try:
                self.root.after_cancel(self.after_id)
            except tk.TclError:
                pass
            self.after_id = None

    def build_events(self, text: str) -> list[TypeEvent]:
        level = self.MISTAKE_LEVELS.get(self.mistake_var.get(), self.MISTAKE_LEVELS["Лёгкие"])
        events: list[TypeEvent] = []
        lines = text.splitlines(keepends=True)
        fatigue = random.uniform(0.85, 1.25)

        for line_number, line in enumerate(lines, start=1):
            has_newline = line.endswith("\n")
            body = line[:-1] if has_newline else line
            line_mood = random.uniform(0.45, 1.95) * fatigue
            if line_number % random.randint(7, 13) == 0:
                fatigue *= random.uniform(0.94, 1.08)

            if body.strip() and random.random() < 0.20 * level["pause"]:
                self.add_pause(events, 110, int(650 * level["pause"]))

            if self.should_make_line_mistake(body, level["line"] * line_mood):
                bad_line = self.make_bad_line(body)
                self.add_type_sequence(events, bad_line, line_mood)
                self.add_pause(events, 220, int(900 * level["pause"]))
                self.add_backspaces(events, len(bad_line), line_mood)
                self.add_pause(events, 120, int(520 * level["pause"]))

            self.add_body_events(events, body, level, line_mood)

            if has_newline:
                events.append(TypeEvent("type", "\n", self.delay_for_char("\n", line_mood)))
                self.add_pause(events, 70, int(460 * level["pause"]))

        return events

    def add_body_events(self, events: list[TypeEvent], body: str, level: dict[str, float], line_mood: float) -> None:
        i = 0
        recent_error_cooldown = 0
        while i < len(body):
            word_match = re.match(r"[A-Za-z_А-Яа-яЁё][A-Za-z0-9_А-Яа-яЁё]*", body[i:])
            if word_match:
                word = word_match.group(0)
                word_prob = level["word"] * line_mood * random.uniform(0.3, 2.2)
                if recent_error_cooldown <= 0 and self.should_make_word_mistake(word, word_prob):
                    self.add_word_mistake(events, word, line_mood, level)
                    recent_error_cooldown = random.randint(8, 28)
                    i += len(word)
                    continue

            ch = body[i]
            char_prob = level["char"] * line_mood * random.uniform(0.2, 2.4)
            if recent_error_cooldown <= 0 and self.should_make_char_mistake(ch, char_prob):
                self.add_char_mistake(events, ch, line_mood, level)
                recent_error_cooldown = random.randint(4, 16)

            events.append(TypeEvent("type", ch, self.delay_for_char(ch, line_mood)))
            recent_error_cooldown -= 1
            i += 1

    def add_char_mistake(self, events: list[TypeEvent], correct: str, line_mood: float, level: dict[str, float]) -> None:
        wrong = self.near_char(correct)
        mode = random.choices(["instant_fix", "late_fix", "double_wrong"], weights=[70, 22, 8], k=1)[0]
        events.append(TypeEvent("type", wrong, self.delay_for_char(wrong, line_mood)))
        if mode == "double_wrong":
            extra = self.near_char(correct)
            events.append(TypeEvent("type", extra, self.delay_for_char(extra, line_mood)))
            self.add_pause(events, 80, int(260 * level["pause"]))
            self.add_backspaces(events, 2, line_mood)
        elif mode == "late_fix":
            self.add_pause(events, 140, int(620 * level["pause"]))
            self.add_backspaces(events, 1, line_mood)
        else:
            self.add_pause(events, 45, int(210 * level["pause"]))
            self.add_backspaces(events, 1, line_mood)
        self.add_pause(events, 30, int(160 * level["pause"]))

    def add_word_mistake(self, events: list[TypeEvent], word: str, line_mood: float, level: dict[str, float]) -> None:
        wrong = self.make_bad_word(word)
        mode = random.choices(["whole_word", "partial_word"], weights=[72, 28], k=1)[0]
        if mode == "partial_word" and len(word) > 5:
            cut = random.randint(2, min(len(word) - 1, 5))
            typed = wrong[:cut]
            self.add_type_sequence(events, typed, line_mood)
            self.add_pause(events, 80, int(360 * level["pause"]))
            self.add_backspaces(events, len(typed), line_mood)
            self.add_type_sequence(events, word, line_mood)
            return

        self.add_type_sequence(events, wrong, line_mood)
        self.add_pause(events, 180, int(720 * level["pause"]))
        self.add_backspaces(events, len(wrong), line_mood)
        self.add_pause(events, 70, int(280 * level["pause"]))
        self.add_type_sequence(events, word, line_mood)

    def add_type_sequence(self, events: list[TypeEvent], text: str, line_mood: float = 1.0) -> None:
        for ch in text:
            events.append(TypeEvent("type", ch, self.delay_for_char(ch, line_mood)))

    def add_backspaces(self, events: list[TypeEvent], count: int, line_mood: float = 1.0) -> None:
        for _ in range(max(0, count)):
            events.append(TypeEvent("backspace", "", self.delay_for_backspace(line_mood)))

    def add_pause(self, events: list[TypeEvent], min_ms: int, max_ms: int) -> None:
        events.append(TypeEvent("pause", "", random.randint(max(1, min_ms), max(min_ms + 1, max_ms))))

    def delay_for_char(self, ch: str, line_mood: float = 1.0) -> int:
        speed = max(1, int(float(self.speed_var.get())))
        base = 1000.0 / speed
        jitter = max(0, int(float(self.jitter_var.get()))) / 100.0
        factor = random.uniform(max(0.12, 1.0 - jitter), 1.0 + jitter) * line_mood
        if ch == "\n":
            factor *= random.uniform(2.2, 5.2)
        elif ch == "\t":
            factor *= random.uniform(0.9, 1.8)
        elif ch == " ":
            factor *= random.uniform(0.55, 1.35)
        elif ch in ".,:;)]}\"'":
            factor *= random.uniform(1.15, 2.3)
        elif ch in "([{":
            factor *= random.uniform(1.0, 1.9)
        return max(7, int(base * factor))

    def delay_for_backspace(self, line_mood: float = 1.0) -> int:
        speed = max(1, int(float(self.speed_var.get())))
        base = 1000.0 / speed
        return max(9, int(base * random.uniform(0.32, 0.90) * line_mood))

    def should_make_char_mistake(self, ch: str, probability: float) -> bool:
        return probability > 0 and (ch.isalpha() or ch.isdigit() or ch in "-_=[];',./") and random.random() < probability

    def should_make_word_mistake(self, word: str, probability: float) -> bool:
        lang = self.language_var.get()
        keywords = {k.lower() for k in self.KEYWORDS.get(lang, set())}
        if probability <= 0 or len(word) < 4 or word.lower() in keywords:
            return False
        return random.random() < probability

    def should_make_line_mistake(self, line: str, probability: float) -> bool:
        clean = line.strip()
        return probability > 0 and 8 <= len(clean) <= 140 and random.random() < probability

    def near_char(self, ch: str) -> str:
        lower = ch.lower()
        choices = self.NEAR_KEYS.get(lower)
        if choices:
            replacement = random.choice(choices)
        elif ch.isdigit():
            replacement = str((int(ch) + random.choice([-1, 1])) % 10)
        elif ch.isalpha():
            replacement = random.choice("abcdefghijklmnopqrstuvwxyz")
        else:
            replacement = ch
        return replacement.upper() if ch.isupper() else replacement

    def make_bad_word(self, word: str) -> str:
        if len(word) < 4:
            return word + self.near_char(word[-1])
        chars = list(word)
        mode = random.choice(["swap", "replace", "double", "missing", "wrong_suffix"])
        if mode == "swap" and len(chars) >= 4:
            i = random.randint(1, len(chars) - 2)
            chars[i], chars[i + 1] = chars[i + 1], chars[i]
        elif mode == "replace":
            i = random.randint(1, len(chars) - 1)
            chars[i] = self.near_char(chars[i])
        elif mode == "double":
            i = random.randint(0, len(chars) - 1)
            chars.insert(i, chars[i])
        elif mode == "missing" and len(chars) > 4:
            i = random.randint(1, len(chars) - 2)
            del chars[i]
        elif mode == "wrong_suffix":
            chars.append(self.near_char(chars[-1]))
        return "".join(chars)

    def make_bad_line(self, line: str) -> str:
        words = list(re.finditer(r"[A-Za-z_А-Яа-яЁё][A-Za-z0-9_А-Яа-яЁё]{3,}", line))
        if words:
            m = random.choice(words)
            return line[:m.start()] + self.make_bad_word(m.group(0)) + line[m.end():]
        return line + random.choice([";", ")", "}"])

    def play_next(self) -> None:
        if not self.running or self.paused:
            return
        if self.event_index >= len(self.events):
            elapsed = time.time() - self.started_at
            self.running = False
            self.paused = False
            self.highlight_syntax()
            self.status_var.set(f"Готово. Время: {elapsed:.1f} сек.")
            return
        event = self.events[self.event_index]
        self.event_index += 1
        self.execute_event(event)
        if self.event_index % 10 == 0 or event.value == "\n":
            self.highlight_syntax()
        self.after_id = self.root.after(max(1, event.delay_ms), self.play_next)

    def execute_event(self, event: TypeEvent) -> None:
        if event.kind == "type":
            self.preview.insert("insert", event.value)
            if self.auto_scroll_var.get():
                self.preview.see("insert")
        elif event.kind == "backspace":
            if self.preview.compare("insert", ">", "1.0"):
                self.preview.delete("insert-1c", "insert")
            if self.auto_scroll_var.get():
                self.preview.see("insert")
        if self.running and self.event_index % 30 == 0:
            total = max(1, len(self.events))
            self.status_var.set(f"Печатаю... {int(self.event_index / total * 100)}%")

    def strip_comments(self, text: str, language: str) -> str:
        if language == "HTML":
            return re.sub(r"<!--.*?-->", "", text, flags=re.S)
        if language in {"JavaScript", "TypeScript", "Go", "C++", "Rust", "CSS"}:
            text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
            return "\n".join(line.split("//", 1)[0].rstrip() for line in text.splitlines() if not line.lstrip().startswith("//"))
        if language == "Python":
            return "\n".join(line.split("#", 1)[0].rstrip() for line in text.splitlines() if not line.lstrip().startswith("#"))
        if language == "PostgreSQL / SQL":
            return "\n".join(line.split("--", 1)[0].rstrip() for line in text.splitlines() if not line.lstrip().startswith("--"))
        return text

    def highlight_syntax(self) -> None:
        for tag in ("keyword", "type", "string", "comment", "number", "function", "html_tag", "html_attr", "css_prop", "css_value", "sql_keyword"):
            self.preview.tag_remove(tag, "1.0", "end")
        text = self.preview.get("1.0", "end-1c")
        language = self.language_var.get()
        if language == "HTML":
            self.highlight_html(text)
        elif language == "CSS":
            self.highlight_css(text)
        elif language == "PostgreSQL / SQL":
            self.highlight_sql(text)
        elif language != "Text":
            self.highlight_code_like(text, language)

    def add_tag(self, tag: str, start: int, end: int) -> None:
        if end > start:
            self.preview.tag_add(tag, f"1.0+{start}c", f"1.0+{end}c")

    def highlight_code_like(self, text: str, language: str) -> None:
        for m in re.finditer(r"//.*?$|#.*?$", text, flags=re.M):
            if language not in {"HTML", "CSS"}:
                self.add_tag("comment", m.start(), m.end())
        for m in re.finditer(r"/\*.*?\*/", text, flags=re.S):
            self.add_tag("comment", m.start(), m.end())
        string_re = r"(`(?:\\.|[^`\\])*`|'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\")"
        if language == "Python":
            string_re = r"('''.*?'''|\"\"\".*?\"\"\"|'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\")"
        for m in re.finditer(string_re, text, flags=re.S):
            self.add_tag("string", m.start(), m.end())
        keywords = self.KEYWORDS.get(language, set())
        if keywords:
            pattern = r"\b(" + "|".join(re.escape(k) for k in sorted(keywords, key=len, reverse=True)) + r")\b"
            flags = re.I if language == "PostgreSQL / SQL" else 0
            for m in re.finditer(pattern, text, flags=flags):
                self.add_tag("keyword", m.start(), m.end())
        for m in re.finditer(r"\b([A-Za-z_][A-Za-z0-9_]*)\s*(?=\()", text):
            self.add_tag("function", m.start(1), m.end(1))
        for m in re.finditer(r"\b\d+(\.\d+)?\b", text):
            self.add_tag("number", m.start(), m.end())

    def highlight_html(self, text: str) -> None:
        for m in re.finditer(r"<!--.*?-->", text, flags=re.S):
            self.add_tag("comment", m.start(), m.end())
        for m in re.finditer(r"</?[\w:-]+|/?>", text):
            self.add_tag("html_tag", m.start(), m.end())
        for m in re.finditer(r"\b([a-zA-Z_:][-a-zA-Z0-9_:.]*)(?=\=)", text):
            self.add_tag("html_attr", m.start(1), m.end(1))
        for m in re.finditer(r"\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'", text):
            self.add_tag("string", m.start(), m.end())

    def highlight_css(self, text: str) -> None:
        for m in re.finditer(r"/\*.*?\*/", text, flags=re.S):
            self.add_tag("comment", m.start(), m.end())
        for m in re.finditer(r"@[a-zA-Z-]+", text):
            self.add_tag("keyword", m.start(), m.end())
        for m in re.finditer(r"([a-zA-Z-]+)\s*:", text):
            self.add_tag("css_prop", m.start(1), m.end(1))
        for m in re.finditer(r"#[0-9a-fA-F]{3,8}\b|\b\d+(\.\d+)?(px|rem|em|vh|vw|%)?\b", text):
            self.add_tag("number", m.start(), m.end())
        for m in re.finditer(r"\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'", text):
            self.add_tag("string", m.start(), m.end())

    def highlight_sql(self, text: str) -> None:
        for m in re.finditer(r"--.*?$", text, flags=re.M):
            self.add_tag("comment", m.start(), m.end())
        for m in re.finditer(r"/\*.*?\*/", text, flags=re.S):
            self.add_tag("comment", m.start(), m.end())
        for m in re.finditer(r"'(?:''|[^'])*'", text):
            self.add_tag("string", m.start(), m.end())
        keywords = self.KEYWORDS["PostgreSQL / SQL"]
        pattern = r"\b(" + "|".join(re.escape(k) for k in sorted(keywords, key=len, reverse=True)) + r")\b"
        for m in re.finditer(pattern, text, flags=re.I):
            self.add_tag("sql_keyword", m.start(), m.end())
        for m in re.finditer(r"\b\d+(\.\d+)?\b", text):
            self.add_tag("number", m.start(), m.end())

    def toggle_record_mode(self) -> None:
        if self.record_mode:
            self.exit_record_mode()
            return
        self.record_mode = True
        self.toolbar.grid_remove()
        self.options.grid_remove()
        if self.show_source_var.get():
            try:
                self.paned.forget(self.source_frame)
            except tk.TclError:
                pass
        self.preview_frame.configure(text="Окно записи OBS — F11/Esc для выхода")
        self.preview.focus_set()

    def exit_record_mode(self) -> None:
        if not self.record_mode:
            return
        self.record_mode = False
        self.toolbar.grid()
        self.options.grid()
        if self.show_source_var.get():
            try:
                panes = [str(pane) for pane in self.paned.panes()]
                if str(self.source_frame) not in panes:
                    self.paned.insert(0, self.source_frame, weight=1)
            except tk.TclError:
                try:
                    self.paned.add(self.source_frame, weight=1)
                except tk.TclError:
                    pass
        self.preview_frame.configure(text="Окно записи OBS")
        self.preview.focus_set()


def main() -> None:
    root = tk.Tk()
    try:
        style = ttk.Style()
        style.theme_use("clam")
    except tk.TclError:
        pass
    HumanTypingStudio(root)
    root.mainloop()


if __name__ == "__main__":
    main()
