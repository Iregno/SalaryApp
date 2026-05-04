import tkinter as tk
from tkinter import ttk, messagebox, font, scrolledtext
import json
import os
import hashlib
from datetime import datetime, date
import calendar

# ─────────────────────────────────────────────
#  DATA STORE  (flat-file JSON, no DB needed)
# ─────────────────────────────────────────────
DATA_FILE = "salary_data.json"

DEFAULT_DATA = {
    "users": {
        "admin": {
            "password": hashlib.sha256("admin123".encode()).hexdigest(),
            "role": "admin",
            "name": "Admin User"
        },
        "john": {
            "password": hashlib.sha256("john123".encode()).hexdigest(),
            "role": "employee",
            "name": "John Mwangi"
        },
        "sarah": {
            "password": hashlib.sha256("sarah123".encode()).hexdigest(),
            "role": "employee",
            "name": "Sarah Kamau"
        }
    },
    "employees": {
        "john": {
            "name": "John Mwangi",
            "department": "Engineering",
            "position": "Software Engineer",
            "basic_salary": 85000,
            "housing_allowance": 15000,
            "transport_allowance": 5000,
            "advances": [],
            "salary_history": []
        },
        "sarah": {
            "name": "Sarah Kamau",
            "department": "Marketing",
            "position": "Marketing Manager",
            "basic_salary": 95000,
            "housing_allowance": 20000,
            "transport_allowance": 8000,
            "advances": [],
            "salary_history": []
        }
    }
}

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    else:
        save_data(DEFAULT_DATA)
        return DEFAULT_DATA

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

# ─────────────────────────────────────────────
#  COLOUR PALETTE & STYLE
# ─────────────────────────────────────────────
C = {
    "bg":         "#ffffff",   # white background
    "surface":    "#f9f7f4",   # off-white card surface
    "surface2":   "#faf8f5",   # slightly off-white surface
    "border":     "#e8dcc8",   # subtle gold border
    "primary":    "#d4af37",   # vibrant gold
    "primary_d":  "#b8931f",   # deeper gold
    "accent":     "#f0e6d2",   # pale gold
    "accent2":    "#daa520",   # goldenrod
    "text":       "#2c2c2c",   # dark text for readability
    "text_dim":   "#8b7355",   # muted brown text
    "danger":     "#e74c3c",   # red for deductions
    "warn":       "#f39c12",   # amber warning
    "white":      "#ffffff",
}

# ─────────────────────────────────────────────
#  SALARY CALCULATOR LOGIC
# ─────────────────────────────────────────────
def calculate_paye(gross):
    """Kenya PAYE tax bands (monthly)."""
    bands = [
        (24000,  0.10),
        (8333,   0.25),
        (467667, 0.30),
    ]
    tax = 0
    for band, rate in bands:
        if gross <= 0:
            break
        taxable = min(gross, band)
        tax += taxable * rate
        gross -= taxable
    personal_relief = 2400
    return max(0, tax - personal_relief)

def calculate_nhif(basic):
    """Kenya NHIF deduction table."""
    if basic < 6000:   return 150
    elif basic < 8000:  return 300
    elif basic < 12000: return 400
    elif basic < 15000: return 500
    elif basic < 20000: return 600
    elif basic < 25000: return 750
    elif basic < 30000: return 850
    elif basic < 35000: return 900
    elif basic < 40000: return 950
    elif basic < 45000: return 1000
    elif basic < 50000: return 1100
    elif basic < 60000: return 1200
    elif basic < 70000: return 1300
    elif basic < 80000: return 1400
    elif basic < 90000: return 1500
    elif basic < 100000:return 1600
    else:               return 1700

def calculate_nssf(basic):
    """Kenya NSSF Tier I + Tier II (simplified)."""
    tier1 = min(basic, 7000) * 0.06
    tier2 = min(max(basic - 7000, 0), 36000) * 0.06
    return round(tier1 + tier2, 2)

def calculate_salary(employee):
    basic = employee["basic_salary"]
    housing = employee.get("housing_allowance", 0)
    transport = employee.get("transport_allowance", 0)
    gross = basic + housing + transport

    paye  = calculate_paye(gross)
    nhif  = calculate_nhif(basic)
    nssf  = calculate_nssf(basic)

    # Pending advance deductions
    pending_advances = sum(
        a["amount"] for a in employee.get("advances", [])
        if a["status"] == "pending"
    )

    total_deductions = paye + nhif + nssf + pending_advances
    net_salary = gross - total_deductions

    return {
        "basic": basic,
        "housing": housing,
        "transport": transport,
        "gross": gross,
        "paye": round(paye, 2),
        "nhif": nhif,
        "nssf": nssf,
        "advance_deduction": pending_advances,
        "total_deductions": round(total_deductions, 2),
        "net_salary": round(net_salary, 2),
    }

# ─────────────────────────────────────────────
#  CUSTOM WIDGETS
# ─────────────────────────────────────────────
class RoundedFrame(tk.Canvas):
    """A canvas that paints a rounded-rectangle background."""
    def __init__(self, parent, radius=16, bg=C["surface"], border=C["border"], **kw):
        super().__init__(parent, bg=C["bg"], highlightthickness=0, **kw)
        self._radius = radius
        self._bg = bg
        self._border = border
        self.bind("<Configure>", self._redraw)

    def _redraw(self, event=None):
        self.delete("bg")
        w, h = self.winfo_width(), self.winfo_height()
        r = self._radius
        self.create_rounded_rect(2, 2, w-2, h-2, r, fill=self._bg,
                                  outline=self._border, tags="bg")

    def create_rounded_rect(self, x1, y1, x2, y2, r, **kw):
        points = [
            x1+r, y1, x2-r, y1,
            x2, y1, x2, y1+r,
            x2, y2-r, x2, y2,
            x2-r, y2, x1+r, y2,
            x1, y2, x1, y2-r,
            x1, y1+r, x1, y1,
        ]
        return self.create_polygon(points, smooth=True, **kw)


def styled_btn(parent, text, command, color=C["primary"], width=18, pady=10):
    btn = tk.Button(
        parent, text=text, command=command,
        bg=color, fg=C["bg"],
        font=("Georgia", 10, "bold"),
        relief="flat", bd=0,
        padx=16, pady=pady,
        width=width,
        cursor="hand2",
        activebackground=C["primary_d"],
        activeforeground=C["white"]
    )
    return btn

