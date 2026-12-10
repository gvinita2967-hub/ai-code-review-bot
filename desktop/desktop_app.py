
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import sys
from pathlib import Path

# Locate the project folder
if getattr(sys, "frozen", False):
    PROJECT_FOLDER = Path(sys.executable).resolve().parent
else:
    PROJECT_FOLDER = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(PROJECT_FOLDER))

from app.reviewer import review_code


class AICodeReviewerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Code Reviewer")
        self.root.geometry("1050x750")
        self.root.minsize(800, 600)
        self.root.configure(bg="#101827")

        self.setup_ui()

    def setup_ui(self):
        header = tk.Frame(self.root, bg="#101827")
        header.pack(fill="x", padx=25, pady=20)

        tk.Label(
            header,
            text="AI CODE REVIEWER",
            font=("Segoe UI", 24, "bold"),
            fg="#60A5FA",
            bg="#101827"
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Intelligent Python Code Analysis",
            font=("Segoe UI", 11),
            fg="#CBD5E1",
            bg="#101827"
        ).pack(anchor="w", pady=5)

        tk.Label(
            self.root,
            text="Enter your Python code",
            font=("Segoe UI", 12, "bold"),
            fg="white",
            bg="#101827"
        ).pack(anchor="w", padx=25)

        self.code_input = tk.Text(
            self.root,
            height=13,
            font=("Consolas", 11),
            bg="#1E293B",
            fg="#E2E8F0",
            insertbackground="white",
            relief="flat",
            wrap="none",
            padx=12,
            pady=12
        )
        self.code_input.pack(fill="both", padx=25, pady=10, expand=True)

        buttons = tk.Frame(self.root, bg="#101827")
        buttons.pack(fill="x", padx=25, pady=10)

        self.review_button = tk.Button(
            buttons,
            text="REVIEW CODE",
            command=self.start_review,
            font=("Segoe UI", 11, "bold"),
            bg="#2563EB",
            fg="white",
            activebackground="#1D4ED8",
            relief="flat",
            padx=25,
            pady=12,
            cursor="hand2"
        )
        self.review_button.pack(side="left")

        tk.Button(
            buttons,
            text="CLEAR",
            command=self.clear_all,
            font=("Segoe UI", 10, "bold"),
            bg="#334155",
            fg="white",
            relief="flat",
            padx=20,
            pady=12,
            cursor="hand2"
        ).pack(side="left", padx=10)

        tk.Label(
            self.root,
            text="AI REVIEW RESULTS",
            font=("Segoe UI", 12, "bold"),
            fg="white",
            bg="#101827"
        ).pack(anchor="w", padx=25, pady=(10, 0))

        self.output = tk.Text(
            self.root,
            height=12,
            font=("Consolas", 10),
            bg="#1E293B",
            fg="#86EFAC",
            relief="flat",
            wrap="word",
            padx=12,
            pady=12
        )
        self.output.pack(fill="both", padx=25, pady=10, expand=True)

        self.status = tk.Label(
            self.root,
            text="Ready | Powered by Groq AI",
            font=("Segoe UI", 9),
            fg="#94A3B8",
            bg="#101827"
        )
        self.status.pack(anchor="w", padx=25, pady=12)

    def start_review(self):
        code = self.code_input.get("1.0", "end-1c").strip()

        if not code:
            messagebox.showwarning(
                "Empty Code",
                "Please enter some Python code first."
            )
            return

        self.review_button.config(state="disabled")
        self.output.delete("1.0", "end")
        self.output.insert("end", "Analyzing your code with Groq AI...")
        self.status.config(text="Review in progress...")

        threading.Thread(
            target=self.run_review,
            args=(code,),
            daemon=True
        ).start()

    def run_review(self, code):
        try:
            result = review_code(code)
            self.root.after(0, self.show_result, str(result))
        except Exception as error:
            self.root.after(0, self.show_error, str(error))

    def show_result(self, result):
        self.output.delete("1.0", "end")
        self.output.insert("end", result)
        self.review_button.config(state="normal")
        self.status.config(text="Review completed successfully.")

    def show_error(self, error):
        self.output.delete("1.0", "end")
        self.output.insert("end", error)
        self.review_button.config(state="normal")
        self.status.config(text="Review failed.")

    def clear_all(self):
        self.code_input.delete("1.0", "end")
        self.output.delete("1.0", "end")
        self.status.config(text="Ready | Powered by Groq AI")


if __name__ == "__main__":
    root = tk.Tk()
    app = AICodeReviewerApp(root)
    root.mainloop()
