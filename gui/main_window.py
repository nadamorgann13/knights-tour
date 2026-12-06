import queue
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from algorithm_runner import AlgorithmNotAvailableError, run_algorithm
from board_widget import BoardWidget
from input_validation import (
    ALGORITHM_CHOICES,
    ALGORITHM_PLACEHOLDER,
    MAX_BOARD_SIZE,
    MIN_BOARD_SIZE,
    parse_board_size,
    size_warning,
    validate_algorithm_choice,
)

DEFAULT_BOARD_SIZE = 5


class MainWindow:
    """Main application window for Knight's Tour Solver."""

    def __init__(self, root):
        self.root = root
        self.last_result = None
        self.animation_job = None

        self.is_running = False
        self.run_id = 0
        self.result_queue = queue.Queue()

        self.create_main_window()
        self.setup_layout()
        self.create_board_area()
        self.create_control_area()
        self.create_results_area()

    def create_main_window(self):
        """Configure main window title, size, and theme styling."""
        self.root.title("Knight's Tour Problem Solver - AI Project #13")
        self.root.geometry("940x660")
        self.root.minsize(800, 580)
        self.root.configure(bg="#1E1E2E")

        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TFrame", background="#1E1E2E")
        style.configure(
            "Header.TLabel",
            background="#181825",
            foreground="#CDD6F4",
            font=("Segoe UI", 15, "bold")
        )
        style.configure(
            "SubHeader.TLabel",
            background="#181825",
            foreground="#A6ADC8",
            font=("Segoe UI", 10)
        )
        style.configure(
            "Section.TLabel",
            background="#1E1E2E",
            foreground="#89DCEB",
            font=("Segoe UI", 11, "bold")
        )
        style.configure(
            "TLabel",
            background="#1E1E2E",
            foreground="#CDD6F4",
            font=("Segoe UI", 10)
        )
        style.configure(
            "Algo.TCombobox",
            fieldbackground="#313244",
            background="#45475A",
            foreground="#CDD6F4",
            arrowcolor="#CDD6F4"
        )
        style.map(
            "Algo.TCombobox",
            fieldbackground=[("readonly", "#313244")],
            foreground=[("readonly", "#CDD6F4")],
            selectbackground=[("readonly", "#313244")],
            selectforeground=[("readonly", "#CDD6F4")]
        )

    def setup_layout(self):
        """Create top header and main 2-column layout (Board + Controls/Results)."""
        self.header_frame = tk.Frame(self.root, bg="#181825", padx=16, pady=10)
        self.header_frame.pack(fill=tk.X)

        title_lbl = ttk.Label(
            self.header_frame,
            text="Knight's Tour Problem Solver",
            style="Header.TLabel"
        )
        title_lbl.pack(anchor=tk.W)

        subtitle_lbl = ttk.Label(
            self.header_frame,
            text="Backtracking  |  Genetic Algorithm  |  Memetic Algorithm  |  Dynamic N x N Board",
            style="SubHeader.TLabel"
        )
        subtitle_lbl.pack(anchor=tk.W, pady=(2, 0))

        self.main_container = tk.Frame(self.root, bg="#1E1E2E", padx=14, pady=12)
        self.main_container.pack(fill=tk.BOTH, expand=True)

        self.left_panel = tk.Frame(self.main_container, bg="#1E1E2E")
        self.left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        self.right_panel = tk.Frame(self.main_container, bg="#1E1E2E", width=350)
        self.right_panel.pack(side=tk.RIGHT, fill=tk.Y)
        self.right_panel.pack_propagate(False)

    def create_board_area(self):
        """Prepare the chessboard visualization area and status bar."""
        board_section = tk.LabelFrame(
            self.left_panel,
            text=" Chessboard & Path Visualization ",
            bg="#1E1E2E",
            fg="#89DCEB",
            font=("Segoe UI", 11, "bold"),
            bd=1,
            relief=tk.SOLID,
            padx=8,
            pady=8
        )
        board_section.pack(fill=tk.BOTH, expand=True)

        self.board_widget = BoardWidget(board_section, n=DEFAULT_BOARD_SIZE)
        self.board_widget.pack(expand=True)

        self.anim_status_var = tk.StringVar(value="Ready — Run an algorithm to view path.")
        self.anim_status_lbl = tk.Label(
            board_section,
            textvariable=self.anim_status_var,
            bg="#181825",
            fg="#A6ADC8",
            font=("Segoe UI", 9),
            pady=5,
            padx=10
        )
        self.anim_status_lbl.pack(fill=tk.X, side=tk.BOTTOM)

    def create_control_area(self):
        """Prepare controls for board size N, algorithm choice, running, animation, and reset."""
        control_section = tk.LabelFrame(
            self.right_panel,
            text=" Controls ",
            bg="#1E1E2E",
            fg="#89DCEB",
            font=("Segoe UI", 11, "bold"),
            bd=1,
            relief=tk.SOLID,
            padx=10,
            pady=10
        )
        control_section.pack(fill=tk.X, pady=(0, 10))

        size_row = tk.Frame(control_section, bg="#1E1E2E")
        size_row.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(size_row, text="Board Size (N):").pack(side=tk.LEFT)

        self.size_var = tk.StringVar(value=str(DEFAULT_BOARD_SIZE))
        self.size_spinbox = tk.Spinbox(
            size_row,
            from_=MIN_BOARD_SIZE,
            to=MAX_BOARD_SIZE,
            textvariable=self.size_var,
            width=6,
            font=("Segoe UI", 10),
            bg="#313244",
            fg="#CDD6F4",
            insertbackground="#CDD6F4",
            command=self._on_size_changed
        )
        self.size_spinbox.pack(side=tk.RIGHT)
        self.size_spinbox.bind("<Return>", lambda _e: self._on_size_changed())

        algo_row = tk.Frame(control_section, bg="#1E1E2E")
        algo_row.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(algo_row, text="Algorithm:").pack(side=tk.LEFT)

        self.algorithm_var = tk.StringVar(value=ALGORITHM_PLACEHOLDER)
        self.algorithm_combo = ttk.Combobox(
            algo_row,
            textvariable=self.algorithm_var,
            values=ALGORITHM_CHOICES,
            state="readonly",
            width=20,
            style="Algo.TCombobox"
        )
        self.algorithm_combo.pack(side=tk.RIGHT)

        btn_row = tk.Frame(control_section, bg="#1E1E2E")
        btn_row.pack(fill=tk.X, pady=(0, 6))

        self.solve_btn = tk.Button(
            btn_row,
            text="Run Algorithm",
            command=self.run_solver,
            bg="#A6E3A1",
            fg="#11111B",
            font=("Segoe UI", 10, "bold"),
            relief=tk.FLAT,
            padx=10,
            pady=6,
            cursor="hand2"
        )
        self.solve_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 4))

        self.animate_btn = tk.Button(
            btn_row,
            text="Animate",
            command=self.animate_solution,
            bg="#89B4FA",
            fg="#11111B",
            font=("Segoe UI", 10, "bold"),
            relief=tk.FLAT,
            padx=10,
            pady=6,
            cursor="hand2"
        )
        self.animate_btn.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(4, 0))

        self.reset_btn = tk.Button(
            control_section,
            text="Reset Board & Results",
            command=self.reset_application,
            bg="#F38BA8",
            fg="#11111B",
            font=("Segoe UI", 10, "bold"),
            relief=tk.FLAT,
            padx=10,
            pady=6,
            cursor="hand2"
        )
        self.reset_btn.pack(fill=tk.X)

    def create_results_area(self):
        """Prepare status banner, metrics summary, and path sequence display."""
        results_section = tk.LabelFrame(
            self.right_panel,
            text=" Results Panel ",
            bg="#1E1E2E",
            fg="#89DCEB",
            font=("Segoe UI", 11, "bold"),
            bd=1,
            relief=tk.SOLID,
            padx=10,
            pady=10
        )
        results_section.pack(fill=tk.BOTH, expand=True)

        self.status_banner_var = tk.StringVar(value="IDLE")
        self.status_banner = tk.Label(
            results_section,
            textvariable=self.status_banner_var,
            bg="#313244",
            fg="#CDD6F4",
            font=("Segoe UI", 10, "bold"),
            pady=5
        )
        self.status_banner.pack(fill=tk.X, pady=(0, 8))

        self.results_text = tk.Text(
            results_section,
            height=15,
            bg="#181825",
            fg="#CDD6F4",
            font=("Consolas", 9),
            relief=tk.FLAT,
            wrap=tk.WORD,
            state=tk.DISABLED
        )
        self.results_text.pack(fill=tk.BOTH, expand=True)

    def _set_status_banner(self, text, bg="#313244", fg="#CDD6F4"):
        self.status_banner_var.set(text)
        self.status_banner.config(bg=bg, fg=fg)

    def _parse_n(self):
        return parse_board_size(self.size_var.get())

    def _on_size_changed(self):
        if self.is_running:
            return
        self._cancel_animation()
        try:
            n = self._parse_n()
            self.board_widget.draw_board(n)
            self.last_result = None
            self.anim_status_var.set(f"Board set to {n} x {n}. Ready.")
            self._set_status_banner("IDLE", bg="#313244", fg="#CDD6F4")
            self._write_results([f"Board resized to {n} x {n}. No run results yet."])
        except ValueError:
            pass

    def _set_controls_running(self, running):
        """Lock the inputs while an algorithm is running, unlock afterwards."""
        self.is_running = running
        state = tk.DISABLED if running else tk.NORMAL
        self.solve_btn.config(state=state, text="Running..." if running else "Run Algorithm")
        self.animate_btn.config(state=state)
        self.size_spinbox.config(state=state)
        self.algorithm_combo.config(state=tk.DISABLED if running else "readonly")

    def _cancel_animation(self):
        if self.animation_job is not None:
            self.root.after_cancel(self.animation_job)
            self.animation_job = None

    def _write_results(self, lines):
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete("1.0", tk.END)
        self.results_text.insert(tk.END, "\n".join(lines))
        self.results_text.config(state=tk.DISABLED)

    @staticmethod
    def _format_path_sequence(path):
        """Format moves cleanly as numbered steps without flooding the panel."""
        if not path:
            return "[]"
        steps = [f"{i}:{pos}" for i, pos in enumerate(path, start=1)]
        return " -> ".join(steps)

    def run_solver(self):
        """Validate the inputs, then run the selected algorithm in the background."""
        if self.is_running:
            return
        self._cancel_animation()

        try:
            n = self._parse_n()
        except ValueError as exc:
            messagebox.showerror("Invalid Board Size", str(exc))
            return

        try:
            algorithm = validate_algorithm_choice(self.algorithm_var.get())
        except ValueError as exc:
            messagebox.showerror("No Algorithm Selected", str(exc))
            return

        warning = size_warning(n, algorithm)
        if warning and not messagebox.askyesno("Large Board", warning):
            return

        self.last_result = None
        self.board_widget.draw_board(n)
        self.anim_status_var.set(f"Running {algorithm} on {n} x {n}...")
        self._set_status_banner("RUNNING...", bg="#F9E2AF", fg="#11111B")
        self._write_results([f"Running {algorithm} on a {n} x {n} board..."])
        self._set_controls_running(True)

        self.run_id += 1
        current_run = self.run_id

        def worker():
            try:
                outcome = ("ok", run_algorithm(algorithm, n))
            except AlgorithmNotAvailableError as exc:
                outcome = ("missing", str(exc))
            except Exception as exc:
                outcome = ("error", f"{type(exc).__name__}: {exc}")
            self.result_queue.put((current_run, outcome))

        threading.Thread(target=worker, daemon=True).start()
        self.root.after(50, self._poll_result)

    def _poll_result(self):
        """Check (from the Tk thread) whether the background run has finished."""
        try:
            run, (kind, payload) = self.result_queue.get_nowait()
        except queue.Empty:
            if self.is_running:
                self.root.after(50, self._poll_result)
            return

        if run != self.run_id:
            if self.is_running:
                self.root.after(50, self._poll_result)
            return

        self._set_controls_running(False)

        if kind == "ok":
            self.last_result = payload
            self.show_result(payload)
        elif kind == "missing":
            self._set_status_banner("UNAVAILABLE", bg="#FAB387", fg="#11111B")
            self.anim_status_var.set("Selected algorithm backend is not available yet.")
            self._write_results(["Algorithm not available.", "", payload])
            messagebox.showwarning("Algorithm Not Available", payload)
        else:
            self._set_status_banner("ERROR", bg="#F38BA8", fg="#11111B")
            self.anim_status_var.set("Algorithm stopped with an error.")
            self._write_results(["The algorithm stopped with an error:", "", payload])
            messagebox.showerror("Algorithm Error", payload)

    def show_result(self, result):
        """Display actual metrics and visualize path only when a full valid tour exists."""
        n = result["board_size"]
        solved = bool(result.get("success"))
        path = result.get("path") or []

        lines = [
            f"Algorithm     : {result['algorithm']}",
            f"Board Size    : {n} x {n}",
            f"Status        : {'Solved' if solved else 'Failed'}",
            f"Exec Time     : {result['execution_time']:.6f} s",
        ]

        if result.get("nodes_explored") is not None:
            lines.append(f"Nodes Explored: {result['nodes_explored']}")
        if result.get("generations") is not None:
            lines.append(f"Generations   : {result['generations']}")
        if result.get("best_fitness") is not None:
            lines.append(f"Best Fitness  : {result['best_fitness']}")

        if solved and path:
            self._set_status_banner("SOLVED", bg="#A6E3A1", fg="#11111B")
            self.board_widget.draw_board(n)
            self.board_widget.update_board(path)
            self.anim_status_var.set(f"Solved! Full tour ({len(path)} moves). Press Animate to replay.")
            lines += [
                f"Total Moves   : {len(path)} / {n * n}",
                "",
                "Move Sequence:",
                self._format_path_sequence(path),
            ]
        else:
            self._set_status_banner("FAILED", bg="#F38BA8", fg="#11111B")
            self.board_widget.draw_board(n)
            self.board_widget.clear_board()
            self.anim_status_var.set(f"No complete valid tour found for {n} x {n}.")
            lines += [
                "",
                "No complete valid tour was found.",
                "Incomplete/invalid paths are not displayed as solutions.",
            ]

        self._write_results(lines)

    def animate_solution(self):
        """Step-by-step animation of the last validated solved path."""
        self._cancel_animation()
        if not self.last_result or not self.last_result.get("success") or not self.last_result.get("path"):
            messagebox.showinfo(
                "Nothing to Animate",
                "Run an algorithm first and get a valid solved tour, then press Animate."
            )
            return

        path = self.last_result["path"]
        n = self.last_result["board_size"]
        self.board_widget.draw_board(n)
        delay_ms = max(55, min(350, 2500 // max(1, len(path))))

        def step(idx):
            self.board_widget.update_board(path, current_index=idx)
            if idx < len(path):
                self.anim_status_var.set(f"Animating move {idx} / {len(path)} -> {path[idx - 1]}")
                self.animation_job = self.root.after(delay_ms, lambda: step(idx + 1))
            else:
                self.anim_status_var.set(f"Animation complete: {len(path)} / {len(path)} moves.")
                self.animation_job = None

        step(1)

    def reset_application(self):
        """Reset inputs, board, animation, and results to the initial state."""
        self._cancel_animation()

        self.run_id += 1
        self._set_controls_running(False)

        self.last_result = None
        self.size_var.set(str(DEFAULT_BOARD_SIZE))
        self.algorithm_var.set(ALGORITHM_PLACEHOLDER)
        self.board_widget.draw_board(DEFAULT_BOARD_SIZE)
        self._set_status_banner("IDLE", bg="#313244", fg="#CDD6F4")
        self.anim_status_var.set("Board and results reset. Ready.")
        self._write_results(["Board and results reset. Ready."])


if __name__ == "__main__":
    root = tk.Tk()
    app = MainWindow(root)
    root.mainloop()