def label(parent, text, size=10, color=C["text"], bold=False, anchor="w"):
    weight = "bold" if bold else "normal"
    return tk.Label(parent, text=text,
                    bg=C["surface"], fg=color,
                    font=("Georgia", size, weight),
                    anchor=anchor)

def entry_field(parent, width=28, show=None):
    e = tk.Entry(parent, width=width,
                 bg=C["surface2"], fg=C["text"],
                 insertbackground=C["primary"],
                 relief="flat", bd=0,
                 font=("Courier", 11),
                 highlightthickness=1,
                 highlightcolor=C["primary"],
                 highlightbackground=C["border"],
                 show=show)
    return e


# ─────────────────────────────────────────────
#  MAIN APPLICATION
# ─────────────────────────────────────────────
class SalaryApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PayLeaf · Salary Management")
        self.geometry("1100x700")
        self.minsize(900, 600)
        self.configure(bg=C["bg"])
        self.resizable(True, True)

        self.data = load_data()
        self.current_user = None
        self.current_role = None
        self.page_history = []  # Navigation history stack
        self.current_page = None
        self.page_data = {}  # Store context data for pages

        self._show_login()

    # ── helpers ──────────────────────────────
    def _clear(self):
        for w in self.winfo_children():
            w.destroy()

    def _go_to(self, page_func, clear_history=False, **kwargs):
        """Navigate to a page with optional history tracking."""
        if clear_history:
            self.page_history = []
        else:
            if self.current_page:
                self.page_history.append(self.current_page)
        self.current_page = page_func
        self.page_data = kwargs
        page_func(**kwargs)

    def _go_back(self):
        """Go back to previous page."""
        if self.page_history:
            prev_page = self.page_history.pop()
            self.current_page = prev_page
            prev_page()
        else:
            messagebox.showinfo("Info", "No previous page to go back to.")

    def _header_bar(self, title="PayLeaf", show_back=False):
        """Enhanced header with navigation."""
        bar = tk.Frame(self, bg=C["surface2"], height=56)
        bar.pack(fill="x", side="top")
        bar.pack_propagate(False)

        # Back button
        if show_back:
            back_btn = tk.Button(bar, text="← Back", command=self._go_back,
                                bg=C["surface2"], fg=C["primary"], font=("Georgia", 9, "bold"),
                                relief="flat", bd=0, padx=12, pady=4, cursor="hand2")
            back_btn.pack(side="left", padx=8)

        tk.Label(bar, text="🌿 PayLeaf", bg=C["surface2"],
                 fg=C["primary"], font=("Georgia", 15, "bold")).pack(side="left", padx=24)

        tk.Label(bar, text=title, bg=C["surface2"],
                 fg=C["text_dim"], font=("Georgia", 11)).pack(side="left")

        if self.current_user:
            tk.Label(bar, text=f"● {self.current_user.upper()}",
                     bg=C["surface2"], fg=C["accent2"],
                     font=("Courier", 9, "bold")).pack(side="right", padx=10)
            settings_btn = tk.Button(bar, text="⚙ Settings", command=self._show_settings,
                                    bg=C["surface2"], fg=C["text"], font=("Georgia", 9),
                                    relief="flat", bd=0, padx=8, pady=4, cursor="hand2")
            settings_btn.pack(side="right", padx=4)
            styled_btn(bar, "Logout", self._show_login, color=C["surface"], width=8, pady=6).pack(side="right", padx=4)

    # ── LOGIN ─────────────────────────────────
    def _show_login(self):
        self._clear()
        self.geometry("460x640")

        bg = tk.Frame(self, bg=C["bg"])
        bg.pack(fill="both", expand=True)

        # decorative top strip
        strip = tk.Frame(bg, bg=C["primary"], height=5)
        strip.pack(fill="x")

        card = tk.Frame(bg, bg=C["surface"], bd=0)
        card.place(relx=0.5, rely=0.5, anchor="center", width=360, height=500)

        tk.Label(card, text="🌿", bg=C["surface"],
                 font=("", 36)).pack(pady=(32, 0))
        tk.Label(card, text="PayLeaf", bg=C["surface"], fg=C["primary"],
                 font=("Georgia", 22, "bold")).pack()
        tk.Label(card, text="Salary Management System", bg=C["surface"],
                 fg=C["text_dim"], font=("Georgia", 9)).pack(pady=(0, 28))

        # username
        tk.Label(card, text="Username", bg=C["surface"], fg=C["text_dim"],
                 font=("Georgia", 9), anchor="w").pack(fill="x", padx=36)
        self._login_user = entry_field(card, width=30)
        self._login_user.pack(pady=(4, 14), padx=36, fill="x")

        # password
        tk.Label(card, text="Password", bg=C["surface"], fg=C["text_dim"],
                 font=("Georgia", 9), anchor="w").pack(fill="x", padx=36)
        self._login_pass = entry_field(card, width=30, show="●")
        self._login_pass.pack(pady=(4, 24), padx=36, fill="x")

        styled_btn(card, "Sign In →", self._do_login, width=28, pady=12).pack(padx=36, fill="x")

        # Sign-up option
        signup_frame = tk.Frame(card, bg=C["surface"])
        signup_frame.pack(pady=12, padx=36, fill="x")
        
        signup_text = tk.Label(signup_frame, text="New user?  ", bg=C["surface"], fg=C["text"],
                               font=("Georgia", 9)).pack(side="left")
        signup_btn = tk.Button(signup_frame, text="Create an account", command=self._show_signup,
                               bg=C["surface"], fg=C["primary"], font=("Georgia", 9, "bold"),
                               relief="flat", bd=0, cursor="hand2", 
                               activebackground=C["surface"], activeforeground=C["primary_d"])
        signup_btn.pack(side="left")

        tk.Label(card, text="demo: admin/admin123  |  john/john123",
                 bg=C["surface"], fg=C["border"],
                 font=("Courier", 7)).pack(pady=(14, 0))

        self._login_pass.bind("<Return>", lambda e: self._do_login())

    def _show_signup(self):
        """Show sign-up window for new users."""
        self._clear()
        self.geometry("460x640")

        bg = tk.Frame(self, bg=C["bg"])
        bg.pack(fill="both", expand=True)

        # decorative top strip
        strip = tk.Frame(bg, bg=C["primary"], height=5)
        strip.pack(fill="x")

        card = tk.Frame(bg, bg=C["surface"], bd=0)
        card.place(relx=0.5, rely=0.5, anchor="center", width=360, height=500)

        tk.Label(card, text="🌿", bg=C["surface"],
                 font=("", 36)).pack(pady=(32, 0))
        tk.Label(card, text="Create Account", bg=C["surface"], fg=C["primary"],
                 font=("Georgia", 20, "bold")).pack()
        tk.Label(card, text="Join PayLeaf", bg=C["surface"],
                 fg=C["text_dim"], font=("Georgia", 9)).pack(pady=(0, 20))

        # username
        tk.Label(card, text="Full Name", bg=C["surface"], fg=C["text_dim"],
                 font=("Georgia", 9), anchor="w").pack(fill="x", padx=36)
        self._signup_name = entry_field(card, width=30)
        self._signup_name.pack(pady=(4, 10), padx=36, fill="x")

        # username
        tk.Label(card, text="Username", bg=C["surface"], fg=C["text_dim"],
                 font=("Georgia", 9), anchor="w").pack(fill="x", padx=36)
        self._signup_user = entry_field(card, width=30)
        self._signup_user.pack(pady=(4, 10), padx=36, fill="x")

        # password
        tk.Label(card, text="Password", bg=C["surface"], fg=C["text_dim"],
                 font=("Georgia", 9), anchor="w").pack(fill="x", padx=36)
        self._signup_pass = entry_field(card, width=30, show="●")
        self._signup_pass.pack(pady=(4, 10), padx=36, fill="x")

        # confirm password
        tk.Label(card, text="Confirm Password", bg=C["surface"], fg=C["text_dim"],
                 font=("Georgia", 9), anchor="w").pack(fill="x", padx=36)
        self._signup_pass_confirm = entry_field(card, width=30, show="●")
        self._signup_pass_confirm.pack(pady=(4, 20), padx=36, fill="x")

        styled_btn(card, "Create Account", self._do_signup, width=28, pady=12).pack(padx=36, fill="x")

        # Back to login
        back_frame = tk.Frame(card, bg=C["surface"])
        back_frame.pack(pady=12, padx=36, fill="x")
        
        back_btn = tk.Button(back_frame, text="← Back to Login", command=self._show_login,
                             bg=C["surface"], fg=C["text_dim"], font=("Georgia", 9),
                             relief="flat", bd=0, cursor="hand2",
                             activebackground=C["surface"], activeforeground=C["text"])
        back_btn.pack(side="left")

    def _do_signup(self):
        """Register a new user account."""
        name = self._signup_name.get().strip()
        user = self._signup_user.get().strip().lower()
        pwd = self._signup_pass.get().strip()
        pwd_confirm = self._signup_pass_confirm.get().strip()

        if not name or not user or not pwd:
            messagebox.showerror("Sign-up Failed", "All fields are required.")
            return

        if pwd != pwd_confirm:
            messagebox.showerror("Sign-up Failed", "Passwords do not match.")
            return

        if len(pwd) < 6:
            messagebox.showerror("Sign-up Failed", "Password must be at least 6 characters.")
            return

        users = self.data["users"]
        if user in users:
            messagebox.showerror("Sign-up Failed", "Username already exists. Please choose another.")
            return

        # Add new user (as employee by default)
        users[user] = {
            "password": hashlib.sha256(pwd.encode()).hexdigest(),
            "role": "employee",
            "name": name
        }
        self.data["employees"][user] = {
            "name": name,
            "department": "To be assigned",
            "position": "New Employee",
            "basic_salary": 0,
            "housing_allowance": 0,
            "transport_allowance": 0,
            "advances": [],
            "salary_history": []
        }
        save_data(self.data)
        messagebox.showinfo("Success", f"Account created! Welcome, {name}. You can now log in.")
        self._show_login()


    def _do_login(self):
        u = self._login_user.get().strip().lower()
        p = self._login_pass.get().strip()
        users = self.data["users"]

        if u in users and users[u]["password"] == hashlib.sha256(p.encode()).hexdigest():
            self.current_user = u
            self.current_role = users[u]["role"]
            self.geometry("1100x700")
            self._go_to(self._show_dashboard, clear_history=True)
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.")

    # ── DASHBOARD ─────────────────────────────
    def _show_dashboard(self):
        self._clear()
        self._header_bar("Dashboard", show_back=False)

        body = tk.Frame(self, bg=C["bg"])
        body.pack(fill="both", expand=True, padx=24, pady=16)

        # ── sidebar ──
        sidebar = tk.Frame(body, bg=C["surface"], width=200)
        sidebar.pack(side="left", fill="y", padx=(0, 16))
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="MENU", bg=C["surface"], fg=C["text_dim"],
                 font=("Courier", 8, "bold")).pack(pady=(24, 8), padx=16, anchor="w")

        nav_items = [
            ("🏠  Dashboard",   lambda: self._go_to(self._show_dashboard, clear_history=True)),
            ("💰  Salary Calc", lambda: self._go_to(self._show_salary_calc)),
            ("💳  Advances",    lambda: self._go_to(self._show_advances)),
            ("📋  History",     lambda: self._go_to(self._show_history)),
        ]
        if self.current_role == "admin":
            nav_items += [
                ("👥  Employees",   lambda: self._go_to(self._show_employees)),
                ("➕  Add Employee", lambda: self._go_to(self._show_add_employee)),
                ("📊  Payroll",     lambda: self._go_to(self._show_payroll_report)),
            ]

        for txt, cmd in nav_items:
            b = tk.Button(sidebar, text=txt, command=cmd,
                          bg=C["surface"], fg=C["text"],
                          font=("Georgia", 10), relief="flat", bd=0,
                          padx=16, pady=10, anchor="w", width=18,
                          activebackground=C["surface2"],
                          activeforeground=C["primary"],
                          cursor="hand2")
            b.pack(fill="x")

        # ── main content ──
        main = tk.Frame(body, bg=C["bg"])
        main.pack(side="left", fill="both", expand=True)

        # Greeting
        hour = datetime.now().hour
        greet = "Good morning" if hour < 12 else ("Good afternoon" if hour < 17 else "Good evening")
        uname = self.data["users"][self.current_user]["name"]
        tk.Label(main, text=f"{greet}, {uname} 👋",
                 bg=C["bg"], fg=C["text"],
                 font=("Georgia", 16, "bold")).pack(anchor="w", pady=(0, 4))
        tk.Label(main, text=datetime.now().strftime("%A, %d %B %Y"),
                 bg=C["bg"], fg=C["text_dim"],
                 font=("Georgia", 9)).pack(anchor="w", pady=(0, 20))

        # ── stat cards ──
        cards_row = tk.Frame(main, bg=C["bg"])
        cards_row.pack(fill="x", pady=(0, 20))

        if self.current_role == "admin":
            emp_count = len(self.data["employees"])
            total_payroll = sum(
                calculate_salary(e)["net_salary"]
                for e in self.data["employees"].values()
            )
            pending_adv = sum(
                sum(a["amount"] for a in e.get("advances", []) if a["status"] == "pending")
                for e in self.data["employees"].values()
            )
            stats = [
                ("Employees", str(emp_count), C["primary"]),
                ("Total Payroll", f"KES {total_payroll:,.0f}", C["accent2"]),
                ("Pending Advances", f"KES {pending_adv:,.0f}", C["warn"]),
            ]
        else:
            emp = self.data["employees"].get(self.current_user, {})
            if emp:
                sal = calculate_salary(emp)
                pending_adv = sum(a["amount"] for a in emp.get("advances", []) if a["status"] == "pending")
                stats = [
                    ("Gross Salary", f"KES {sal['gross']:,.0f}", C["primary"]),
                    ("Net Salary",   f"KES {sal['net_salary']:,.0f}", C["accent2"]),
                    ("Advances Due", f"KES {pending_adv:,.0f}", C["warn"]),
                ]
            else:
                stats = []

        for title, val, color in stats:
            card = tk.Frame(cards_row, bg=C["surface"], bd=1, relief="flat")
            card.pack(side="left", padx=(0, 12), ipadx=16, ipady=14, fill="y")
            card.config(highlightthickness=1, highlightbackground=C["border"], highlightcolor=C["border"])
            tk.Frame(card, bg=color, height=3).pack(fill="x")
            tk.Label(card, text=val, bg=C["surface"], fg=color,
                     font=("Georgia", 18, "bold")).pack(pady=(10, 2), padx=20)
            tk.Label(card, text=title, bg=C["surface"], fg=C["text_dim"],
                     font=("Georgia", 9)).pack(pady=(0, 10), padx=20)

        # ── recent advances table ──
        tk.Label(main, text="Recent Activity", bg=C["bg"], fg=C["text"],
                 font=("Georgia", 12, "bold")).pack(anchor="w", pady=(8, 8))

        cols = ("Employee", "Amount (KES)", "Date", "Reason", "Status")
        tv = ttk.Treeview(main, columns=cols, show="headings", height=8)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview",
                         background=C["surface"],
                         foreground=C["text"],
                         rowheight=30,
                         fieldbackground=C["surface"],
                         borderwidth=0,
                         font=("Georgia", 9))
        style.configure("Treeview.Heading",
                         background=C["surface2"],
                         foreground=C["primary"],
                         font=("Georgia", 9, "bold"),
                         relief="flat")
        style.map("Treeview", background=[("selected", C["primary_d"])])

        for c in cols:
            tv.heading(c, text=c)
            tv.column(c, anchor="center", width=140)

        # populate
        rows = []
        for uid, emp in self.data["employees"].items():
            if self.current_role != "admin" and uid != self.current_user:
                continue
            for adv in emp.get("advances", []):
                rows.append((emp["name"], f"{adv['amount']:,.0f}",
                              adv["date"], adv.get("reason", "—"), adv["status"].upper()))

        rows.sort(key=lambda r: r[2], reverse=True)
        for r in rows[:10]:
            tag = "pending" if r[4] == "PENDING" else "cleared"
            tv.insert("", "end", values=r, tags=(tag,))

        if not rows:
            tv.insert("", "end", values=("No records", "—", "—", "—", "—"))

        tv.tag_configure("pending", foreground=C["warn"])
        tv.tag_configure("cleared", foreground=C["accent"])
        tv.pack(fill="both", expand=True)

    # ── SALARY CALCULATOR ─────────────────────
    def _show_salary_calc(self):
        self._clear()
        self._header_bar("Salary Calculator", show_back=True)

        body = tk.Frame(self, bg=C["bg"])
        body.pack(fill="both", expand=True, padx=32, pady=20)

        tk.Label(body, text="Salary Calculator", bg=C["bg"], fg=C["text"],
                 font=("Georgia", 15, "bold")).pack(anchor="w", pady=(0, 4))
        tk.Label(body, text="Calculate net pay with PAYE, NHIF, NSSF deductions (Kenya)",
                 bg=C["bg"], fg=C["text_dim"], font=("Georgia", 9)).pack(anchor="w", pady=(0, 20))

        row = tk.Frame(body, bg=C["bg"])
        row.pack(fill="both", expand=True)

        # ── Input panel ──
        inp = tk.Frame(row, bg=C["surface"], bd=0)
        inp.pack(side="left", fill="y", padx=(0, 20), pady=0, ipadx=20, ipady=16)

        def form_row(parent, lbl_text, var):
            tk.Label(parent, text=lbl_text, bg=C["surface"], fg=C["text_dim"],
                     font=("Georgia", 9)).pack(anchor="w", pady=(8, 2))
            e = tk.Entry(parent, textvariable=var,
                         bg=C["surface2"], fg=C["text"], insertbackground=C["primary"],
                         relief="flat", bd=0, font=("Courier", 11),
                         highlightthickness=1, highlightcolor=C["primary"],
                         highlightbackground=C["border"], width=26)
            e.pack(fill="x", pady=(0, 4))
            return e

        # employee selector (admin) or read-only
        tk.Label(inp, text="SELECT EMPLOYEE", bg=C["surface"], fg=C["primary"],
                 font=("Courier", 8, "bold")).pack(anchor="w", pady=(8, 6))

        emp_names = {v["name"]: k for k, v in self.data["employees"].items()}
        sel_var = tk.StringVar()

        if self.current_role == "admin":
            combo = ttk.Combobox(inp, textvariable=sel_var,
                                  values=list(emp_names.keys()),
                                  state="readonly", font=("Georgia", 10), width=24)
            combo.pack(fill="x", pady=(0, 12))
        else:
            emp_name = self.data["employees"].get(self.current_user, {}).get("name", "")
            sel_var.set(emp_name)
            tk.Label(inp, text=emp_name, bg=C["surface"], fg=C["accent2"],
                     font=("Georgia", 11, "bold")).pack(anchor="w", pady=(0, 12))

        basic_v     = tk.StringVar()
        housing_v   = tk.StringVar()
        transport_v = tk.StringVar()

        form_row(inp, "Basic Salary (KES)", basic_v)
        form_row(inp, "Housing Allowance (KES)", housing_v)
        form_row(inp, "Transport Allowance (KES)", transport_v)

        def load_employee(*_):
            name = sel_var.get()
            uid = emp_names.get(name)
            if not uid:
                return
            emp = self.data["employees"][uid]
            basic_v.set(emp["basic_salary"])
            housing_v.set(emp.get("housing_allowance", 0))
            transport_v.set(emp.get("transport_allowance", 0))

        if self.current_role == "admin":
            combo.bind("<<ComboboxSelected>>", load_employee)
        else:
            load_employee()

        # ── Result panel ──
        res = tk.Frame(row, bg=C["surface"], bd=0)
        res.pack(side="left", fill="both", expand=True, ipadx=24, ipady=16)

        tk.Label(res, text="PAY BREAKDOWN", bg=C["surface"], fg=C["primary"],
                 font=("Courier", 9, "bold")).pack(anchor="w", pady=(8, 16))

        result_frame = tk.Frame(res, bg=C["surface"])
        result_frame.pack(fill="both", expand=True)

        result_labels = {}
        breakdown_items = [
            ("basic",            "Basic Salary",        C["text"]),
            ("housing",          "+ Housing Allow.",    C["text"]),
            ("transport",        "+ Transport Allow.",  C["text"]),
            ("_sep1",            "",                    C["border"]),
            ("gross",            "GROSS PAY",           C["accent2"]),
            ("_sep2",            "",                    C["border"]),
            ("paye",             "- PAYE Tax",          C["danger"]),
            ("nhif",             "- NHIF",              C["danger"]),
            ("nssf",             "- NSSF",              C["danger"]),
            ("advance_deduction","- Advance Recovery",  C["warn"]),
            ("_sep3",            "",                    C["border"]),
            ("net_salary",       "NET SALARY",          C["primary"]),
        ]

        for key, lbl, color in breakdown_items:
            if key.startswith("_sep"):
                tk.Frame(result_frame, bg=color, height=1).pack(fill="x", pady=6)
                continue
            r = tk.Frame(result_frame, bg=C["surface"])
            r.pack(fill="x", pady=3)
            tk.Label(r, text=lbl, bg=C["surface"], fg=C["text_dim"],
                     font=("Georgia", 9), width=22, anchor="w").pack(side="left")
            val_lbl = tk.Label(r, text="—", bg=C["surface"], fg=color,
                                font=("Georgia", 10, "bold"), anchor="e")
            val_lbl.pack(side="right")
            result_labels[key] = val_lbl

        def do_calc():
            try:
                basic = float(basic_v.get() or 0)
                housing = float(housing_v.get() or 0)
                transport = float(transport_v.get() or 0)
            except ValueError:
                messagebox.showerror("Error", "Please enter valid numeric values.")
                return

            name = sel_var.get()
            uid = emp_names.get(name)
            fake_emp = {
                "basic_salary": basic,
                "housing_allowance": housing,
                "transport_allowance": transport,
                "advances": self.data["employees"].get(uid, {}).get("advances", []) if uid else []
            }
            s = calculate_salary(fake_emp)
            for key, lbl in result_labels.items():
                val = s.get(key, 0)
                lbl.config(text=f"KES {val:,.2f}")

        def process_payroll():
            name = sel_var.get()
            uid = emp_names.get(name)
            if not uid:
                messagebox.showerror("Error", "Please select an employee first.")
                return
            do_calc()
            emp = self.data["employees"][uid]
            sal = calculate_salary(emp)
            record = {
                "month": datetime.now().strftime("%B %Y"),
                "date": str(date.today()),
                "gross": sal["gross"],
                "deductions": sal["total_deductions"],
                "net": sal["net_salary"],
            }
            emp.setdefault("salary_history", []).append(record)
            # clear pending advances
            for adv in emp.get("advances", []):
                if adv["status"] == "pending":
                    adv["status"] = "cleared"
            save_data(self.data)
            messagebox.showinfo("Payroll Processed",
                                f"Payroll for {name} processed.\nNet: KES {sal['net_salary']:,.2f}")

        btn_row = tk.Frame(res, bg=C["surface"])
        btn_row.pack(fill="x", pady=(16, 0))
        styled_btn(btn_row, "Calculate", do_calc, width=14, pady=8).pack(side="left", padx=(0, 8))
        if self.current_role == "admin":
            styled_btn(btn_row, "Process Payroll", process_payroll,
                       color=C["primary_d"], width=16, pady=8).pack(side="left")

    # ── ADVANCES ──────────────────────────────
    def _show_advances(self):
        self._clear()
        self._header_bar("Advance Payouts", show_back=True)

        body = tk.Frame(self, bg=C["bg"])
        body.pack(fill="both", expand=True, padx=32, pady=20)

        tk.Label(body, text="Advance Payouts", bg=C["bg"], fg=C["text"],
                 font=("Georgia", 15, "bold")).pack(anchor="w", pady=(0, 4))
        tk.Label(body, text="Request or manage salary advances",
                 bg=C["bg"], fg=C["text_dim"], font=("Georgia", 9)).pack(anchor="w", pady=(0, 16))

        row = tk.Frame(body, bg=C["bg"])
        row.pack(fill="both", expand=True)

        # ── Request form ──
        form = tk.Frame(row, bg=C["surface"], bd=0)
        form.pack(side="left", fill="y", padx=(0, 20), ipadx=24, ipady=20)

        tk.Label(form, text="REQUEST ADVANCE", bg=C["surface"], fg=C["primary"],
                 font=("Courier", 9, "bold")).pack(anchor="w", pady=(0, 14))

        emp_names = {v["name"]: k for k, v in self.data["employees"].items()}
        sel_var = tk.StringVar()

        if self.current_role == "admin":
            tk.Label(form, text="Employee", bg=C["surface"], fg=C["text_dim"],
                     font=("Georgia", 9)).pack(anchor="w")
            combo = ttk.Combobox(form, textvariable=sel_var,
                                  values=list(emp_names.keys()),
                                  state="readonly", font=("Georgia", 10), width=24)
            combo.pack(fill="x", pady=(4, 12))
        else:
            emp_name = self.data["employees"].get(self.current_user, {}).get("name", "")
            sel_var.set(emp_name)
            tk.Label(form, text=f"Employee: {emp_name}", bg=C["surface"], fg=C["accent2"],
                     font=("Georgia", 10, "bold")).pack(anchor="w", pady=(0, 12))

        tk.Label(form, text="Amount (KES)", bg=C["surface"], fg=C["text_dim"],
                 font=("Georgia", 9)).pack(anchor="w")
        amt_var = tk.StringVar()
        amt_entry = tk.Entry(form, textvariable=amt_var,
                             bg=C["surface2"], fg=C["text"], insertbackground=C["primary"],
                             relief="flat", bd=0, font=("Courier", 12),
                             highlightthickness=1, highlightcolor=C["primary"],
                             highlightbackground=C["border"], width=24)
        amt_entry.pack(fill="x", pady=(4, 12))

        tk.Label(form, text="Reason", bg=C["surface"], fg=C["text_dim"],
                 font=("Georgia", 9)).pack(anchor="w")
        reason_var = tk.StringVar()
        tk.Entry(form, textvariable=reason_var,
                 bg=C["surface2"], fg=C["text"], insertbackground=C["primary"],
                 relief="flat", bd=0, font=("Courier", 11),
                 highlightthickness=1, highlightcolor=C["primary"],
                 highlightbackground=C["border"], width=24).pack(fill="x", pady=(4, 20))

        def submit_advance():
            name = sel_var.get()
            uid = emp_names.get(name)
            if self.current_role != "admin":
                uid = self.current_user
            if not uid:
                messagebox.showerror("Error", "Please select an employee.")
                return
            try:
                amount = float(amt_var.get())
                if amount <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Error", "Enter a valid positive amount.")
                return

            emp = self.data["employees"][uid]
            basic = emp["basic_salary"]
            total_pending = sum(a["amount"] for a in emp.get("advances", []) if a["status"] == "pending")
            if total_pending + amount > basic * 0.5:
                messagebox.showwarning("Limit Exceeded",
                                        f"Total advances cannot exceed 50% of basic salary\n(KES {basic*0.5:,.0f}).")
                return

            adv = {
                "amount": amount,
                "date": str(date.today()),
                "reason": reason_var.get() or "Not specified",
                "status": "pending"
            }
            emp.setdefault("advances", []).append(adv)
            save_data(self.data)
            amt_var.set("")
            reason_var.set("")
            messagebox.showinfo("Advance Added",
                                 f"Advance of KES {amount:,.0f} recorded for {emp['name']}.")
            self._go_to(self._show_advances)

        styled_btn(form, "Submit Advance", submit_advance, width=22, pady=10).pack(fill="x")

        # ── Advances list ──
        lst = tk.Frame(row, bg=C["surface"], bd=0)
        lst.pack(side="left", fill="both", expand=True, ipadx=20, ipady=16)

        tk.Label(lst, text="ADVANCE RECORDS", bg=C["surface"], fg=C["primary"],
                 font=("Courier", 9, "bold")).pack(anchor="w", pady=(0, 12))

        cols = ("Name", "Amount (KES)", "Date", "Reason", "Status")
        tv = ttk.Treeview(lst, columns=cols, show="headings", height=14)
        for c in cols:
            tv.heading(c, text=c)
            tv.column(c, anchor="center", width=130)

        for uid, emp in self.data["employees"].items():
            if self.current_role != "admin" and uid != self.current_user:
                continue
            for adv in emp.get("advances", []):
                tag = "pending" if adv["status"] == "pending" else "cleared"
                tv.insert("", "end",
                           values=(emp["name"], f"{adv['amount']:,.0f}",
                                   adv["date"], adv.get("reason","—"),
                                   adv["status"].upper()),
                           tags=(tag,))

        tv.tag_configure("pending", foreground=C["warn"])
        tv.tag_configure("cleared", foreground=C["accent"])
        tv.pack(fill="both", expand=True)

        # clear advance button (admin)
        if self.current_role == "admin":
            def clear_selected():
                sel = tv.selection()
                if not sel:
                    return
                item = tv.item(sel[0])["values"]
                name_match = item[0]
                amt_match = float(item[1].replace(",", ""))
                date_match = item[2]
                for uid, emp in self.data["employees"].items():
                    for adv in emp.get("advances", []):
                        if (emp["name"] == name_match and
                                adv["amount"] == amt_match and
                                adv["date"] == date_match):
                            adv["status"] = "cleared"
                save_data(self.data)
                self._go_to(self._show_advances)

            styled_btn(lst, "Mark Selected Cleared", clear_selected,
                       color=C["primary_d"], width=22, pady=8).pack(pady=(12, 0))

    # ── HISTORY ───────────────────────────────
    def _show_history(self):
        self._clear()
        self._header_bar("Salary History", show_back=True)

        body = tk.Frame(self, bg=C["bg"])
        body.pack(fill="both", expand=True, padx=32, pady=20)

        tk.Label(body, text="Salary History", bg=C["bg"], fg=C["text"],
                 font=("Georgia", 15, "bold")).pack(anchor="w", pady=(0, 16))

        cols = ("Employee", "Month", "Date", "Gross (KES)", "Deductions (KES)", "Net (KES)")
        tv = ttk.Treeview(body, columns=cols, show="headings", height=20)
        for c in cols:
            tv.heading(c, text=c)
            tv.column(c, anchor="center", width=150)

        for uid, emp in self.data["employees"].items():
            if self.current_role != "admin" and uid != self.current_user:
                continue
            for rec in emp.get("salary_history", []):
                tv.insert("", "end", values=(
                    emp["name"], rec["month"], rec["date"],
                    f"{rec['gross']:,.2f}", f"{rec['deductions']:,.2f}", f"{rec['net']:,.2f}"
                ))

        tv.pack(fill="both", expand=True)

    # ── EMPLOYEES (admin) ─────────────────────
    def _show_employees(self):
        self._clear()
        self._header_bar("Employee Management", show_back=True)

        body = tk.Frame(self, bg=C["bg"])
        body.pack(fill="both", expand=True, padx=32, pady=20)

        tk.Label(body, text="Employees", bg=C["bg"], fg=C["text"],
                 font=("Georgia", 15, "bold")).pack(anchor="w", pady=(0, 16))

        cols = ("Username", "Name", "Dept", "Position", "Basic (KES)", "Gross (KES)", "Net (KES)")
        tv = ttk.Treeview(body, columns=cols, show="headings", height=18)
        for c in cols:
            tv.heading(c, text=c)
            tv.column(c, anchor="center", width=140)

        for uid, emp in self.data["employees"].items():
            sal = calculate_salary(emp)
            tv.insert("", "end", values=(
                uid, emp["name"], emp["department"], emp["position"],
                f"{emp['basic_salary']:,.0f}",
                f"{sal['gross']:,.0f}",
                f"{sal['net_salary']:,.0f}",
            ))
        tv.pack(fill="both", expand=True)

    # ── ADD EMPLOYEE (admin) ──────────────────
    def _show_add_employee(self):
        self._clear()
        self._header_bar("Add Employee", show_back=True)

        body = tk.Frame(self, bg=C["bg"])
        body.pack(fill="both", expand=True, padx=32, pady=20)

        tk.Label(body, text="Add New Employee", bg=C["bg"], fg=C["text"],
                 font=("Georgia", 15, "bold")).pack(anchor="w", pady=(0, 20))

        form = tk.Frame(body, bg=C["surface"], bd=0)
        form.pack(anchor="nw", ipadx=28, ipady=24)

        fields = {}
        field_defs = [
            ("Username (login ID)", "username"),
            ("Full Name",           "name"),
            ("Department",          "department"),
            ("Position",            "position"),
            ("Basic Salary (KES)",  "basic_salary"),
            ("Housing Allow. (KES)","housing_allowance"),
            ("Transport Allow.(KES)","transport_allowance"),
            ("Password",            "password"),
        ]

        for label_text, key in field_defs:
            tk.Label(form, text=label_text, bg=C["surface"], fg=C["text_dim"],
                     font=("Georgia", 9)).pack(anchor="w", pady=(8, 2))
            v = tk.StringVar()
            show = "●" if key == "password" else None
            e = tk.Entry(form, textvariable=v,
                         bg=C["surface2"], fg=C["text"], insertbackground=C["primary"],
                         relief="flat", bd=0, font=("Courier", 11), width=30,
                         highlightthickness=1, highlightcolor=C["primary"],
                         highlightbackground=C["border"], show=show)
            e.pack(fill="x", pady=(0, 2))
            fields[key] = v

        def save_employee():
            vals = {k: v.get().strip() for k, v in fields.items()}
            if not all(vals.values()):
                messagebox.showerror("Error", "All fields are required.")
                return
            uid = vals["username"].lower()
            if uid in self.data["employees"] or uid in self.data["users"]:
                messagebox.showerror("Error", f"Username '{uid}' already exists.")
                return
            try:
                basic = float(vals["basic_salary"])
                housing = float(vals["housing_allowance"])
                transport = float(vals["transport_allowance"])
            except ValueError:
                messagebox.showerror("Error", "Salary fields must be numeric.")
                return

            self.data["employees"][uid] = {
                "name": vals["name"],
                "department": vals["department"],
                "position": vals["position"],
                "basic_salary": basic,
                "housing_allowance": housing,
                "transport_allowance": transport,
                "advances": [],
                "salary_history": []
            }
            self.data["users"][uid] = {
                "password": hashlib.sha256(vals["password"].encode()).hexdigest(),
                "role": "employee",
                "name": vals["name"]
            }
            save_data(self.data)
            messagebox.showinfo("Success", f"Employee {vals['name']} added successfully!")
            self._go_to(self._show_employees)

        styled_btn(form, "Save Employee", save_employee, width=28, pady=12).pack(pady=(16, 0), fill="x")

    # ── SETTINGS ──────────────────────────────
    def _show_settings(self):
        """Display user settings and profile page."""
        self._clear()
        self._header_bar("Settings", show_back=True)

        body = tk.Frame(self, bg=C["bg"])
        body.pack(fill="both", expand=True, padx=32, pady=20)

        tk.Label(body, text="User Settings", bg=C["bg"], fg=C["text"],
                 font=("Georgia", 15, "bold")).pack(anchor="w", pady=(0, 20))

        # Profile section
        profile_card = tk.Frame(body, bg=C["surface"], bd=1, relief="flat")
        profile_card.pack(anchor="nw", fill="x", ipadx=20, ipady=16, pady=(0, 16))
        profile_card.config(highlightthickness=1, highlightbackground=C["border"], highlightcolor=C["border"])

        user_data = self.data["users"][self.current_user]
        emp_data = self.data["employees"].get(self.current_user, {})

        tk.Label(profile_card, text="PROFILE INFORMATION", bg=C["surface"], fg=C["primary"],
                 font=("Courier", 9, "bold")).pack(anchor="w", pady=(0, 12))

        info_items = [
            ("Full Name", user_data.get("name", "N/A")),
            ("Username", self.current_user),
            ("Role", self.current_role.upper()),
            ("Department", emp_data.get("department", "N/A")),
            ("Position", emp_data.get("position", "N/A")),
        ]

        for label, value in info_items:
            row = tk.Frame(profile_card, bg=C["surface"])
            row.pack(fill="x", pady=4)
            tk.Label(row, text=f"{label}:", bg=C["surface"], fg=C["text_dim"],
                     font=("Georgia", 9), width=16, anchor="w").pack(side="left")
            tk.Label(row, text=value, bg=C["surface"], fg=C["text"],
                     font=("Georgia", 10), anchor="w").pack(side="left", padx=(20, 0))

        # Change password section
        pwd_card = tk.Frame(body, bg=C["surface"], bd=1, relief="flat")
        pwd_card.pack(anchor="nw", fill="x", ipadx=20, ipady=16, pady=(0, 16))
        pwd_card.config(highlightthickness=1, highlightbackground=C["border"], highlightcolor=C["border"])

        tk.Label(pwd_card, text="CHANGE PASSWORD", bg=C["surface"], fg=C["primary"],
                 font=("Courier", 9, "bold")).pack(anchor="w", pady=(0, 12))

        fields = {}
        pwd_fields = [
            ("Current Password", "current"),
            ("New Password", "new"),
            ("Confirm Password", "confirm"),
        ]

        for label_text, key in pwd_fields:
            tk.Label(pwd_card, text=label_text, bg=C["surface"], fg=C["text_dim"],
                     font=("Georgia", 9)).pack(anchor="w", pady=(8, 2))
            v = tk.StringVar()
            e = tk.Entry(pwd_card, textvariable=v,
                         bg=C["surface2"], fg=C["text"], insertbackground=C["primary"],
                         relief="flat", bd=0, font=("Courier", 11), width=30,
                         highlightthickness=1, highlightcolor=C["primary"],
                         highlightbackground=C["border"], show="●")
            e.pack(fill="x", pady=(0, 2))
            fields[key] = v

        def change_password():
            current = fields["current"].get().strip()
            new_pwd = fields["new"].get().strip()
            confirm = fields["confirm"].get().strip()

            if not all([current, new_pwd, confirm]):
                messagebox.showerror("Error", "All fields are required.")
                return

            current_hash = hashlib.sha256(current.encode()).hexdigest()
            if current_hash != self.data["users"][self.current_user]["password"]:
                messagebox.showerror("Error", "Current password is incorrect.")
                return

            if len(new_pwd) < 6:
                messagebox.showerror("Error", "New password must be at least 6 characters.")
                return

            if new_pwd != confirm:
                messagebox.showerror("Error", "New passwords do not match.")
                return

            self.data["users"][self.current_user]["password"] = hashlib.sha256(new_pwd.encode()).hexdigest()
            save_data(self.data)
            messagebox.showinfo("Success", "Password changed successfully!")
            for v in fields.values():
                v.set("")

        styled_btn(pwd_card, "Update Password", change_password,
                   color=C["primary_d"], width=20, pady=10).pack(pady=(12, 0), fill="x")

    # ── PAYROLL REPORT (admin) ────────────────
    def _show_payroll_report(self):
        """Display comprehensive payroll reporting."""
        self._clear()
        self._header_bar("Payroll Report", show_back=True)

        body = tk.Frame(self, bg=C["bg"])
        body.pack(fill="both", expand=True, padx=32, pady=20)

        tk.Label(body, text="Payroll Report", bg=C["bg"], fg=C["text"],
                 font=("Georgia", 15, "bold")).pack(anchor="w", pady=(0, 4))
        tk.Label(body, text="Summary of employee salaries and deductions",
                 bg=C["bg"], fg=C["text_dim"], font=("Georgia", 9)).pack(anchor="w", pady=(0, 16))

        # Summary statistics
        stats_frame = tk.Frame(body, bg=C["bg"])
        stats_frame.pack(fill="x", pady=(0, 20))

        total_gross = sum(calculate_salary(e)["gross"] for e in self.data["employees"].values())
        total_deductions = sum(calculate_salary(e)["total_deductions"] for e in self.data["employees"].values())
        total_net = sum(calculate_salary(e)["net_salary"] for e in self.data["employees"].values())
        emp_count = len(self.data["employees"])

        summary_items = [
            ("Total Employees", str(emp_count), C["primary"]),
            ("Total Gross", f"KES {total_gross:,.0f}", C["accent2"]),
            ("Total Deductions", f"KES {total_deductions:,.0f}", C["danger"]),
            ("Total Net", f"KES {total_net:,.0f}", C["primary_d"]),
        ]

        for title, val, color in summary_items:
            card = tk.Frame(stats_frame, bg=C["surface"], bd=1, relief="flat")
            card.pack(side="left", padx=(0, 12), ipadx=14, ipady=10, fill="y")
            card.config(highlightthickness=1, highlightbackground=C["border"], highlightcolor=C["border"])
            tk.Label(card, text=val, bg=C["surface"], fg=color,
                     font=("Georgia", 14, "bold")).pack(padx=16)
            tk.Label(card, text=title, bg=C["surface"], fg=C["text_dim"],
                     font=("Georgia", 8)).pack(padx=16, pady=(0, 4))

        # Payroll table
        cols = ("Employee", "Gross (KES)", "PAYE (KES)", "NHIF (KES)", "NSSF (KES)", "Other (KES)", "Net (KES)")
        tv = ttk.Treeview(body, columns=cols, show="headings", height=16)

        style = ttk.Style()
        style.configure("Treeview",
                         background=C["surface"],
                         foreground=C["text"],
                         rowheight=28,
                         fieldbackground=C["surface"],
                         font=("Georgia", 9))
        style.configure("Treeview.Heading",
                         background=C["surface2"],
                         foreground=C["primary"],
                         font=("Georgia", 9, "bold"))

        for c in cols:
            tv.heading(c, text=c)
            tv.column(c, anchor="center", width=130)

        for uid, emp in self.data["employees"].items():
            sal = calculate_salary(emp)
            tv.insert("", "end", values=(
                emp["name"],
                f"{sal['gross']:,.0f}",
                f"{sal['paye']:,.0f}",
                f"{sal['nhif']:,.0f}",
                f"{sal['nssf']:,.0f}",
                f"{sal['advance_deduction']:,.0f}",
                f"{sal['net_salary']:,.0f}",
            ))

        tv.pack(fill="both", expand=True)

        # Export section
        export_frame = tk.Frame(body, bg=C["bg"])
        export_frame.pack(fill="x", pady=(16, 0))

        def export_report():
            filename = f"payroll_report_{date.today().isoformat()}.json"
            report_data = {
                "date": str(date.today()),
                "summary": {
                    "total_employees": emp_count,
                    "total_gross": total_gross,
                    "total_deductions": total_deductions,
                    "total_net": total_net,
                },
                "employees": []
            }
            for uid, emp in self.data["employees"].items():
                sal = calculate_salary(emp)
                report_data["employees"].append({
                    "name": emp["name"],
                    "department": emp["department"],
                    "position": emp["position"],
                    "salary_breakdown": sal
                })
            with open(filename, "w") as f:
                json.dump(report_data, f, indent=2)
            messagebox.showinfo("Success", f"Report exported to {filename}")

        styled_btn(export_frame, "📥 Export Report (JSON)", export_report,
                   color=C["primary_d"], width=22, pady=10).pack(side="left")


# ─────────────────────────────────────────────
#  RUN
# ─────────────────────────────────────────────
if __name__ == "__main__": 
    app = SalaryApp()
    app.mainloop()