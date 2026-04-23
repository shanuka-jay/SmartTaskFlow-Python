"""
utils.py - Smart TaskFlow Utility Functions
Helper functions used across the application.
"""

import tkinter as tk
from tkinter import ttk
import re
from datetime import datetime


# ─────────────────────────────────────────────
#  COLOR THEMES
# ─────────────────────────────────────────────

THEMES = {
    "light": {
        "bg":           "#F0F4F8",
        "sidebar_bg":   "#1E3A5F",
        "sidebar_fg":   "#FFFFFF",
        "card_bg":      "#FFFFFF",
        "card_border":  "#DCE4EF",
        "header_bg":    "#1E3A5F",
        "header_fg":    "#FFFFFF",
        "btn_primary":  "#2563EB",
        "btn_success":  "#16A34A",
        "btn_danger":   "#DC2626",
        "btn_warning":  "#D97706",
        "btn_fg":       "#FFFFFF",
        "fg":           "#1E293B",
        "fg_muted":     "#64748B",
        "entry_bg":     "#FFFFFF",
        "entry_fg":     "#1E293B",
        "tree_bg":      "#FFFFFF",
        "tree_sel":     "#DBEAFE",
        "tree_sel_fg":  "#1E3A5F",
        "row_odd":      "#F8FAFC",
        "row_even":     "#FFFFFF",
        "overdue_fg":   "#DC2626",
        "today_fg":     "#D97706",
        "done_fg":      "#16A34A",
        "accent":       "#2563EB",
        "separator":    "#E2E8F0",
    },
    "dark": {
        "bg":           "#0F172A",
        "sidebar_bg":   "#1E293B",
        "sidebar_fg":   "#E2E8F0",
        "card_bg":      "#1E293B",
        "card_border":  "#334155",
        "header_bg":    "#0F172A",
        "header_fg":    "#F1F5F9",
        "btn_primary":  "#3B82F6",
        "btn_success":  "#22C55E",
        "btn_danger":   "#EF4444",
        "btn_warning":  "#F59E0B",
        "btn_fg":       "#FFFFFF",
        "fg":           "#F1F5F9",
        "fg_muted":     "#94A3B8",
        "entry_bg":     "#334155",
        "entry_fg":     "#F1F5F9",
        "tree_bg":      "#1E293B",
        "tree_sel":     "#1D4ED8",
        "tree_sel_fg":  "#FFFFFF",
        "row_odd":      "#1E293B",
        "row_even":     "#243449",
        "overdue_fg":   "#F87171",
        "today_fg":     "#FBBF24",
        "done_fg":      "#4ADE80",
        "accent":       "#3B82F6",
        "separator":    "#334155",
    }
}

# Current theme (mutable)
current_theme = {"name": "light"}


def get_theme():
    """Return the current color theme dict."""
    return THEMES[current_theme["name"]]


def set_theme(name):
    """Set theme by name ('light' or 'dark')."""
    if name in THEMES:
        current_theme["name"] = name


def toggle_theme():
    """Toggle between light and dark."""
    current_theme["name"] = "dark" if current_theme["name"] == "light" else "light"
    return current_theme["name"]


# ─────────────────────────────────────────────
#  WIDGET HELPERS
# ─────────────────────────────────────────────

def center_window(win, width, height):
    """Center a Tk window on screen."""
    win.update_idletasks()
    sw = win.winfo_screenwidth()
    sh = win.winfo_screenheight()
    x = (sw - width) // 2
    y = (sh - height) // 2
    win.geometry(f"{width}x{height}+{x}+{y}")


def styled_button(parent, text, command, style="primary", padx=16, pady=8, font_size=10):
    """Create a modern styled button with hover glow."""
    t = get_theme()
    color_map = {
        "primary": t["btn_primary"],
        "success": t["btn_success"],
        "danger":  t["btn_danger"],
        "warning": t["btn_warning"],
        "muted":   t["fg_muted"],
    }
    bg = color_map.get(style, t["btn_primary"])
    bg_hover = _lighten(bg, 18)
    fg = t["btn_fg"]

    btn = tk.Button(
        parent, text=text, command=command,
        bg=bg, fg=fg, activebackground=bg_hover, activeforeground=fg,
        font=("Segoe UI", font_size, "bold"),
        padx=padx, pady=pady,
        relief="flat", cursor="hand2", bd=0,
        highlightthickness=0,
    )

    def on_enter(e):
        btn.config(bg=bg_hover)
    def on_leave(e):
        btn.config(bg=bg)

    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)
    return btn


def _darken(hex_color, amount=20):
    """Darken a hex color by a given amount."""
    try:
        hex_color = hex_color.lstrip("#")
        r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
        r = max(0, r - amount)
        g = max(0, g - amount)
        b = max(0, b - amount)
        return f"#{r:02x}{g:02x}{b:02x}"
    except Exception:
        return f"#{hex_color}"


def _lighten(hex_color, amount=20):
    """Lighten a hex color by a given amount."""
    try:
        hex_color = hex_color.lstrip("#")
        r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
        r = min(255, r + amount)
        g = min(255, g + amount)
        b = min(255, b + amount)
        return f"#{r:02x}{g:02x}{b:02x}"
    except Exception:
        return f"#{hex_color}"


def label_entry(parent, label_text, row, column=0, width=30, show=None, bg=None):
    """Create a label + entry pair and return the Entry widget."""
    t = get_theme()
    bg = bg or t["card_bg"]

    tk.Label(
        parent, text=label_text, bg=bg, fg=t["fg"],
        font=("Segoe UI", 10), anchor="w"
    ).grid(row=row, column=column, sticky="w", padx=8, pady=(8, 2))

    entry = tk.Entry(
        parent, width=width, show=show or "",
        bg=t["entry_bg"], fg=t["entry_fg"],
        insertbackground=t["entry_fg"],
        font=("Segoe UI", 10), relief="flat", bd=4
    )
    entry.grid(row=row, column=column + 1, sticky="ew", padx=8, pady=(8, 2))
    return entry


def show_message(title, message, kind="info", parent=None):
    """Show a message box."""
    from tkinter import messagebox
    if kind == "error":
        messagebox.showerror(title, message, parent=parent)
    elif kind == "warning":
        messagebox.showwarning(title, message, parent=parent)
    elif kind == "question":
        return messagebox.askyesno(title, message, parent=parent)
    else:
        messagebox.showinfo(title, message, parent=parent)


def format_date(date_str):
    """Format a YYYY-MM-DD date string to a readable format."""
    if not date_str:
        return "Not set"
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return dt.strftime("%d %b %Y")
    except ValueError:
        return date_str


def validate_date_str(date_str):
    """Return True if date string matches YYYY-MM-DD format."""
    if not date_str or not date_str.strip():
        return True  # Empty is OK (no due date)
    try:
        datetime.strptime(date_str.strip(), "%Y-%m-%d")
        return True
    except ValueError:
        return False
