import math
import tkinter as tk


def create_chessboard(parent, n=8, cell_size=64):
    """Create and return a BoardWidget instance."""
    widget = BoardWidget(parent, n=n, cell_size=cell_size)
    return widget


class BoardWidget(tk.Frame):
    """Dynamic N x N Chessboard widget for visualizing Knight's Tour."""

    def __init__(self, parent, n=8, cell_size=64, light_color="#F0D9B5", dark_color="#B58863"):
        super().__init__(parent, bg="#1E1E2E")
        self.n = n
        self.cell_size = cell_size
        self.light_color = light_color
        self.dark_color = dark_color
        self.current_path = []

        total_px = self.n * self.cell_size
        self.canvas = tk.Canvas(
            self,
            width=total_px,
            height=total_px,
            highlightthickness=2,
            highlightbackground="#45475A",
            bg="#181825"
        )
        self.canvas.pack(padx=6, pady=6)
        self.draw_board(self.n)

    def _square_center(self, row, col):
        """Return pixel (x, y) center of square (row, col)."""
        x = col * self.cell_size + self.cell_size / 2
        y = row * self.cell_size + self.cell_size / 2
        return x, y

    def draw_board(self, n):
        """Draw an alternating N x N chessboard."""
        if not isinstance(n, int) or isinstance(n, bool) or n < 1:
            raise ValueError("Board size n must be a positive integer.")

        self.n = n
        max_board_px = 520
        self.cell_size = max(28, min(68, max_board_px // self.n))
        total_px = self.n * self.cell_size

        self.canvas.config(width=total_px, height=total_px)
        self.clear_board()

        for r in range(self.n):
            for c in range(self.n):
                x1 = c * self.cell_size
                y1 = r * self.cell_size
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size
                fill = self.light_color if (r + c) % 2 == 0 else self.dark_color

                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=fill,
                    outline="#2B2B3B",
                    width=1,
                    tags=("square", f"sq_{r}_{c}")
                )

    def highlight_square(self, position, color="#F9E2AF", outline="#E64553", width=3):
        """Highlight a specific (row, col) square on the board."""
        if position is None:
            return
        row, col = position
        if not (0 <= row < self.n and 0 <= col < self.n):
            return

        x1 = col * self.cell_size + 2
        y1 = row * self.cell_size + 2
        x2 = (col + 1) * self.cell_size - 2
        y2 = (row + 1) * self.cell_size - 2

        self.canvas.create_rectangle(
            x1, y1, x2, y2,
            fill=color,
            outline=outline,
            width=width,
            tags="highlight"
        )

    def display_move_numbers(self, path):
        """Display the visit step number (1, 2, ...) inside visited squares."""
        self.canvas.delete("move_num")
        if not path:
            return

        font_size = max(8, min(16, int(self.cell_size * 0.28)))
        for idx, (r, c) in enumerate(path, start=1):
            if 0 <= r < self.n and 0 <= c < self.n:
                cx, cy = self._square_center(r, c)
                self.canvas.create_text(
                    cx, cy,
                    text=str(idx),
                    fill="#11111B",
                    font=("Segoe UI", font_size, "bold"),
                    tags="move_num"
                )

    def draw_path(self, path, line_color="#1E66F5", arrow_color="#D20F39"):
        """Draw connecting lines and directional arrows along the knight's path."""
        self.canvas.delete("path_line")
        if not path or len(path) < 2:
            return

        line_width = max(1.5, min(3.5, self.cell_size * 0.05))
        for i in range(len(path) - 1):
            r1, c1 = path[i]
            r2, c2 = path[i + 1]
            if not (0 <= r1 < self.n and 0 <= c1 < self.n and 0 <= r2 < self.n and 0 <= c2 < self.n):
                continue

            x1, y1 = self._square_center(r1, c1)
            x2, y2 = self._square_center(r2, c2)

            dx = x2 - x1
            dy = y2 - y1
            dist = math.hypot(dx, dy)
            if dist > 0:
                margin = min(self.cell_size * 0.16, dist * 0.2)
                sx = x1 + (dx / dist) * margin
                sy = y1 + (dy / dist) * margin
                ex = x2 - (dx / dist) * margin
                ey = y2 - (dy / dist) * margin
            else:
                sx, sy, ex, ey = x1, y1, x2, y2

            self.canvas.create_line(
                sx, sy, ex, ey,
                fill=line_color,
                width=line_width,
                arrow=tk.LAST,
                arrowshape=(8, 10, 4),
                activefill=arrow_color,
                tags="path_line"
            )

    def update_board(self, path, current_index=None):
        """Update board visuals for a given path (or partial path up to current_index)."""
        self.draw_board(self.n)
        if not path:
            self.current_path = []
            return

        if current_index is None:
            visible_path = path
        else:
            clamped = max(1, min(len(path), current_index))
            visible_path = path[:clamped]

        self.current_path = visible_path

        self.highlight_square(visible_path[0], color="#A6E3A1", outline="#40A02B", width=2)

        if len(visible_path) == len(path) and len(path) > 1:
            self.highlight_square(visible_path[-1], color="#F38BA8", outline="#D20F39", width=2)

        self.highlight_square(visible_path[-1], color="#89B4FA", outline="#1E66F5", width=3)

        self.draw_path(visible_path)
        self.display_move_numbers(visible_path)

    def clear_board(self):
        """Clear all drawings, highlights, numbers, and paths from the canvas."""
        self.current_path = []
        self.canvas.delete("all")
        for r in range(self.n):
            for c in range(self.n):
                x1 = c * self.cell_size
                y1 = r * self.cell_size
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size
                fill = self.light_color if (r + c) % 2 == 0 else self.dark_color
                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=fill,
                    outline="#2B2B3B",
                    width=1,
                    tags=("square", f"sq_{r}_{c}")
                )