#!/usr/bin/env python3
"""
Cute 8-bit–style Pomodoro timer (Tkinter).
"""

from __future__ import annotations

import tkinter as tk
from tkinter import font as tkfont
from enum import IntEnum


class Phase(IntEnum):
    WORK = 0
    SHORT_BREAK = 1
    LONG_BREAK = 2


# Retro-ish palette
BG = "#1b1b2e"
PANEL = "#16213e"
FG = "#eaeaea"
ACCENT = "#e94560"
DIM = "#8b8b9e"
BTN_BG = "#0f3460"
BTN_ACTIVE = "#533483"


class PomodoroApp:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Pomodoro")
        self.root.configure(bg=BG)
        self.root.minsize(320, 380)
        self.root.resizable(True, True)

        self.phase = Phase.WORK
        self.completed_work_sessions = 0
        self.running = False
        self._after_id: str | None = None

        # Durations (minutes) — read when a phase starts
        self.work_min = tk.IntVar(value=25)
        self.short_min = tk.IntVar(value=5)
        self.long_min = tk.IntVar(value=15)
        self.long_every = tk.IntVar(value=4)

        self.remaining_sec = self._duration_for_phase(Phase.WORK)

        self._build_ui()

    def _duration_for_phase(self, phase: Phase) -> int:
        if phase == Phase.WORK:
            return max(1, self.work_min.get()) * 60
        if phase == Phase.SHORT_BREAK:
            return max(1, self.short_min.get()) * 60
        return max(1, self.long_min.get()) * 60

    def _phase_label(self) -> str:
        return {
            Phase.WORK: "Focus",
            Phase.SHORT_BREAK: "Short break",
            Phase.LONG_BREAK: "Long break",
        }[self.phase]

    def _format_time(self, seconds: int) -> str:
        seconds = max(0, seconds)
        m, s = divmod(seconds, 60)
        return f"{m:02d}:{s:02d}"

    def _build_ui(self) -> None:
        mono = tkfont.nametofont("TkFixedFont").copy()
        mono.configure(size=42, weight="bold")

        small = tkfont.nametofont("TkFixedFont").copy()
        small.configure(size=12)

        outer = tk.Frame(self.root, bg=BG, padx=20, pady=20)
        outer.pack(fill=tk.BOTH, expand=True)

        panel = tk.Frame(outer, bg=PANEL, padx=16, pady=16, highlightbackground=ACCENT, highlightthickness=3)
        panel.pack(fill=tk.BOTH, expand=True)

        self.phase_var = tk.StringVar(value=self._phase_label())
        tk.Label(
            panel,
            textvariable=self.phase_var,
            font=small,
            fg=DIM,
            bg=PANEL,
        ).pack(pady=(0, 8))

        self.time_var = tk.StringVar(value=self._format_time(self.remaining_sec))
        tk.Label(
            panel,
            textvariable=self.time_var,
            font=mono,
            fg=FG,
            bg=PANEL,
        ).pack(pady=(0, 16))

        btn_row = tk.Frame(panel, bg=PANEL)
        btn_row.pack(fill=tk.X, pady=(0, 12))

        self.start_btn = tk.Button(
            btn_row,
            text="Start",
            command=self.toggle_start,
            font=small,
            fg=FG,
            bg=BTN_BG,
            activeforeground=FG,
            activebackground=BTN_ACTIVE,
            relief="ridge",
            bd=4,
            highlightthickness=0,
            padx=10,
            pady=6,
            cursor="hand2",
        )
        self.start_btn.pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            btn_row,
            text="Reset",
            command=self.reset_phase,
            font=small,
            fg=FG,
            bg=BTN_BG,
            activeforeground=FG,
            activebackground=BTN_ACTIVE,
            relief="ridge",
            bd=4,
            highlightthickness=0,
            padx=10,
            pady=6,
            cursor="hand2",
        ).pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            btn_row,
            text="Skip",
            command=self.skip_phase,
            font=small,
            fg=FG,
            bg=BTN_BG,
            activeforeground=FG,
            activebackground=BTN_ACTIVE,
            relief="ridge",
            bd=4,
            highlightthickness=0,
            padx=10,
            pady=6,
            cursor="hand2",
        ).pack(side=tk.LEFT)

        settings = tk.LabelFrame(panel, text=" Minutes ", font=small, fg=DIM, bg=PANEL, bd=2)
        settings.pack(fill=tk.X, pady=(8, 0))

        grid = tk.Frame(settings, bg=PANEL)
        grid.pack(padx=8, pady=8)

        def spin(parent, row, label, var, lo, hi):
            tk.Label(parent, text=label, font=small, fg=FG, bg=PANEL, anchor="w").grid(
                row=row, column=0, sticky="w", pady=2
            )
            sb = tk.Spinbox(
                parent,
                textvariable=var,
                from_=lo,
                to=hi,
                width=5,
                font=small,
                fg=FG,
                bg=BTN_BG,
                buttonbackground=PANEL,
                highlightthickness=0,
                readonlybackground=BTN_BG,
            )
            sb.grid(row=row, column=1, sticky="e", padx=(12, 0), pady=2)

        spin(grid, 0, "Focus", self.work_min, 1, 120)
        spin(grid, 1, "Short break", self.short_min, 1, 60)
        spin(grid, 2, "Long break", self.long_min, 1, 60)
        spin(grid, 3, "Long every N focus", self.long_every, 1, 10)

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _cancel_tick(self) -> None:
        if self._after_id is not None:
            self.root.after_cancel(self._after_id)
            self._after_id = None

    def _tick(self) -> None:
        if not self.running:
            return
        self.remaining_sec -= 1
        if self.remaining_sec <= 0:
            self.root.bell()
            self._advance_phase()
            self.running = False
            self.start_btn.configure(text="Start")
        self._refresh_display()
        if self.running:
            self._after_id = self.root.after(1000, self._tick)

    def _advance_phase(self) -> None:
        if self.phase == Phase.WORK:
            self.completed_work_sessions += 1
            n = max(1, self.long_every.get())
            if self.completed_work_sessions % n == 0:
                self.phase = Phase.LONG_BREAK
            else:
                self.phase = Phase.SHORT_BREAK
        else:
            self.phase = Phase.WORK
        self.remaining_sec = self._duration_for_phase(self.phase)

    def toggle_start(self) -> None:
        if self.running:
            self.running = False
            self._cancel_tick()
            self.start_btn.configure(text="Start")
            return
        self.running = True
        self.start_btn.configure(text="Pause")
        self._after_id = self.root.after(1000, self._tick)

    def reset_phase(self) -> None:
        self.running = False
        self._cancel_tick()
        self.remaining_sec = self._duration_for_phase(self.phase)
        self.start_btn.configure(text="Start")
        self._refresh_display()

    def skip_phase(self) -> None:
        self.running = False
        self._cancel_tick()
        self._advance_phase()
        self.start_btn.configure(text="Start")
        self._refresh_display()

    def _refresh_display(self) -> None:
        self.time_var.set(self._format_time(self.remaining_sec))
        self.phase_var.set(self._phase_label())

    def _on_close(self) -> None:
        self._cancel_tick()
        self.root.destroy()

    def run(self) -> None:
        self.root.mainloop()


def main() -> None:
    PomodoroApp().run()


if __name__ == "__main__":
    main()
