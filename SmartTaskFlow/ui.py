"""
ui.py - Smart TaskFlow GUI Module  (v2 – fully fixed)
Fixes applied:
  1. Register form – scrollable, full visibility, proper layout
  2. Input fields – visible borders/background, not all-white
  3. After successful register – auto-navigate to Login tab (1.5s)
  4. Status toggle on task list – dedicated button + right-click menu
  5. Edit Task popup now includes Status field (Pending/Completed)
  6. Treeview heading colours via 'clam' theme (works on all OSes)
  7. Alignment improvements across all pages
  8. Card/panel backgrounds clearly distinct from page background
  9. Sidebar wider so labels never clip
  10. All pages wrapped in scrollable canvas
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime
import os

import auth
import task_manager as tm
from utils import (
    center_window, styled_button, get_theme, set_theme,
    show_message, format_date, validate_date_str,
)

# ══════════════════════════════════════════════════════════════════
#  SHARED STYLE HELPERS
# ══════════════════════════════════════════════════════════════════

def _apply_treeview_style():
    """Apply Treeview style that works cross-platform (uses 'clam' theme)."""
    t = get_theme()
    style = ttk.Style()
    try:
        style.theme_use("clam")
    except Exception:
        pass

    style.configure("TF.Treeview",
                    background=t["tree_bg"],
                    foreground=t["fg"],
                    fieldbackground=t["tree_bg"],
                    rowheight=34,
                    font=("Segoe UI", 10),
                    borderwidth=0)
    style.configure("TF.Treeview.Heading",
                    background=t["header_bg"],
                    foreground="#FFFFFF",
                    font=("Segoe UI", 10, "bold"),
                    relief="flat",
                    padding=(8, 6))
    style.map("TF.Treeview",
              background=[("selected", t["tree_sel"])],
              foreground=[("selected", t["tree_sel_fg"])])
    style.map("TF.Treeview.Heading",
              background=[("active", t["accent"])])


def _entry(parent, textvariable=None, show=None, width=None):
    """
    Modern Entry widget with focus-glow border.
    Callers use e.pack(...) / e.grid(...) as usual — calls are forwarded
    to the outer wrapper Frame so the styled border is always visible.
    """
    t = get_theme()
    outer = tk.Frame(parent, bg=t["card_border"], padx=2, pady=2)

    entry_kw = dict(
        font=("Segoe UI", 11),
        bg=t["entry_bg"],
        fg=t["entry_fg"],
        insertbackground=t["accent"],
        relief="flat",
        bd=0,
        highlightthickness=0,
    )
    if textvariable: entry_kw["textvariable"] = textvariable
    if show:         entry_kw["show"] = show
    if width:        entry_kw["width"] = width

    e = tk.Entry(outer, **entry_kw)
    # Pack entry inside wrapper (ipady here gives internal height)
    e.pack(fill="x", ipady=5, padx=4)

    def _on_focus_in(evt):  outer.config(bg=t["accent"])
    def _on_focus_out(evt): outer.config(bg=t["card_border"])
    e.bind("<FocusIn>",  _on_focus_in)
    e.bind("<FocusOut>", _on_focus_out)

    # Proxy layout methods so callers pack/grid the outer frame
    _real_pack  = outer.pack
    _real_grid  = outer.grid
    _real_place = outer.place
    def _pack(*a, **kw):  kw.pop("ipady", None); _real_pack(*a, **kw)
    def _grid(*a, **kw):  _real_grid(*a, **kw)
    def _place(*a, **kw): _real_place(*a, **kw)
    e.pack  = _pack
    e.grid  = _grid
    e.place = _place
    e._outer = outer
    return e


def _text_widget(parent, height=4):
    """Multi-line Text widget with focus-glow border matching _entry style."""
    t = get_theme()
    outer = tk.Frame(parent, bg=t["card_border"], padx=2, pady=2)
    w = tk.Text(outer, font=("Segoe UI", 10), height=height,
                bg=t["entry_bg"], fg=t["entry_fg"],
                insertbackground=t["accent"],
                relief="flat", bd=0,
                highlightthickness=0)
    w.pack(fill="x", padx=4, pady=2)

    def _on_focus_in(evt):  outer.config(bg=t["accent"])
    def _on_focus_out(evt): outer.config(bg=t["card_border"])
    w.bind("<FocusIn>",  _on_focus_in)
    w.bind("<FocusOut>", _on_focus_out)

    # Proxy layout methods
    _real_pack  = outer.pack
    _real_grid  = outer.grid
    _real_place = outer.place
    def _pack(*a, **kw):  kw.pop("ipady", None); _real_pack(*a, **kw)
    def _grid(*a, **kw):  _real_grid(*a, **kw)
    def _place(*a, **kw): _real_place(*a, **kw)
    w.pack  = _pack
    w.grid  = _grid
    w.place = _place
    w._outer = outer
    return w


def _section_hdr(parent, text, bg=None):
    t = get_theme()
    bg = bg or t["bg"]
    f = tk.Frame(parent, bg=bg)
    tk.Label(f, text=text, bg=bg, fg=t["fg"],
             font=("Segoe UI", 13, "bold")).pack(side="left")
    tk.Frame(f, bg=t["separator"], height=2).pack(
        side="left", fill="x", expand=True, padx=(12, 0), pady=7)
    return f


# ══════════════════════════════════════════════════════════════════
#  LOGIN / REGISTER WINDOW
# ══════════════════════════════════════════════════════════════════

class AuthWindow:
    """Login and Registration window."""

    def __init__(self, on_login_success):
        self.on_login_success = on_login_success
        self.root = tk.Tk()
        self.root.title("Smart TaskFlow — Login")
        self.root.resizable(False, False)
        center_window(self.root, 500, 680)
        self._build()
        self.root.mainloop()

    def _build(self):
        t = get_theme()
        self.root.config(bg=t["bg"])

        # Banner — gradient simulation using two stacked frames
        banner = tk.Frame(self.root, bg=t["sidebar_bg"], height=120)
        banner.pack(fill="x")
        banner.pack_propagate(False)

        # Decorative accent strip at top of banner
        tk.Frame(banner, bg=t["accent"], height=4).pack(fill="x")

        inner_banner = tk.Frame(banner, bg=t["sidebar_bg"])
        inner_banner.pack(fill="both", expand=True, padx=32)

        tk.Label(inner_banner, text="✅  Smart TaskFlow",
                 bg=t["sidebar_bg"], fg="#FFFFFF",
                 font=("Segoe UI", 21, "bold")).pack(pady=(14, 2), anchor="w")
        tk.Label(inner_banner, text="Your personal productivity companion",
                 bg=t["sidebar_bg"], fg="#93C5FD",
                 font=("Segoe UI", 10)).pack(anchor="w")

        # Tab buttons — pill-style with bottom indicator feel
        tab_row = tk.Frame(self.root, bg=t["card_bg"], height=48)
        tab_row.pack(fill="x")
        tab_row.pack_propagate(False)

        self.btn_login_tab = tk.Button(
            tab_row, text="Login", command=self._show_login,
            font=("Segoe UI", 11, "bold"), relief="flat", bd=0,
            cursor="hand2", padx=0, pady=0)
        self.btn_login_tab.pack(side="left", expand=True, fill="both")

        # Thin vertical divider
        tk.Frame(tab_row, bg=t["separator"], width=1).pack(side="left", fill="y", pady=8)

        self.btn_reg_tab = tk.Button(
            tab_row, text="Register", command=self._show_register,
            font=("Segoe UI", 11, "bold"), relief="flat", bd=0,
            cursor="hand2", padx=0, pady=0)
        self.btn_reg_tab.pack(side="left", expand=True, fill="both")

        # Thin accent underline beneath tab row
        tk.Frame(self.root, bg=t["separator"], height=1).pack(fill="x")

        # Scrollable content
        self.canvas = tk.Canvas(self.root, bg=t["bg"], bd=0, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.content = tk.Frame(self.canvas, bg=t["bg"])
        self._win_id = self.canvas.create_window((0, 0), window=self.content, anchor="nw")
        self.content.bind("<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>",
            lambda e: self.canvas.itemconfig(self._win_id, width=e.width))

        self._show_login()

    # ─── helpers ────────────────────────────────────────────────

    def _clear(self):
        for w in self.content.winfo_children():
            w.destroy()

    def _tab_colors(self, active):
        t = get_theme()
        # Active tab: white bg with accent text; inactive: light grey bg
        self.btn_login_tab.config(
            bg=t["card_bg"]    if active == "login" else t["bg"],
            fg=t["accent"]     if active == "login" else t["fg_muted"],
            font=("Segoe UI", 11, "bold") if active == "login" else ("Segoe UI", 11))
        self.btn_reg_tab.config(
            bg=t["card_bg"]    if active == "register" else t["bg"],
            fg=t["accent"]     if active == "register" else t["fg_muted"],
            font=("Segoe UI", 11, "bold") if active == "register" else ("Segoe UI", 11))

    # ─── LOGIN tab ───────────────────────────────────────────────

    def _show_login(self):
        self._clear()
        self._tab_colors("login")
        t   = get_theme()
        bg  = t["bg"]
        pad = tk.Frame(self.content, bg=bg, padx=50)
        pad.pack(fill="x", expand=True)

        tk.Label(pad, text="Welcome back! 👋",
                 bg=bg, fg=t["fg"],
                 font=("Segoe UI", 15, "bold")).pack(pady=(28, 4), anchor="w")
        tk.Label(pad, text="Sign in to continue managing your tasks",
                 bg=bg, fg=t["fg_muted"],
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(0, 22))

        tk.Label(pad, text="Username", bg=bg, fg=t["fg"],
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.login_user = _entry(pad)
        self.login_user.pack(fill="x", pady=(4, 14))
        self.login_user.focus()

        tk.Label(pad, text="Password", bg=bg, fg=t["fg"],
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.login_pass = _entry(pad, show="●")
        self.login_pass.pack(fill="x", pady=(4, 6))
        self.login_pass.bind("<Return>", lambda e: self._do_login())

        self.login_msg = tk.Label(pad, text="", bg=bg, fg=t["overdue_fg"],
                                  font=("Segoe UI", 9), wraplength=380, justify="left")
        self.login_msg.pack(anchor="w", pady=(4, 14))

        styled_button(pad, "  Sign In →  ", self._do_login,
                      "primary", pady=10, font_size=11).pack(fill="x", pady=(0, 28))

    def _do_login(self):
        user, msg = auth.login_user(
            self.login_user.get(), self.login_pass.get())
        if user:
            self.root.destroy()
            self.on_login_success(user)
        else:
            self.login_msg.config(text=f"⚠  {msg}")

    # ─── REGISTER tab ────────────────────────────────────────────

    def _show_register(self):
        self._clear()
        self._tab_colors("register")
        t   = get_theme()
        bg  = t["bg"]
        pad = tk.Frame(self.content, bg=bg, padx=50)
        pad.pack(fill="x", expand=True)

        tk.Label(pad, text="Create Account 🚀",
                 bg=bg, fg=t["fg"],
                 font=("Segoe UI", 14, "bold")).pack(pady=(18, 2), anchor="w")
        tk.Label(pad, text="Join Smart TaskFlow today — it's free!",
                 bg=bg, fg=t["fg_muted"],
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(0, 14))

        def field(label, show=None):
            tk.Label(pad, text=label, bg=bg, fg=t["fg"],
                     font=("Segoe UI", 10, "bold")).pack(anchor="w")
            e = _entry(pad, show=show)
            e.pack(fill="x", pady=(4, 10))
            return e

        self.reg_name    = field("Full Name  (optional)")
        self.reg_user    = field("Username  (min 3 chars, letters & numbers only)")
        self.reg_pass    = field("Password  (min 4 characters)", show="●")
        self.reg_confirm = field("Confirm Password", show="●")
        self.reg_confirm.bind("<Return>", lambda e: self._do_register())

        self.reg_msg = tk.Label(pad, text="", bg=bg, fg=t["overdue_fg"],
                                font=("Segoe UI", 9), wraplength=380, justify="left")
        self.reg_msg.pack(anchor="w", pady=(0, 8))

        styled_button(pad, "  Create Account  ", self._do_register,
                      "primary", pady=10, font_size=11).pack(fill="x", pady=(0, 18))

    def _do_register(self):
        t = get_theme()
        if self.reg_pass.get() != self.reg_confirm.get():
            self.reg_msg.config(fg=t["overdue_fg"],
                                text="⚠  Passwords do not match.")
            return

        ok, msg = auth.register_user(
            self.reg_user.get(), self.reg_pass.get(), self.reg_name.get())

        if ok:
            # Show brief success then auto-switch to Login tab
            self.reg_msg.config(fg=t["done_fg"],
                text="✓  Account created successfully!  Redirecting to Login…")
            self.root.after(1500, self._show_login)
        else:
            self.reg_msg.config(fg=t["overdue_fg"], text=f"⚠  {msg}")


# ══════════════════════════════════════════════════════════════════
#  MAIN APPLICATION WINDOW
# ══════════════════════════════════════════════════════════════════

class MainApp:
    NAV_ITEMS = [
        ("🏠  Dashboard",   "dashboard"),
        ("➕  Add Task",    "add"),
        ("📋  All Tasks",   "tasks"),
        ("🔍  Search",      "search"),
        ("📊  Reports",     "reports"),
        ("⚙️   Settings",   "settings"),
    ]

    def __init__(self, user):
        self.user         = user
        self.current_page = None
        self.root         = tk.Tk()
        self.root.title(f"Smart TaskFlow — {user['full_name']}")
        self.root.minsize(960, 620)
        center_window(self.root, 1150, 700)
        self.root.config(bg=get_theme()["bg"])
        self._build_layout()
        self._navigate("dashboard")
        self.root.mainloop()

    def _build_layout(self):
        t = get_theme()

        # Sidebar
        self.sidebar = tk.Frame(self.root, bg=t["sidebar_bg"], width=224)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(self.sidebar, text="✅  TaskFlow",
                 bg=t["sidebar_bg"], fg="#FFFFFF",
                 font=("Segoe UI", 16, "bold")).pack(
                 fill="x", pady=(28, 2), padx=22, anchor="w")
        tk.Label(self.sidebar, text="Smart Task Manager",
                 bg=t["sidebar_bg"], fg="#93C5FD",
                 font=("Segoe UI", 8)).pack(fill="x", padx=22, anchor="w")
        tk.Frame(self.sidebar, bg="#334D6E", height=1).pack(fill="x", padx=20, pady=16)

        self.nav_buttons = {}
        for label, page in self.NAV_ITEMS:
            btn = tk.Button(
                self.sidebar, text=label, anchor="w",
                bg=t["sidebar_bg"], fg=t["sidebar_fg"],
                font=("Segoe UI", 10), relief="flat", bd=0,
                padx=24, pady=11, cursor="hand2",
                command=lambda p=page: self._navigate(p))
            btn.pack(fill="x")
            btn.bind("<Enter>",
                lambda e, b=btn: b.config(bg="#2D4E72")
                    if b.cget("bg") != "#2563EB" else None)
            btn.bind("<Leave>",
                lambda e, b=btn, pg=page:
                    b.config(bg="#2563EB" if self.current_page == pg
                             else t["sidebar_bg"]))
            self.nav_buttons[page] = btn

        tk.Frame(self.sidebar, bg=t["sidebar_bg"]).pack(fill="y", expand=True)
        tk.Frame(self.sidebar, bg="#334D6E", height=1).pack(fill="x", padx=20, pady=(0, 12))
        tk.Label(self.sidebar, text=f"👤  {self.user['full_name']}",
                 bg=t["sidebar_bg"], fg="#93C5FD",
                 font=("Segoe UI", 9)).pack(fill="x", padx=22, anchor="w")
        styled_button(self.sidebar, "⬅  Logout", self._logout,
                      "danger", padx=16, pady=8).pack(fill="x", padx=16, pady=12)

        self.content_area = tk.Frame(self.root, bg=t["bg"])
        self.content_area.pack(side="left", fill="both", expand=True)

    def _navigate(self, page):
        self.current_page = page
        t = get_theme()
        for p, btn in self.nav_buttons.items():
            btn.config(bg="#2563EB" if p == page else t["sidebar_bg"])
        for w in self.content_area.winfo_children():
            w.destroy()
        {
            "dashboard": DashboardPage,
            "add":       AddTaskPage,
            "tasks":     TasksPage,
            "search":    SearchPage,
            "reports":   ReportsPage,
            "settings":  SettingsPage,
        }.get(page, DashboardPage)(self.content_area, self.user, self._navigate)

    def _logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?",
                               parent=self.root):
            self.root.destroy()
            AuthWindow(lambda u: MainApp(u))


# ══════════════════════════════════════════════════════════════════
#  BASE PAGE
# ══════════════════════════════════════════════════════════════════

class BasePage:
    def __init__(self, parent, user, navigate):
        self.parent   = parent
        self.user     = user
        self.navigate = navigate
        self.t        = get_theme()
        self._build()

    def _build(self): pass

    def _page_header(self, icon, title, subtitle=""):
        t   = self.t
        hdr = tk.Frame(self.parent, bg=t["header_bg"], height=68)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        inner = tk.Frame(hdr, bg=t["header_bg"])
        inner.pack(fill="both", expand=True, padx=28)
        tk.Label(inner, text=f"{icon}  {title}",
                 bg=t["header_bg"], fg=t["header_fg"],
                 font=("Segoe UI", 17, "bold")).pack(side="left", pady=16)
        if subtitle:
            tk.Label(inner, text=subtitle,
                     bg=t["header_bg"], fg="#93C5FD",
                     font=("Segoe UI", 9)).pack(side="left", padx=(14, 0))

    def _scrollable(self, parent=None):
        parent = parent or self.parent
        t      = self.t
        outer  = tk.Frame(parent, bg=t["bg"])
        outer.pack(fill="both", expand=True)
        canvas = tk.Canvas(outer, bg=t["bg"], bd=0, highlightthickness=0)
        vsb    = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        frame  = tk.Frame(canvas, bg=t["bg"])
        frame.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        win_id = canvas.create_window((0, 0), window=frame, anchor="nw")
        canvas.configure(yscrollcommand=vsb.set)
        canvas.bind("<Configure>",
            lambda e: canvas.itemconfig(win_id, width=e.width))
        canvas.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")
        canvas.bind_all("<MouseWheel>",
            lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        return frame

    def _card(self, parent, padx=28, pady=20):
        t = self.t
        outer = tk.Frame(parent, bg=t["card_bg"],
                         highlightbackground=t["card_border"],
                         highlightthickness=1)
        outer.pack(fill="x", padx=24, pady=(0, 12))
        inner = tk.Frame(outer, bg=t["card_bg"])
        inner.pack(fill="x", padx=padx, pady=pady)
        return inner

    def _stat_card(self, parent, label, value, color, col):
        c = tk.Frame(parent, bg=color, padx=20, pady=18)
        c.grid(row=0, column=col, padx=8, pady=8, sticky="nsew")
        tk.Label(c, text=str(value), bg=color, fg="#FFFFFF",
                 font=("Segoe UI", 30, "bold")).pack(anchor="w")
        tk.Label(c, text=label, bg=color, fg="#E0E7FF",
                 font=("Segoe UI", 9)).pack(anchor="w")

    def _lbl(self, parent, text, bold=False, muted=False, bg=None):
        t  = self.t
        bg = bg or t["card_bg"]
        fg = t["fg_muted"] if muted else t["fg"]
        tk.Label(parent, text=text, bg=bg, fg=fg,
                 font=("Segoe UI", 10, "bold" if bold else "normal")).pack(
                 anchor="w", pady=(10, 3))

    def _field(self, parent, label, textvariable=None, show=None, width=None):
        self._lbl(parent, label, bold=True)
        e = _entry(parent, textvariable=textvariable, show=show, width=width)
        e.pack(fill="x" if not width else None, anchor="w", pady=(0, 4))
        return e


# ══════════════════════════════════════════════════════════════════
#  DASHBOARD
# ══════════════════════════════════════════════════════════════════

class DashboardPage(BasePage):
    def _build(self):
        t  = self.t
        st = tm.get_dashboard_stats(self.user["id"])
        self._page_header("🏠", "Dashboard",
                          datetime.now().strftime("%A, %d %B %Y  •  %H:%M"))
        scroll = self._scrollable()

        # Welcome
        tk.Label(scroll, text=f"Welcome back, {self.user['full_name']}! 👋",
                 bg=t["bg"], fg=t["fg"],
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=28, pady=(22, 4))
        tk.Label(scroll, text="Here's your productivity overview.",
                 bg=t["bg"], fg=t["fg_muted"],
                 font=("Segoe UI", 10)).pack(anchor="w", padx=28, pady=(0, 16))

        # Stat cards
        cr = tk.Frame(scroll, bg=t["bg"])
        cr.pack(fill="x", padx=20)
        for i in range(6): cr.columnconfigure(i, weight=1)
        for i, (lbl, val, col) in enumerate([
            ("Total Tasks",  st["total"],       "#2563EB"),
            ("Pending",      st["pending"],     "#D97706"),
            ("In Progress",  st["in_progress"], "#3B82F6"),
            ("On Hold",      st["on_hold"],     "#8B5CF6"),
            ("Completed",    st["completed"],   "#16A34A"),
            ("Overdue",      st["overdue"],     "#DC2626"),
        ]):
            self._stat_card(cr, lbl, val, col, i)

        # Progress bar
        pc = tk.Frame(scroll, bg=t["card_bg"],
                      highlightbackground=t["card_border"], highlightthickness=1)
        pc.pack(fill="x", padx=24, pady=(8, 4))
        pi = tk.Frame(pc, bg=t["card_bg"])
        pi.pack(fill="x", padx=28, pady=18)
        tk.Label(pi, text="Overall Progress",
                 bg=t["card_bg"], fg=t["fg"],
                 font=("Segoe UI", 11, "bold")).pack(anchor="w")
        bar_outer = tk.Frame(pi, bg=t["separator"], height=18)
        bar_outer.pack(fill="x", pady=(8, 4))
        bar_outer.pack_propagate(False)
        if st["progress"] > 0:
            tk.Frame(bar_outer, bg="#16A34A", height=18).place(
                relx=0, rely=0, relwidth=st["progress"]/100, relheight=1)
        tk.Label(pi, text=f"{st['progress']}% complete  "
                          f"({st['completed']} of {st['total']} tasks done)",
                 bg=t["card_bg"], fg=t["fg_muted"],
                 font=("Segoe UI", 9)).pack(anchor="w")

        # Recent tasks
        _section_hdr(scroll, "📌  Recent Tasks", t["bg"]).pack(
            fill="x", padx=28, pady=(20, 8))

        tasks = tm.get_all_tasks(self.user["id"])[:5]
        if not tasks:
            tk.Label(scroll,
                     text="No tasks yet. Click '➕ Add Task' in the sidebar to get started!",
                     bg=t["bg"], fg=t["fg_muted"],
                     font=("Segoe UI", 10)).pack(padx=28, anchor="w")
        else:
            for task in tasks:
                self._mini_row(scroll, task)

        br = tk.Frame(scroll, bg=t["bg"])
        br.pack(anchor="w", padx=28, pady=16)
        styled_button(br, "➕  Add New Task",
                      lambda: self.navigate("add"), "primary").pack(side="left", padx=(0,10))
        styled_button(br, "📋  View All Tasks",
                      lambda: self.navigate("tasks"), "muted").pack(side="left")

    def _mini_row(self, parent, task):
        t    = self.t
        done = task["status"] == "Completed"
        over = tm.is_overdue(task["due_date"], task["status"])
        tod  = tm.is_due_today(task["due_date"], task["status"])

        row = tk.Frame(parent, bg=t["card_bg"],
                       highlightbackground=t["card_border"], highlightthickness=1)
        row.pack(fill="x", padx=24, pady=3)
        inner = tk.Frame(row, bg=t["card_bg"])
        inner.pack(fill="x", padx=16, pady=10)

        dot = t["done_fg"] if done else (t["overdue_fg"] if over else t["accent"])
        tk.Label(inner, text="●", bg=t["card_bg"], fg=dot,
                 font=("Segoe UI", 12)).pack(side="left", padx=(0, 10))

        fg    = t["fg_muted"] if done else t["fg"]
        font  = ("Segoe UI", 10, "overstrike") if done else ("Segoe UI", 10)
        tk.Label(inner, text=task["title"], bg=t["card_bg"], fg=fg,
                 font=font, anchor="w").pack(side="left", fill="x", expand=True)

        pc = {"High": "#DC2626", "Medium": "#D97706", "Low": "#16A34A"}
        tk.Label(inner, text=task["priority"],
                 bg=pc.get(task["priority"], "#999"), fg="#FFF",
                 font=("Segoe UI", 8, "bold"), padx=6, pady=2).pack(side="right", padx=4)

        dfg = t["overdue_fg"] if over else (t["today_fg"] if tod else t["fg_muted"])
        tk.Label(inner, text=format_date(task["due_date"]),
                 bg=t["card_bg"], fg=dfg,
                 font=("Segoe UI", 9)).pack(side="right", padx=10)


# ══════════════════════════════════════════════════════════════════
#  ADD TASK PAGE
# ══════════════════════════════════════════════════════════════════

class AddTaskPage(BasePage):
    def _build(self):
        t = self.t
        self._page_header("➕", "Add New Task", "Fill in the details below")
        scroll = self._scrollable()

        outer = tk.Frame(scroll, bg=t["card_bg"],
                         highlightbackground=t["card_border"], highlightthickness=1)
        outer.pack(fill="x", padx=24, pady=20)
        card = tk.Frame(outer, bg=t["card_bg"])
        card.pack(fill="x", padx=32, pady=24)

        # Title
        self.title_var = tk.StringVar()
        self._field(card, "Task Title  *", textvariable=self.title_var)

        # Description
        self._lbl(card, "Description", bold=True)
        self.desc = _text_widget(card, height=4)
        self.desc.pack(fill="x", pady=(0, 6))

        # Category + Priority side by side
        row2 = tk.Frame(card, bg=t["card_bg"])
        row2.pack(fill="x", pady=(6, 0))
        row2.columnconfigure(0, weight=1)
        row2.columnconfigure(1, weight=1)

        # Category
        cat_fr = tk.Frame(row2, bg=t["card_bg"])
        cat_fr.grid(row=0, column=0, sticky="ew", padx=(0, 12))
        tk.Label(cat_fr, text="Category", bg=t["card_bg"], fg=t["fg"],
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(10, 3))
        self.cat_var = tk.StringVar(value="Personal")
        cat_cb = ttk.Combobox(cat_fr, textvariable=self.cat_var,
                               values=tm.get_user_categories(self.user["id"]),
                               state="normal", font=("Segoe UI", 10))
        cat_cb.pack(fill="x", ipady=4, pady=(0, 4))

        # Priority
        pri_fr = tk.Frame(row2, bg=t["card_bg"])
        pri_fr.grid(row=0, column=1, sticky="ew")
        tk.Label(pri_fr, text="Priority", bg=t["card_bg"], fg=t["fg"],
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(10, 3))
        self.pri_var = tk.StringVar(value="Medium")
        rr = tk.Frame(pri_fr, bg=t["card_bg"])
        rr.pack(anchor="w")
        for p, c in [("High", "#DC2626"), ("Medium", "#D97706"), ("Low", "#16A34A")]:
            tk.Radiobutton(rr, text=p, variable=self.pri_var, value=p,
                           bg=t["card_bg"], fg=c,
                           activebackground=t["card_bg"], selectcolor=t["card_bg"],
                           font=("Segoe UI", 10, "bold")).pack(side="left", padx=(0,14))

        # Due date
        self._lbl(card, "Due Date  (YYYY-MM-DD  e.g. 2025-06-30)", bold=True)
        self.due_var = tk.StringVar()
        due_e = _entry(card, textvariable=self.due_var, width=22)
        due_e.pack(anchor="w", ipady=6, pady=(0, 2))
        tk.Label(card, text="Leave empty if no deadline.",
                 bg=t["card_bg"], fg=t["fg_muted"],
                 font=("Segoe UI", 8)).pack(anchor="w")

        # Message
        self.msg = tk.Label(card, text="", bg=t["card_bg"],
                             font=("Segoe UI", 10), wraplength=500, justify="left")
        self.msg.pack(anchor="w", pady=(16, 0))

        # Buttons
        br = tk.Frame(card, bg=t["card_bg"])
        br.pack(anchor="e", pady=(16, 0))
        styled_button(br, "✕  Clear", self._clear, "muted").pack(side="left", padx=(0,10))
        styled_button(br, "✓  Save Task", self._save, "success").pack(side="left")

    def _save(self):
        t   = self.t
        due = self.due_var.get().strip()
        if due and not validate_date_str(due):
            self.msg.config(fg=t["overdue_fg"],
                text="⚠  Invalid date. Use YYYY-MM-DD format, e.g. 2025-06-15")
            return
        ok, result = tm.add_task(
            self.user["id"],
            self.title_var.get(),
            self.desc.get("1.0", "end").strip(),
            self.cat_var.get().strip() or "Personal",
            self.pri_var.get(), due)
        if ok:
            self.msg.config(fg=t["done_fg"],
                text="✓  Task saved! Add another or go to 📋 All Tasks.")
            self._clear()
        else:
            self.msg.config(fg=t["overdue_fg"], text=f"⚠  {result}")

    def _clear(self):
        self.title_var.set("")
        self.desc.delete("1.0", "end")
        self.cat_var.set("Personal")
        self.pri_var.set("Medium")
        self.due_var.set("")


# ══════════════════════════════════════════════════════════════════
#  ALL TASKS PAGE
# ══════════════════════════════════════════════════════════════════

class TasksPage(BasePage):
    def _build(self):
        t = self.t
        _apply_treeview_style()
        self._page_header("📋", "All Tasks",
                          "Manage, update and track your tasks")

        # ── Toolbar ─────────────────────────────────────────────
        tb = tk.Frame(self.parent, bg=t["card_bg"],
                      highlightbackground=t["card_border"], highlightthickness=1)
        tb.pack(fill="x")
        tbi = tk.Frame(tb, bg=t["card_bg"])
        tbi.pack(fill="x", padx=16, pady=8)

        def combo(vals, default, width=12):
            v  = tk.StringVar(value=default)
            cb = ttk.Combobox(tbi, textvariable=v, values=vals,
                              state="readonly", font=("Segoe UI", 9), width=width)
            cb.pack(side="left", padx=3, ipady=3)
            return v

        tk.Label(tbi, text="Category:", bg=t["card_bg"], fg=t["fg"],
                 font=("Segoe UI", 9)).pack(side="left", padx=(4, 2))
        self.fc = combo(["All"] + tm.get_user_categories(self.user["id"]), "All")
        tk.Label(tbi, text="Status:", bg=t["card_bg"], fg=t["fg"],
                 font=("Segoe UI", 9)).pack(side="left", padx=(8, 2))
        self.fs = combo(["All"] + tm.STATUSES, "All", 12)
        tk.Label(tbi, text="Priority:", bg=t["card_bg"], fg=t["fg"],
                 font=("Segoe UI", 9)).pack(side="left", padx=(8, 2))
        self.fp = combo(["All", "High", "Medium", "Low"], "All", 10)
        tk.Label(tbi, text="Sort:", bg=t["card_bg"], fg=t["fg"],
                 font=("Segoe UI", 9)).pack(side="left", padx=(8, 2))
        self.fsort = combo(["created_at", "due_date", "priority", "title"],
                           "created_at", 12)
        styled_button(tbi, "Apply", self._apply,
                      "primary", padx=10, pady=4, font_size=9).pack(side="left", padx=8)

        # Action buttons (right side)
        act = tk.Frame(tbi, bg=t["card_bg"])
        act.pack(side="right")
        styled_button(act, "➕ Add",    lambda: self.navigate("add"), "success",
                      padx=8, pady=4, font_size=9).pack(side="left", padx=2)
        styled_button(act, "✎ Edit",   self._edit,   "warning",
                      padx=8, pady=4, font_size=9).pack(side="left", padx=2)
        styled_button(act, "🗑 Delete", self._delete, "danger",
                      padx=8, pady=4, font_size=9).pack(side="left", padx=2)
        # STATUS TOGGLE — clearly labelled, updates based on selection
        self.status_btn = styled_button(
            act, "✓ Mark Complete", self._toggle_status, "success",
            padx=8, pady=4, font_size=9)
        self.status_btn.pack(side="left", padx=2)

        # Hint bar
        hint = tk.Frame(self.parent, bg=t["bg"])
        hint.pack(fill="x", padx=16, pady=(5, 1))
        tk.Label(hint,
                 text="💡 Select a row → click action button   |"
                      "  ✓ Mark Complete toggles Pending ↔ Completed"
                      "  |  Double-click to edit",
                 bg=t["bg"], fg=t["fg_muted"],
                 font=("Segoe UI", 8)).pack(anchor="w")

        # ── Treeview ─────────────────────────────────────────────
        cols   = ("ID", "Title", "Category", "Priority", "Due Date", "Status", "Created")
        widths = [44, 280, 96, 76, 96, 96, 108]
        ancs   = ["center", "w", "center", "center", "center", "center", "center"]

        wrap = tk.Frame(self.parent, bg=t["bg"])
        wrap.pack(fill="both", expand=True, padx=16, pady=6)

        self.tree = ttk.Treeview(wrap, columns=cols, show="headings",
                                  style="TF.Treeview", selectmode="browse")
        for col, w, a in zip(cols, widths, ancs):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor=a, minwidth=w)

        vsb = ttk.Scrollbar(wrap, orient="vertical",   command=self.tree.yview)
        hsb = ttk.Scrollbar(wrap, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        hsb.pack(side="bottom", fill="x")
        vsb.pack(side="right",  fill="y")
        self.tree.pack(side="left", fill="both", expand=True)

        # Bindings
        self.tree.bind("<Double-1>",        lambda e: self._edit())
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        # Right-click menu
        self.ctx = tk.Menu(self.parent, tearoff=0)
        self.ctx.add_command(label="✎  Edit",           command=self._edit)
        self.ctx.add_command(label="✓  Mark Complete",  command=self._toggle_status)
        self.ctx.add_command(label="↩  Mark Pending",   command=self._toggle_status)
        self.ctx.add_separator()
        self.ctx.add_command(label="🗑  Delete",         command=self._delete)
        self.tree.bind("<Button-3>", self._show_ctx)

        self._load()

    # ── selection → update button label ─────────────────────────
    def _on_select(self, event=None):
        sel = self.tree.selection()
        if not sel: return
        task = tm.get_task_by_id(int(sel[0]), self.user["id"])
        if task:
            lbl = "↩ Mark Pending" if task["status"] == "Completed" \
                  else "✓ Mark Complete"
            self.status_btn.config(text=lbl)

    def _show_ctx(self, event):
        iid = self.tree.identify_row(event.y)
        if iid:
            self.tree.selection_set(iid)
            self._on_select()
            self.ctx.post(event.x_root, event.y_root)

    # ── data ─────────────────────────────────────────────────────
    def _load(self, tasks=None):
        t = self.t
        for item in self.tree.get_children():
            self.tree.delete(item)
        if tasks is None:
            tasks = tm.get_all_tasks(self.user["id"], sort_by=self.fsort.get())
        for task in tasks:
            over = tm.is_overdue(task["due_date"], task["status"])
            tod  = tm.is_due_today(task["due_date"], task["status"])
            done = task["status"] == "Completed"
            tag  = "done" if done else ("overdue" if over else ("today" if tod else "normal"))
            self.tree.insert("", "end", iid=str(task["id"]), tags=(tag,),
                values=(task["id"], task["title"], task["category"],
                        task["priority"], format_date(task["due_date"]),
                        task["status"], task["created_at"][:10]))
        self.tree.tag_configure("overdue", foreground=t["overdue_fg"])
        self.tree.tag_configure("today",   foreground=t["today_fg"])
        self.tree.tag_configure("done",    foreground=t["done_fg"])
        self.tree.tag_configure("normal",  foreground=t["fg"])

    def _apply(self):
        tasks = tm.filter_tasks(self.user["id"], category=self.fc.get(),
                                status=self.fs.get(), priority=self.fp.get())
        sort  = self.fsort.get()
        if sort == "priority":
            order = {"High": 0, "Medium": 1, "Low": 2}
            tasks.sort(key=lambda x: order.get(x["priority"], 3))
        elif sort == "due_date":
            tasks.sort(key=lambda x: x["due_date"] or "9999")
        elif sort == "title":
            tasks.sort(key=lambda x: x["title"].lower())
        self._load(tasks)

    def _sel_id(self):
        sel = self.tree.selection()
        if not sel:
            show_message("No Selection",
                         "Please click on a task row to select it first.",
                         "warning", self.parent)
            return None
        return int(sel[0])

    def _edit(self):
        tid = self._sel_id()
        if tid is None: return
        task = tm.get_task_by_id(tid, self.user["id"])
        if task:
            EditTaskWindow(self.parent, task, self.user, self._load)

    def _delete(self):
        tid = self._sel_id()
        if tid is None: return
        if messagebox.askyesno("Delete Task",
                               "Permanently delete this task?\nThis cannot be undone.",
                               parent=self.parent):
            ok, msg = tm.delete_task(tid, self.user["id"])
            if ok:
                self._load()
                self.status_btn.config(text="✓ Mark Complete")
            else:
                show_message("Error", msg, "error", self.parent)

    def _toggle_status(self):
        tid = self._sel_id()
        if tid is None: return
        task = tm.get_task_by_id(tid, self.user["id"])
        if not task: return
        if task["status"] == "Completed":
            tm.mark_task_pending(tid, self.user["id"])
            show_message("Updated",
                         f"↩  '{task['title']}'\nSet back to Pending.",
                         parent=self.parent)
        else:
            tm.mark_task_completed(tid, self.user["id"])
            show_message("Updated",
                         f"✓  '{task['title']}'\nMarked as Completed!",
                         parent=self.parent)
        self._load()
        self.status_btn.config(text="✓ Mark Complete")


# ══════════════════════════════════════════════════════════════════
#  EDIT TASK POPUP — includes Status toggle
# ══════════════════════════════════════════════════════════════════

class EditTaskWindow:
    def __init__(self, parent, task, user, on_save):
        self.task    = task
        self.user    = user
        self.on_save = on_save
        t = get_theme()

        win = tk.Toplevel(parent)
        win.title("Edit Task")
        win.resizable(False, False)
        win.config(bg=t["card_bg"])
        center_window(win, 550, 560)
        win.grab_set()
        win.focus()

        # Header
        hdr = tk.Frame(win, bg=t["header_bg"], height=56)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text="✎  Edit Task",
                 bg=t["header_bg"], fg="#FFFFFF",
                 font=("Segoe UI", 14, "bold")).pack(side="left", padx=24, pady=14)

        form = tk.Frame(win, bg=t["card_bg"])
        form.pack(fill="x", padx=28, pady=16)

        def lbl(text):
            tk.Label(form, text=text, bg=t["card_bg"], fg=t["fg"],
                     font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(10, 3))

        # Title
        lbl("Task Title  *")
        self.title_var = tk.StringVar(value=task["title"])
        _entry(form, textvariable=self.title_var).pack(fill="x", ipady=6, pady=(0,2))

        # Description
        lbl("Description")
        self.desc = _text_widget(form, height=3)
        self.desc.insert("1.0", task["description"] or "")
        self.desc.pack(fill="x", pady=(0,2))

        # Category + Priority row
        row = tk.Frame(form, bg=t["card_bg"])
        row.pack(fill="x", pady=(6,0))

        cf = tk.Frame(row, bg=t["card_bg"])
        cf.pack(side="left", fill="x", expand=True, padx=(0,12))
        tk.Label(cf, text="Category", bg=t["card_bg"], fg=t["fg"],
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0,3))
        self.cat_var = tk.StringVar(value=task["category"])
        ttk.Combobox(cf, textvariable=self.cat_var,
                     values=tm.get_user_categories(user["id"]),
                     font=("Segoe UI", 10), state="normal").pack(fill="x", ipady=4)

        pf = tk.Frame(row, bg=t["card_bg"])
        pf.pack(side="left", fill="x", expand=True)
        tk.Label(pf, text="Priority", bg=t["card_bg"], fg=t["fg"],
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0,3))
        self.pri_var = tk.StringVar(value=task["priority"])
        rb_row = tk.Frame(pf, bg=t["card_bg"])
        rb_row.pack(anchor="w")
        for p, c in [("High","#DC2626"),("Medium","#D97706"),("Low","#16A34A")]:
            tk.Radiobutton(rb_row, text=p, variable=self.pri_var, value=p,
                           bg=t["card_bg"], fg=c,
                           activebackground=t["card_bg"], selectcolor=t["card_bg"],
                           font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0,10))

        # Due date
        lbl("Due Date  (YYYY-MM-DD)")
        self.due_var = tk.StringVar(value=task["due_date"] or "")
        _entry(form, textvariable=self.due_var, width=20).pack(anchor="w", ipady=6, pady=(0,2))

        # ── STATUS ── (this was missing before!)
        lbl("Status")
        self.status_var = tk.StringVar(value=task["status"])
        sr = tk.Frame(form, bg=t["card_bg"])
        sr.pack(anchor="w")
        status_colors = {
            "Pending": "#D97706",      # Orange
            "In Progress": "#3B82F6",  # Blue
            "On Hold": "#8B5CF6",      # Purple
            "Completed": "#16A34A"     # Green
        }
        for st_val in tm.STATUSES:
            st_col = status_colors.get(st_val, "#6B7280")
            tk.Radiobutton(sr, text=st_val, variable=self.status_var, value=st_val,
                           bg=t["card_bg"], fg=st_col,
                           activebackground=t["card_bg"], selectcolor=t["card_bg"],
                           font=("Segoe UI", 10, "bold")).pack(side="left", padx=(0,12))

        # Message
        self.msg = tk.Label(form, text="", bg=t["card_bg"],
                             font=("Segoe UI", 9), wraplength=460, justify="left")
        self.msg.pack(anchor="w", pady=(10,0))

        # Buttons
        bf = tk.Frame(win, bg=t["card_bg"])
        bf.pack(pady=(4, 18))
        styled_button(bf, "✕  Cancel",       win.destroy,           "muted").pack(side="left", padx=8)
        styled_button(bf, "✓  Save Changes",  lambda: self._save(win),"success").pack(side="left", padx=8)

    def _save(self, win):
        t   = get_theme()
        due = self.due_var.get().strip()
        if due and not validate_date_str(due):
            self.msg.config(fg=t["overdue_fg"],
                            text="⚠  Invalid date. Use YYYY-MM-DD")
            return

        ok, msg = tm.update_task(
            self.task["id"], self.user["id"],
            self.title_var.get(),
            self.desc.get("1.0","end").strip(),
            self.cat_var.get(), self.pri_var.get(), due)

        if not ok:
            self.msg.config(fg=t["overdue_fg"], text=f"⚠  {msg}")
            return

        # Apply status if changed
        new_st = self.status_var.get()
        if new_st != self.task["status"]:
            tm.update_task_status(self.task["id"], self.user["id"], new_st)

        self.on_save()
        win.destroy()


# ══════════════════════════════════════════════════════════════════
#  SEARCH PAGE
# ══════════════════════════════════════════════════════════════════

class SearchPage(BasePage):
    def _build(self):
        t = self.t
        _apply_treeview_style()
        self._page_header("🔍", "Search Tasks", "Find tasks by keyword")

        sb = tk.Frame(self.parent, bg=t["card_bg"],
                      highlightbackground=t["card_border"], highlightthickness=1)
        sb.pack(fill="x")
        sbi = tk.Frame(sb, bg=t["card_bg"])
        sbi.pack(fill="x", padx=24, pady=14)

        tk.Label(sbi, text="🔍", bg=t["card_bg"], fg=t["fg"],
                 font=("Segoe UI", 14)).pack(side="left", padx=(0,8))
        self.sv = tk.StringVar()
        e = _entry(sbi, textvariable=self.sv)
        e.pack(side="left", fill="x", expand=True, ipady=7, padx=(0,10))
        e.focus()
        e.bind("<Return>", lambda ev: self._search())
        styled_button(sbi, "Search",   self._search, "primary", padx=16, pady=6).pack(side="left", padx=(0,6))
        styled_button(sbi, "Show All",
                      lambda: self._load(tm.get_all_tasks(self.user["id"])),
                      "muted", padx=12, pady=6).pack(side="left")

        self.count_lbl = tk.Label(self.parent, text="",
                                   bg=t["bg"], fg=t["fg_muted"],
                                   font=("Segoe UI", 9))
        self.count_lbl.pack(anchor="w", padx=24, pady=(6,2))

        cols = ("ID","Title","Category","Priority","Due Date","Status")
        wrap = tk.Frame(self.parent, bg=t["bg"])
        wrap.pack(fill="both", expand=True, padx=16, pady=4)
        self.tree = ttk.Treeview(wrap, columns=cols, show="headings",
                                  style="TF.Treeview", selectmode="browse")
        for col, w in zip(cols, [44,320,96,76,96,90]):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="w" if col=="Title" else "center")
        vsb = ttk.Scrollbar(wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)
        self._load(tm.get_all_tasks(self.user["id"]))

    def _search(self):
        kw = self.sv.get().strip()
        self._load(tm.search_tasks(self.user["id"], kw) if kw
                   else tm.get_all_tasks(self.user["id"]))

    def _load(self, tasks):
        t = self.t
        for item in self.tree.get_children(): self.tree.delete(item)
        for task in tasks:
            over = tm.is_overdue(task["due_date"], task["status"])
            done = task["status"] == "Completed"
            tag  = "done" if done else ("overdue" if over else "normal")
            self.tree.insert("", "end", iid=str(task["id"]), tags=(tag,),
                values=(task["id"], task["title"], task["category"],
                        task["priority"], format_date(task["due_date"]), task["status"]))
        self.tree.tag_configure("overdue", foreground=t["overdue_fg"])
        self.tree.tag_configure("done",    foreground=t["done_fg"])
        self.tree.tag_configure("normal",  foreground=t["fg"])
        self.count_lbl.config(text=f"{len(tasks)} task{'s' if len(tasks)!=1 else ''} found")


# ══════════════════════════════════════════════════════════════════
#  REPORTS PAGE
# ══════════════════════════════════════════════════════════════════

class ReportsPage(BasePage):
    def _build(self):
        t  = self.t
        st = tm.get_dashboard_stats(self.user["id"])
        self._page_header("📊", "Reports & Export", "Summary and data export")
        scroll = self._scrollable()

        _section_hdr(scroll, "📋  Summary Report", t["bg"]).pack(
            fill="x", padx=28, pady=(20,8))
        card = self._card(scroll)
        for lbl, val, col in [
            ("Total Tasks",  str(st["total"]),        t["accent"]),
            ("Pending",      str(st["pending"]),      "#D97706"),
            ("In Progress",  str(st["in_progress"]),  "#3B82F6"),
            ("On Hold",      str(st["on_hold"]),      "#8B5CF6"),
            ("Completed",    str(st["completed"]),    t["done_fg"]),
            ("Overdue",      str(st["overdue"]),      t["overdue_fg"]),
            ("Due Today",    str(st["due_today"]),    "#7C3AED"),
            ("Progress",     f"{st['progress']}%",   t["accent"]),
        ]:
            r = tk.Frame(card, bg=t["card_bg"])
            r.pack(fill="x", pady=3)
            tk.Label(r, text=lbl, bg=t["card_bg"], fg=t["fg_muted"],
                     font=("Segoe UI", 10), width=20, anchor="w").pack(side="left")
            tk.Label(r, text=val, bg=t["card_bg"], fg=col,
                     font=("Segoe UI", 11, "bold")).pack(side="left")

        if st["total"] > 0:
            _section_hdr(scroll, "📊  Visual Overview", t["bg"]).pack(
                fill="x", padx=28, pady=(16,8))
            cc = self._card(scroll, padx=24, pady=20)
            canvas = tk.Canvas(cc, bg=t["card_bg"], height=200, highlightthickness=0)
            canvas.pack(fill="x")
            cc.update_idletasks()
            cw = canvas.winfo_width() or 560
            bars = [("Pending",st["pending"],"#D97706"),
                    ("In Progress",st["in_progress"],"#3B82F6"),
                    ("On Hold",st["on_hold"],"#8B5CF6"),
                    ("Completed",st["completed"],"#16A34A")]
            n, bar_w = len(bars), min(80, (cw-80)//len(bars)-20)
            gap, max_val, max_h, base_y = (cw-bar_w*n)//(n+1), max(b[1] for b in bars) or 1, 130, 170
            for i,(lbl,val,col) in enumerate(bars):
                x = gap + i*(bar_w+gap)
                bh = max(4, int((val/max_val)*max_h))
                canvas.create_rectangle(x, base_y-bh, x+bar_w, base_y, fill=col, outline="")
                canvas.create_text(x+bar_w//2, base_y-bh-12, text=str(val),
                                   fill=t["fg"], font=("Segoe UI",10,"bold"))
                canvas.create_text(x+bar_w//2, base_y+14, text=lbl,
                                   fill=t["fg_muted"], font=("Segoe UI",9))

        _section_hdr(scroll, "💾  Export Data", t["bg"]).pack(
            fill="x", padx=28, pady=(16,8))
        ec = self._card(scroll)
        tk.Label(ec, text="Export your task list to a file for records or sharing.",
                 bg=t["card_bg"], fg=t["fg_muted"],
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(0,14))
        br = tk.Frame(ec, bg=t["card_bg"])
        br.pack(anchor="w")
        styled_button(br,"📄  Export to TXT",self._exp_txt,"primary").pack(side="left",padx=(0,10))
        styled_button(br,"📊  Export to CSV",self._exp_csv,"success").pack(side="left")
        self.exp_msg = tk.Label(ec, text="", bg=t["card_bg"], font=("Segoe UI",9))
        self.exp_msg.pack(anchor="w", pady=(10,0))

    def _exp_txt(self):
        fp = filedialog.asksaveasfilename(defaultextension=".txt",
            filetypes=[("Text","*.txt")], initialfile="tasks_export.txt")
        if fp:
            ok, msg = tm.export_tasks_to_txt(self.user["id"], fp)
            self.exp_msg.config(fg=get_theme()["done_fg" if ok else "overdue_fg"], text=msg)

    def _exp_csv(self):
        fp = filedialog.asksaveasfilename(defaultextension=".csv",
            filetypes=[("CSV","*.csv")], initialfile="tasks_export.csv")
        if fp:
            ok, msg = tm.export_tasks_to_csv(self.user["id"], fp)
            self.exp_msg.config(fg=get_theme()["done_fg" if ok else "overdue_fg"], text=msg)


# ══════════════════════════════════════════════════════════════════
#  SETTINGS PAGE
# ══════════════════════════════════════════════════════════════════

class SettingsPage(BasePage):
    def _build(self):
        t = self.t
        self._page_header("⚙️", "Settings", "Customise your experience")
        scroll = self._scrollable()

        _section_hdr(scroll,"🎨  Appearance",t["bg"]).pack(fill="x",padx=28,pady=(20,8))
        c1 = self._card(scroll)
        tk.Label(c1,text="Switch between Light Mode and Dark Mode.",
                 bg=t["card_bg"],fg=t["fg_muted"],font=("Segoe UI",10)).pack(anchor="w",pady=(0,12))
        br=tk.Frame(c1,bg=t["card_bg"]); br.pack(anchor="w")
        styled_button(br,"☀  Light Mode",lambda:self._theme("light"),"primary").pack(side="left",padx=(0,10))
        styled_button(br,"🌙  Dark Mode", lambda:self._theme("dark"), "muted").pack(side="left")
        self.theme_msg=tk.Label(c1,text="",bg=t["card_bg"],font=("Segoe UI",9))
        self.theme_msg.pack(anchor="w",pady=(10,0))

        _section_hdr(scroll,"🔒  Change Password",t["bg"]).pack(fill="x",padx=28,pady=(16,8))
        c2 = self._card(scroll)
        def pf(label):
            tk.Label(c2,text=label,bg=t["card_bg"],fg=t["fg"],
                     font=("Segoe UI",10,"bold")).pack(anchor="w",pady=(8,3))
            e=_entry(c2,show="●",width=32); e.pack(anchor="w",ipady=6,pady=(0,2)); return e
        self.old_pwd  = pf("Current Password")
        self.new_pwd  = pf("New Password  (min 4 chars)")
        self.conf_pwd = pf("Confirm New Password")
        self.pwd_msg  = tk.Label(c2,text="",bg=t["card_bg"],font=("Segoe UI",9))
        self.pwd_msg.pack(anchor="w",pady=(8,0))
        styled_button(c2,"Change Password",self._chg_pwd,"primary",pady=6).pack(anchor="w",pady=(12,0))

        _section_hdr(scroll,"⚠  Danger Zone",t["bg"]).pack(fill="x",padx=28,pady=(16,8))
        c3 = self._card(scroll)
        tk.Label(c3,text="Reset All Tasks",bg=t["card_bg"],fg=t["fg"],
                 font=("Segoe UI",11,"bold")).pack(anchor="w")
        tk.Label(c3,text="Permanently deletes ALL your tasks. Cannot be undone.",
                 bg=t["card_bg"],fg=t["fg_muted"],
                 font=("Segoe UI",9),wraplength=520,justify="left").pack(anchor="w",pady=(4,12))
        styled_button(c3,"🗑  Reset All Tasks",self._reset,"danger").pack(anchor="w")
        self.reset_msg=tk.Label(c3,text="",bg=t["card_bg"],font=("Segoe UI",9))
        self.reset_msg.pack(anchor="w",pady=(8,0))

    def _theme(self,name):
        set_theme(name)
        self.theme_msg.config(fg=get_theme()["done_fg"],
            text=f"✓  Theme set to {name.title()}. Restart the app to fully apply.")

    def _chg_pwd(self):
        t=get_theme()
        if self.new_pwd.get()!=self.conf_pwd.get():
            self.pwd_msg.config(fg=t["overdue_fg"],text="⚠  New passwords do not match."); return
        ok,msg=auth.change_password(self.user["id"],self.old_pwd.get(),self.new_pwd.get())
        self.pwd_msg.config(fg=t["done_fg" if ok else "overdue_fg"],text=("✓  " if ok else "⚠  ")+msg)
        if ok:
            for e in (self.old_pwd,self.new_pwd,self.conf_pwd): e.delete(0,"end")

    def _reset(self):
        t=get_theme()
        if messagebox.askyesno("⚠  Reset All Tasks",
            "Are you ABSOLUTELY sure?\n\nThis deletes ALL tasks permanently!\nCannot be undone.",
            parent=self.parent):
            from database import reset_user_tasks
            reset_user_tasks(self.user["id"])
            self.reset_msg.config(fg=t["done_fg"],text="✓  All tasks deleted successfully.")
