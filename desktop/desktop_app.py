import re
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

# Locate the project folder. Keep this logic compatible with the existing
# source and PyInstaller builds.
if getattr(sys, "frozen", False):
    PROJECT_FOLDER = Path(sys.executable).resolve().parent
else:
    PROJECT_FOLDER = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(PROJECT_FOLDER))

from app.reviewer import review_code  # noqa: E402


class AICodeReviewerApp:
    """Desktop UI for the existing Groq-powered code review function."""

    COLORS = {
        "bg": "#0B1220",
        "surface": "#111C2E",
        "panel": "#172338",
        "panel_alt": "#1C2B42",
        "border": "#2B3B54",
        "text": "#E5EDF8",
        "muted": "#9BAFC8",
        "blue": "#3B82F6",
        "blue_hover": "#2563EB",
        "green": "#4ADE80",
        "header_cell": "#1E3A5F",
        "row_a": "#172338",
        "row_b": "#1B2A40",
    }

    # Six-column layout: serial number, location, problem, impact, severity,
    # and suggested fix. The proportions add up to 1.0.
    BUG_COLUMN_RATIOS = (0.055, 0.17, 0.20, 0.17, 0.10, 0.305)

    def __init__(self, root):
        self.root = root
        self.root.title("AI Code Reviewer")
        self.root.geometry("1180x850")
        self.root.minsize(900, 680)
        self.root.configure(bg=self.COLORS["bg"])

        self._result_widgets = []
        self._build_style()
        self.setup_ui()
        self._show_placeholder()

    def _build_style(self):
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(
            "Review.Vertical.TScrollbar",
            width=16,
            background="#3B82F6",
            troughcolor="#0B1220",
            bordercolor=self.COLORS["bg"],
            arrowcolor="#E5EDF8",
            relief="flat",
        )
        style.map(
            "Review.Vertical.TScrollbar",
            background=[("active", "#60A5FA"), ("pressed", "#2563EB")],
        )

    def setup_ui(self):
        main = tk.Frame(self.root, bg=self.COLORS["bg"])
        main.pack(fill="both", expand=True, padx=24, pady=(18, 12))

        # Header
        header = tk.Frame(main, bg=self.COLORS["bg"])
        header.pack(fill="x", pady=(0, 16))

        title_area = tk.Frame(header, bg=self.COLORS["bg"])
        title_area.pack(side="left", fill="x", expand=True)

        tk.Label(
            title_area,
            text="AI CODE REVIEWER",
            font=("Segoe UI", 25, "bold"),
            fg="#7DB4FF",
            bg=self.COLORS["bg"],
        ).pack(anchor="w")

        tk.Label(
            title_area,
            text="Intelligent Python Code Analysis",
            font=("Segoe UI", 10),
            fg=self.COLORS["muted"],
            bg=self.COLORS["bg"],
        ).pack(anchor="w", pady=(3, 0))

        tk.Label(
            header,
            text="GROQ AI  •  DESKTOP REVIEW",
            font=("Segoe UI", 9, "bold"),
            fg="#BFDBFE",
            bg="#172E50",
            padx=13,
            pady=8,
        ).pack(side="right", anchor="n", pady=5)

        # Code input panel
        code_card = tk.Frame(
            main,
            bg=self.COLORS["surface"],
            highlightbackground=self.COLORS["border"],
            highlightthickness=1,
        )
        code_card.pack(fill="x", pady=(0, 14))

        code_heading = tk.Frame(code_card, bg=self.COLORS["surface"])
        code_heading.pack(fill="x", padx=16, pady=(13, 8))

        tk.Label(
            code_heading,
            text="01  /  SOURCE CODE",
            font=("Segoe UI", 10, "bold"),
            fg=self.COLORS["text"],
            bg=self.COLORS["surface"],
        ).pack(side="left")

        tk.Label(
            code_heading,
            text="Paste Python code to analyse",
            font=("Segoe UI", 9),
            fg=self.COLORS["muted"],
            bg=self.COLORS["surface"],
        ).pack(side="right")

        editor_frame = tk.Frame(code_card, bg=self.COLORS["border"], padx=1, pady=1)
        editor_frame.pack(fill="x", padx=16, pady=(0, 12))
        editor_body = tk.Frame(editor_frame, bg=self.COLORS["panel"])
        editor_body.pack(fill="both", expand=True)

        self.code_input = tk.Text(
            editor_body,
            height=8,
            font=("Consolas", 10),
            bg=self.COLORS["panel"],
            fg=self.COLORS["text"],
            insertbackground="white",
            selectbackground="#264F78",
            relief="flat",
            wrap="none",
            padx=12,
            pady=10,
            undo=True,
        )
        code_scroll_y = ttk.Scrollbar(
            editor_body,
            orient="vertical",
            command=self.code_input.yview,
            style="Review.Vertical.TScrollbar",
        )
        code_scroll_x = ttk.Scrollbar(
            editor_body,
            orient="horizontal",
            command=self.code_input.xview,
            style="Review.Vertical.TScrollbar",
        )
        self.code_input.configure(
            yscrollcommand=code_scroll_y.set,
            xscrollcommand=code_scroll_x.set,
        )
        self.code_input.grid(row=0, column=0, sticky="nsew")
        code_scroll_y.grid(row=0, column=1, sticky="ns")
        code_scroll_x.grid(row=1, column=0, sticky="ew")
        editor_body.grid_rowconfigure(0, weight=1)
        editor_body.grid_columnconfigure(0, weight=1)

        actions = tk.Frame(code_card, bg=self.COLORS["surface"])
        actions.pack(fill="x", padx=16, pady=(0, 14))

        self.review_button = tk.Button(
            actions,
            text="▶  REVIEW CODE",
            command=self.start_review,
            font=("Segoe UI", 10, "bold"),
            bg=self.COLORS["blue"],
            fg="white",
            activebackground=self.COLORS["blue_hover"],
            activeforeground="white",
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2",
            borderwidth=0,
        )
        self.review_button.pack(side="left")

        tk.Button(
            actions,
            text="CLEAR",
            command=self.clear_all,
            font=("Segoe UI", 9, "bold"),
            bg="#334155",
            fg=self.COLORS["text"],
            activebackground="#475569",
            activeforeground="white",
            relief="flat",
            padx=19,
            pady=10,
            cursor="hand2",
            borderwidth=0,
        ).pack(side="left", padx=(9, 0))

        # Results panel. A canvas provides vertical scrolling for long reviews.
        result_card = tk.Frame(
            main,
            bg=self.COLORS["surface"],
            highlightbackground=self.COLORS["border"],
            highlightthickness=1,
        )
        result_card.pack(fill="both", expand=True)

        result_heading = tk.Frame(result_card, bg=self.COLORS["surface"])
        result_heading.pack(fill="x", padx=16, pady=(13, 10))

        tk.Label(
            result_heading,
            text="02  /  AI REVIEW RESULTS",
            font=("Segoe UI", 10, "bold"),
            fg=self.COLORS["text"],
            bg=self.COLORS["surface"],
        ).pack(side="left")

        self.result_badge = tk.Label(
            result_heading,
            text="WAITING FOR REVIEW",
            font=("Segoe UI", 8, "bold"),
            fg=self.COLORS["muted"],
            bg=self.COLORS["panel_alt"],
            padx=10,
            pady=5,
        )
        self.result_badge.pack(side="right")

        results_body = tk.Frame(result_card, bg=self.COLORS["surface"])
        results_body.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        results_body.grid_rowconfigure(0, weight=1)
        results_body.grid_columnconfigure(0, weight=1)

        self.result_canvas = tk.Canvas(
            results_body,
            bg=self.COLORS["bg"],
            highlightthickness=0,
            borderwidth=0,
        )
        self.result_scrollbar = ttk.Scrollbar(
            results_body,
            orient="vertical",
            command=self.result_canvas.yview,
            style="Review.Vertical.TScrollbar",
        )
        self.result_canvas.configure(
            yscrollcommand=self.result_scrollbar.set,
            yscrollincrement=22,
        )
        self.result_canvas.grid(row=0, column=0, sticky="nsew")
        self.result_scrollbar.grid(row=0, column=1, sticky="ns")

        self.result_inner = tk.Frame(self.result_canvas, bg=self.COLORS["bg"])
        self._canvas_window = self.result_canvas.create_window(
            (0, 0), window=self.result_inner, anchor="nw"
        )
        self.result_inner.bind("<Configure>", self._update_scroll_region)
        self.result_canvas.bind("<Configure>", self._resize_result_content)

        # Bind wheel events at the application level, but only scroll the
        # results canvas when the pointer is physically inside its viewport.
        # This keeps mouse-wheel scrolling in the source-code editor intact.
        self.root.bind_all("<MouseWheel>", self._on_result_mousewheel, add="+")
        self.root.bind_all("<Button-4>", self._on_result_mousewheel, add="+")
        self.root.bind_all("<Button-5>", self._on_result_mousewheel, add="+")
        self.root.bind_all("<Prior>", self._on_result_keyscroll, add="+")
        self.root.bind_all("<Next>", self._on_result_keyscroll, add="+")

        # Status bar
        status_bar = tk.Frame(main, bg=self.COLORS["bg"])
        status_bar.pack(fill="x", pady=(9, 0))

        self.status = tk.Label(
            status_bar,
            text="●  Ready  |  Powered by Groq AI",
            font=("Segoe UI", 9),
            fg=self.COLORS["muted"],
            bg=self.COLORS["bg"],
        )
        self.status.pack(side="left")

        tk.Label(
            status_bar,
            text="AI CODE REVIEWER",
            font=("Segoe UI", 8, "bold"),
            fg="#64748B",
            bg=self.COLORS["bg"],
        ).pack(side="right")

    def _resize_result_content(self, event):
        # Keep the embedded results frame exactly as wide as the viewport.
        # Its height is allowed to grow, which creates the vertical scroll range.
        self.result_canvas.itemconfigure(
            self._canvas_window, width=max(1, event.width)
        )
        self._update_scroll_region()

    def _update_scroll_region(self, _event=None):
        # Table labels can wrap after their parent is resized. Recalculate the
        # canvas bounds after Tk has completed all pending geometry updates.
        try:
            self.result_canvas.after_idle(self._sync_result_scroll_region)
        except tk.TclError:
            pass

    def _sync_result_scroll_region(self):
        try:
            self.result_canvas.update_idletasks()
            bounds = self.result_canvas.bbox(self._canvas_window)
            if bounds:
                left, top, right, bottom = bounds
                # Never let the scroll region become narrower than the viewport.
                right = max(right, self.result_canvas.winfo_width())
                self.result_canvas.configure(
                    scrollregion=(left, top, right, bottom)
                )
                # Refresh the scrollbar thumb immediately after content changes.
                self.result_scrollbar.set(*self.result_canvas.yview())
        except tk.TclError:
            pass

    def _pointer_is_over_results(self, event):
        try:
            left = self.result_canvas.winfo_rootx()
            top = self.result_canvas.winfo_rooty()
            right = left + self.result_canvas.winfo_width()
            bottom = top + self.result_canvas.winfo_height()
            return left <= event.x_root < right and top <= event.y_root < bottom
        except (AttributeError, tk.TclError):
            return False

    def _on_result_mousewheel(self, event):
        """Scroll review results with the wheel, without scrolling the editor."""
        if not self._pointer_is_over_results(event):
            return None

        if getattr(event, "num", None) == 4:       # Linux wheel up
            units = -3
        elif getattr(event, "num", None) == 5:    # Linux wheel down
            units = 3
        else:                                      # Windows / macOS
            delta = getattr(event, "delta", 0)
            if not delta:
                return "break"
            units = -max(1, abs(int(delta / 120))) * (1 if delta > 0 else -1) * 3

        try:
            self.result_canvas.yview_scroll(units, "units")
            return "break"
        except tk.TclError:
            return "break"

    def _on_result_keyscroll(self, event):
        """Allow Page Up / Page Down to scroll results when focused there."""
        try:
            focus = self.root.focus_get()
            if focus is self.result_canvas or self._is_descendant(focus, self.result_inner):
                direction = -1 if event.keysym == "Prior" else 1
                self.result_canvas.yview_scroll(direction * 8, "units")
                return "break"
        except tk.TclError:
            pass
        return None

    @staticmethod
    def _is_descendant(widget, ancestor):
        while widget is not None:
            if widget is ancestor:
                return True
            try:
                widget = widget.master
            except AttributeError:
                return False
        return False

    def _clear_result_content(self):
        for widget in self.result_inner.winfo_children():
            widget.destroy()
        self._result_widgets.clear()

    def _show_placeholder(self, message="Your AI review will appear here."):
        self._clear_result_content()
        placeholder = tk.Frame(self.result_inner, bg=self.COLORS["panel"], padx=20, pady=22)
        placeholder.pack(fill="x", padx=8, pady=8)
        tk.Label(
            placeholder,
            text=message,
            font=("Segoe UI", 10),
            fg=self.COLORS["muted"],
            bg=self.COLORS["panel"],
            anchor="w",
        ).pack(fill="x")
        self.result_badge.config(text="WAITING FOR REVIEW", fg=self.COLORS["muted"])
        self._update_scroll_region()
        self.result_canvas.yview_moveto(0)

    @staticmethod
    def _split_markdown_row(line):
        value = line.strip()
        if value.startswith("|"):
            value = value[1:]
        if value.endswith("|"):
            value = value[:-1]
        return [cell.strip() for cell in value.split("|")]

    @classmethod
    def _is_markdown_separator(cls, line):
        cells = cls._split_markdown_row(line)
        return bool(cells) and all(
            re.fullmatch(r":?-{3,}:?", cell.replace(" ", "")) for cell in cells
        )

    @classmethod
    def _extract_markdown_table(cls, text):
        """Return (headers, rows) for the first Markdown table in a section."""
        lines = text.splitlines()
        for index in range(len(lines) - 1):
            if "|" not in lines[index] or "|" not in lines[index + 1]:
                continue
            if not cls._is_markdown_separator(lines[index + 1]):
                continue

            headers = cls._split_markdown_row(lines[index])
            rows = []
            for row_line in lines[index + 2 :]:
                if "|" not in row_line.strip():
                    if row_line.strip():
                        break
                    continue
                cells = cls._split_markdown_row(row_line)
                if len(cells) < len(headers):
                    cells.extend([""] * (len(headers) - len(cells)))
                elif len(cells) > len(headers):
                    cells = cells[: len(headers) - 1] + [" | ".join(cells[len(headers) - 1 :])]
                rows.append(cells)
            if headers and rows:
                return headers, rows
        return None

    @staticmethod
    def _clean_inline_markdown(value):
        value = value.strip()
        value = re.sub(r"\*\*(.*?)\*\*", r"\1", value)
        value = re.sub(r"__(.*?)__", r"\1", value)
        value = re.sub(r"`([^`]*)`", r"\1", value)
        value = value.replace("\\", "")
        return value

    @classmethod
    def _clean_body_markdown(cls, text):
        cleaned = []
        for line in text.splitlines():
            stripped = line.strip()
            if stripped.startswith("```"):
                continue
            line = re.sub(r"^\s*[-*]\s+", "•  ", line)
            line = re.sub(r"\*\*(.*?)\*\*", r"\1", line)
            line = re.sub(r"__(.*?)__", r"\1", line)
            line = re.sub(r"`([^`]*)`", r"\1", line)
            cleaned.append(line)
        return "\n".join(cleaned).strip()

    @staticmethod
    def _split_sections(result):
        heading_pattern = re.compile(r"^\s*#{1,3}\s+(.+?)\s*$")
        sections = []
        current_title = None
        current_lines = []
        preamble = []

        for line in result.splitlines():
            match = heading_pattern.match(line)
            if match:
                if current_title is not None:
                    sections.append((current_title, "\n".join(current_lines).strip()))
                elif preamble:
                    preamble_text = "\n".join(preamble).strip()
                    if preamble_text and "AI CODE REVIEW" not in preamble_text.upper():
                        sections.append(("AI REVIEW", preamble_text))
                current_title = match.group(1).strip().strip("#").strip()
                current_lines = []
            elif current_title is None:
                preamble.append(line)
            else:
                current_lines.append(line)

        if current_title is not None:
            sections.append((current_title, "\n".join(current_lines).strip()))
        elif preamble:
            sections.append(("AI REVIEW", "\n".join(preamble).strip()))

        return [(title, body) for title, body in sections if title or body]

    def _add_section_card(self, title, body):
        card = tk.Frame(
            self.result_inner,
            bg=self.COLORS["panel"],
            highlightbackground=self.COLORS["border"],
            highlightthickness=1,
        )
        card.pack(fill="x", padx=8, pady=(8, 4))

        heading = tk.Frame(card, bg=self.COLORS["panel"])
        heading.pack(fill="x", padx=14, pady=(11, 6))
        tk.Label(
            heading,
            text=title.upper(),
            font=("Segoe UI", 10, "bold"),
            fg="#93C5FD",
            bg=self.COLORS["panel"],
            anchor="w",
        ).pack(side="left", fill="x", expand=True)

        divider = tk.Frame(card, bg=self.COLORS["border"], height=1)
        divider.pack(fill="x", padx=14)

        bug_section = bool(re.search(r"\bbugs?\b|\bissues?\b", title, re.IGNORECASE))
        table = self._extract_markdown_table(body) if bug_section else None

        if table:
            headers, rows = table
            self._render_bug_table(card, headers, rows)
        else:
            text = self._clean_body_markdown(body)
            if text:
                body_label = tk.Label(
                    card,
                    text=text,
                    font=("Segoe UI", 9),
                    fg=self.COLORS["text"],
                    bg=self.COLORS["panel"],
                    justify="left",
                    anchor="nw",
                    padx=14,
                    pady=11,
                    wraplength=max(450, self.root.winfo_width() - 110),
                )
                body_label.pack(fill="x")
                card.bind(
                    "<Configure>",
                    lambda event, widget=body_label: widget.configure(
                        wraplength=max(300, event.width - 36)
                    ),
                    add="+",
                )

    def _render_bug_table(self, parent, headers, rows):
        headers = [self._clean_inline_markdown(value) for value in headers]
        rows = [[self._clean_inline_markdown(value) for value in row] for row in rows]

        # Add a serial-number column when the model's table does not include one.
        first_header = headers[0].strip().lower() if headers else ""
        if first_header not in {"no", "no.", "#", "issue", "id"}:
            headers.insert(0, "No.")
            for index, row in enumerate(rows, start=1):
                row.insert(0, f"{index:02d}")

        # Normalize row lengths so every row fills the complete table.
        column_count = len(headers)
        for row in rows:
            if len(row) < column_count:
                row.extend([""] * (column_count - len(row)))
            elif len(row) > column_count:
                row[:] = row[: column_count - 1] + [" | ".join(row[column_count - 1 :])]

        table_wrap = tk.Frame(parent, bg=self.COLORS["panel"], padx=14, pady=12)
        table_wrap.pack(fill="x")

        table_title_row = tk.Frame(table_wrap, bg=self.COLORS["panel"])
        table_title_row.pack(fill="x", pady=(0, 8))
        tk.Label(
            table_title_row,
            text=f"{len(rows)} ISSUE{'S' if len(rows) != 1 else ''} DETECTED",
            font=("Segoe UI", 8, "bold"),
            fg=self.COLORS["muted"],
            bg=self.COLORS["panel"],
        ).pack(side="left")

        grid = tk.Frame(table_wrap, bg=self.COLORS["border"], padx=1, pady=1)
        grid.pack(fill="x")

        ratios = self._column_ratios(len(headers))
        for column, ratio in enumerate(ratios):
            grid.grid_columnconfigure(column, weight=max(1, int(ratio * 1000)), uniform="bugcols")

        # Header cells
        for column, header in enumerate(headers):
            cell = tk.Frame(grid, bg=self.COLORS["header_cell"], padx=1, pady=1)
            cell.grid(row=0, column=column, sticky="nsew", padx=1, pady=1)
            label = tk.Label(
                cell,
                text=header.upper(),
                font=("Segoe UI", 8, "bold"),
                fg="white",
                bg=self.COLORS["header_cell"],
                justify="left",
                anchor="w",
                padx=9,
                pady=11,
                wraplength=110,
            )
            label.pack(fill="both", expand=True)
            self._result_widgets.append((label, ratios[column], 18))

        # Body rows
        severity_index = next(
            (i for i, header in enumerate(headers) if "severity" in header.lower() or "priority" in header.lower()),
            -1,
        )
        for row_index, values in enumerate(rows, start=1):
            row_bg = self.COLORS["row_a"] if row_index % 2 else self.COLORS["row_b"]
            for column, value in enumerate(values):
                cell = tk.Frame(grid, bg=self.COLORS["border"], padx=1, pady=1)
                cell.grid(row=row_index, column=column, sticky="nsew", padx=1, pady=1)
                inner = tk.Frame(cell, bg=row_bg)
                inner.pack(fill="both", expand=True)

                if column == severity_index:
                    severity_bg, severity_fg = self._severity_colors(value)
                    severity = tk.Label(
                        inner,
                        text=value.upper() or "N/A",
                        font=("Segoe UI", 8, "bold"),
                        fg=severity_fg,
                        bg=severity_bg,
                        padx=8,
                        pady=5,
                    )
                    severity.pack(anchor="nw", padx=8, pady=9)
                else:
                    label = tk.Label(
                        inner,
                        text=value,
                        font=("Segoe UI", 9),
                        fg=self.COLORS["text"],
                        bg=row_bg,
                        justify="left",
                        anchor="nw",
                        padx=9,
                        pady=10,
                        wraplength=110,
                    )
                    label.pack(fill="both", expand=True)
                    self._result_widgets.append((label, ratios[column], 18))

        def update_table_wraps(event):
            available_width = max(600, event.width - 30)
            for widget, ratio, padding in self._result_widgets:
                try:
                    widget.configure(wraplength=max(65, int(available_width * ratio) - padding))
                except tk.TclError:
                    pass

        grid.bind("<Configure>", update_table_wraps)
        grid.after_idle(lambda: update_table_wraps(type("Event", (), {"width": grid.winfo_width()})()))

    @staticmethod
    def _column_ratios(column_count):
        if column_count == 6:
            return AICodeReviewerApp.BUG_COLUMN_RATIOS
        if column_count == 5:
            return (0.18, 0.22, 0.18, 0.11, 0.31)
        return tuple([1.0 / max(1, column_count)] * column_count)

    @staticmethod
    def _severity_colors(value):
        severity = value.strip().upper()
        if "CRITICAL" in severity or "HIGH" in severity:
            return "#4A2029", "#FCA5A5"
        if "MEDIUM" in severity or "MODERATE" in severity:
            return "#493819", "#FCD34D"
        if "LOW" in severity or "INFO" in severity:
            return "#173D35", "#86EFAC"
        return "#26364C", "#CBD5E1"

    def start_review(self):
        code = self.code_input.get("1.0", "end-1c").strip()
        if not code:
            messagebox.showwarning("Empty Code", "Please enter some Python code first.")
            return

        self.review_button.config(state="disabled", text="ANALYSING...")
        self.status.config(text="●  Review in progress...", fg="#FBBF24")
        self.result_badge.config(text="ANALYSING CODE", fg="#FBBF24")
        self._show_placeholder("Analysing your code with Groq AI. Please wait...")
        self.result_badge.config(text="ANALYSING CODE", fg="#FBBF24")

        threading.Thread(target=self.run_review, args=(code,), daemon=True).start()

    def run_review(self, code):
        try:
            result = review_code(code)
            self.root.after(0, self.show_result, str(result))
        except Exception as error:
            self.root.after(0, self.show_error, str(error))

    def show_result(self, result):
        self._clear_result_content()
        sections = [
            (title, body)
            for title, body in self._split_sections(result)
            if title.strip().upper() not in {"AI CODE REVIEW", "CODE REVIEW"} or body.strip()
        ]

        if not sections:
            self._show_placeholder("The AI returned an empty review.")
        else:
            for title, body in sections:
                self._add_section_card(title, body)
            self.result_badge.config(text="REVIEW COMPLETED", fg=self.COLORS["green"])

        self.review_button.config(state="normal", text="▶  REVIEW CODE")
        self.status.config(text="●  Review completed successfully.", fg=self.COLORS["green"])
        self._update_scroll_region()
        self.root.after(60, self._sync_result_scroll_region)
        self.result_canvas.yview_moveto(0)

    def show_error(self, error):
        self._show_placeholder(f"Review failed: {error}")
        self.result_badge.config(text="REVIEW FAILED", fg="#FCA5A5")
        self.review_button.config(state="normal", text="▶  REVIEW CODE")
        self.status.config(text="●  Review failed. Check your connection and API settings.", fg="#FCA5A5")

    def clear_all(self):
        self.code_input.delete("1.0", "end")
        self._show_placeholder()
        self.review_button.config(state="normal", text="▶  REVIEW CODE")
        self.status.config(text="●  Ready  |  Powered by Groq AI", fg=self.COLORS["muted"])
        self.result_canvas.yview_moveto(0)


if __name__ == "__main__":
    root = tk.Tk()
    app = AICodeReviewerApp(root)
    root.mainloop()
