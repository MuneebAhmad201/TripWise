
import copy
import json
import os
import re
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

# --------------------------------------------------------------------------
# 1. MOCK DATA (values taken from the project report - illustrative only)
# --------------------------------------------------------------------------
APP_DIR = os.path.dirname(os.path.abspath(__file__))
STORAGE_DIR = os.path.join(APP_DIR, "storage")
DATA_FILE = os.path.join(STORAGE_DIR, "user_data.json")
EXPORT_FILE = os.path.join(STORAGE_DIR, "tripwise_export.json")
VERSION = "v1.0.0"

ROUTES = [
    {"id": "bus_b17", "mode": "BUS", "name": "City Bus B-17", "fare": 30,
     "minutes": 35, "transfers": 0, "wait": 8, "confidence": 61,
     "status": "Delayed +8 min"},
    {"id": "metro_m1", "mode": "METRO", "name": "Orange Line Metro M1", "fare": 40,
     "minutes": 22, "transfers": 1, "wait": 4, "confidence": 87,
     "status": "Recommended"},
    {"id": "careem", "mode": "CAR", "name": "Careem", "fare": 320,
     "minutes": 18, "transfers": 0, "wait": 3, "confidence": 78,
     "status": "Available (sample)"},
]
BEST_ID = "metro_m1"

# Places the sample route planner "knows" (aliases -> canonical name)
PLACES = {
    "johar town": "Johar Town", "fast-nuces": "FAST-NUCES", "fast": "FAST-NUCES",
    "fast nuces": "FAST-NUCES", "gulberg": "Gulberg", "gulb": "Gulberg",
    "mall road": "Mall Road", "mall": "Mall Road", "library": "Library",
    "lib": "Library", "model town": "Model Town", "ferozepur road": "Ferozepur Road",
    "liberty": "Liberty", "thokar niaz baig": "Thokar Niaz Baig",
    "lahore junction": "Lahore Junction", "anarkali": "Anarkali",
}
SAVED_STOPS = [("Mall", "Mall Road"), ("Lib", "Library"),
               ("Gulb", "Gulberg"), ("FAST", "FAST-NUCES")]

DEFAULT_PROFILE = {"name": "Muneeb Ahmad", "email": "f240557@cfd.nu.edu.pk",
                   "phone": "0300 1234567", "home_area": "Johar Town, Lahore",
                   "user_type": "Student", "preferred_mode": "Orange Line Metro",
                   "member_since": "Dec 2026"}

ALERTS = [
    {"cat": "Delays", "title": "Bus Delay - B-17", "detail": "B-17 delayed 8 min near Ferozepur Road",
     "time": "5 min ago", "confirms": 14},
    {"cat": "Delays", "title": "Overcrowding - Orange Line", "detail": "Platform crowded at Thokar Niaz Baig",
     "time": "12 min ago", "confirms": 9},
    {"cat": "Reminders", "title": "Route Error", "detail": "Stop 'Gulberg Main' temporarily moved 200 m",
     "time": "25 min ago", "confirms": 6},
    {"cat": "Delays", "title": "Cancelled - B-22", "detail": "B-22 trip of 8:40 AM cancelled",
     "time": "40 min ago", "confirms": 21},
    {"cat": "Reminders", "title": "Weather Alert", "detail": "Rain expected 5 PM - Metro recommended",
     "time": "1 h ago", "confirms": 33},
    {"cat": "ML", "title": "ML Insight (sample)", "detail": "Leaving 15 min earlier cuts expected wait by 23%",
     "time": "2 h ago", "confirms": 0},
    {"cat": "ML", "title": "ML Insight (sample)", "detail": "Peak load 8-9 AM and 5-6 PM on your route",
     "time": "3 h ago", "confirms": 0},
]

SEED_REPORTS = [
    {"type": "Bus Delay", "where": "B-17 / Ferozepur Road", "text": "Bus 10 minutes late.", "time": "Today 08:05"},
    {"type": "Overcrowding", "where": "Orange Line / Thokar Niaz Baig", "text": "Platform very full.", "time": "Yesterday 17:40"},
]
ISSUE_TYPES = ["Bus Delay", "Overcrowding", "Route Error", "Cancelled Trip", "Wrong Fare", "Other"]
WHERE_OPTIONS = ["B-17 / Ferozepur Road", "Orange Line / Thokar Niaz Baig",
                 "B-22 / Mall Road", "Careem pickup / Johar Town", "Other stop"]

LIFETIME = {  # period -> (km, trips, hours, spend, co2 g, avg min)
    "All Time": (2847, 312, 187, 9300, 4200, 42),
    "6 Months": (1620, 176, 104, 5200, 2400, 41),
    "3 Months": (820, 88, 53, 2650, 1210, 40),
    "This Month": (275, 29, 18, 880, 410, 39),
}
HEATMAP = [  # 8 weeks x 7 days (Mon..Sun) trips per day
    [2, 3, 3, 2, 3, 1, 0], [3, 3, 4, 3, 3, 1, 1], [2, 4, 4, 3, 2, 0, 0], [3, 3, 3, 4, 3, 1, 0],
    [4, 4, 5, 3, 3, 2, 1], [3, 5, 4, 4, 3, 1, 0], [2, 4, 4, 3, 4, 1, 1], [3, 4, 5, 4, 3, 2, 0]]
HOURLY = {6: 1, 7: 5, 8: 12, 9: 8, 10: 3, 11: 2, 12: 3, 13: 3, 14: 2, 15: 3, 16: 6, 17: 11, 18: 9, 19: 4, 20: 2}
MODE_SPLIT = [("Metro", 52, "#2563EB"), ("Bus", 31, "#D97706"), ("Careem", 12, "#16A34A"), ("Walk", 5, "#64748B")]
MONTHLY = [("Jul", 41), ("Aug", 38), ("Sep", 52), ("Oct", 56), ("Nov", 47), ("Dec", 29)]

SCEN_TIMES = ["7:30 AM", "8:00 AM", "8:30 AM", "9:00 AM"]
SCEN_TRAFFIC = ["Normal", "Heavy", "Rain"]
SCEN_MODES = ["Metro", "Bus", "Mix"]
_BASE = {"Metro": (22, 87), "Bus": (35, 61), "Mix": (28, 74)}
_TRAFFIC = {"Normal": {"Metro": (1.0, 0), "Bus": (1.0, 0), "Mix": (1.0, 0)},
            "Heavy": {"Metro": (1.15, -6), "Bus": (1.49, -13), "Mix": (1.3, -10)},
            "Rain": {"Metro": (1.08, -3), "Bus": (1.3, -9), "Mix": (1.18, -6)}}
_TIME = {"7:30 AM": (-3, 3), "8:00 AM": (0, 0), "8:30 AM": (2, -3), "9:00 AM": (4, 2)}


def scenario_lookup(time, traffic, mode):
    """Deterministic sample prediction (NOT a trained ML model)."""
    base_min, base_conf = _BASE[mode]
    mult, dconf = _TRAFFIC[traffic][mode]
    tmin, tconf = _TIME[time]
    minutes = round(base_min * mult) + tmin
    conf = max(30, min(95, base_conf + dconf + tconf))
    return minutes, conf


def default_data():
    return {
        "profile": copy.deepcopy(DEFAULT_PROFILE),
        "signed_up": False,
        "preferences": {"user_type": "Student", "mode": "Orange Line Metro", "accessibility_needs": False,
                        "voice_guidance": False, "high_contrast": False},
        "settings": {"notifications": True, "location": True, "sync": True, "passive": False,
                     "analytics": True, "voice": False, "speech_rate": "Normal",
                     "high_contrast": False, "large_text": False, "reduced_motion": False,
                     "cognitive": "Standard"},
        "reports": [], "feedback": [], "rating": 4, "trips": 312,
        "selected_route": None, "scenario": None, "favourites": [s[1] for s in SAVED_STOPS],
    }


# --------------------------------------------------------------------------
# 2. LOCAL STORAGE
# --------------------------------------------------------------------------
def load_data():
    data = default_data()
    try:
        with open(DATA_FILE, encoding="utf-8") as f:
            saved = json.load(f)
        for key, val in saved.items():
            if isinstance(val, dict) and isinstance(data.get(key), dict):
                data[key].update(val)
            else:
                data[key] = val
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        pass
    return data


def save_data(data):
    os.makedirs(STORAGE_DIR, exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


# --------------------------------------------------------------------------
# 3. THEMES
# --------------------------------------------------------------------------
NORMAL = dict(bg="#F5F8FC", card="#FFFFFF", text="#172033", muted="#64748B", primary="#2563EB",
              navy="#123B70", pale="#EFF6FF", border="#D6E0EE", ok="#16A34A", warn="#D97706",
              bad="#DC2626", onprimary="#FFFFFF", rail="#123B70", railtext="#FFFFFF")
CONTRAST = dict(bg="#000000", card="#000000", text="#FFFFFF", muted="#E5E5E5", primary="#FFD400",
                navy="#FFD400", pale="#1F1F1F", border="#FFFFFF", ok="#4ADE80", warn="#FFB000",
                bad="#FF7B7B", onprimary="#000000", rail="#000000", railtext="#FFFFFF")
FONT = "Arial"

SECTION = {"home": "home", "planner": "planner", "compare": "planner", "detail": "planner",
           "tracking": "tracking", "alerts": "tracking", "report": "tracking",
           "lifetime": "tracking", "analytics": "tracking", "scenario": "tracking",
           "profile": "profile", "edit": "profile", "access": "profile", "about": "profile",
           "privacy": "profile"}
NO_RAIL = {"welcome", "create", "prefs"}


class Btn(tk.Label):
    """Label-based button so colours work on every OS (keyboard accessible)."""

    def __init__(self, parent, text, command, T, kind="primary", size=11, **kw):
        styles = {"primary": (T["primary"], T["onprimary"], T["primary"]),
                  "secondary": (T["card"], T["primary"], T["primary"]),
                  "danger": (T["bad"], "#FFFFFF" if T is NORMAL else "#000000", T["bad"]),
                  "dangerline": (T["card"], T["bad"], T["bad"]),
                  "chip": (T["pale"], T["navy"], T["border"]),
                  "chipon": (T["primary"], T["onprimary"], T["primary"]),
                  "rail": (T["rail"], T["railtext"], T["rail"]),
                  "railon": (T["primary"], T["onprimary"], T["primary"])}
        bg, fg, bd = styles[kind]
        super().__init__(parent, text=text, bg=bg, fg=fg, font=(FONT, size, "bold"), cursor="hand2",
                         padx=14, pady=9, highlightthickness=1, highlightbackground=bd,
                         highlightcolor=T["text"], takefocus=1, **kw)
        self._cmd = command
        self.bind("<Button-1>", lambda e: self._run())
        self.bind("<Return>", lambda e: self._run())
        self.bind("<space>", lambda e: self._run())

    def _run(self):
        if self._cmd:
            self._cmd()


class Scroll(tk.Frame):
    """Vertically scrollable container; put widgets in .inner"""

    def __init__(self, parent, bg):
        super().__init__(parent, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0)
        bar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner = tk.Frame(self.canvas, bg=bg)
        self.win = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=bar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        bar.pack(side="right", fill="y")
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(self.win, width=e.width))
        self.canvas.bind("<Enter>", self._bind)
        self.canvas.bind("<Leave>", self._unbind)

    def _bind(self, _e):
        self.canvas.bind_all("<MouseWheel>", self._wheel)
        self.canvas.bind_all("<Button-4>", lambda e: self.canvas.yview_scroll(-2, "units"))
        self.canvas.bind_all("<Button-5>", lambda e: self.canvas.yview_scroll(2, "units"))

    def _unbind(self, _e):
        for ev in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.canvas.unbind_all(ev)

    def _wheel(self, e):
        self.canvas.yview_scroll(int(-e.delta / 60) or (-1 if e.delta > 0 else 1), "units")


# --------------------------------------------------------------------------
# 4. APPLICATION
# --------------------------------------------------------------------------
class TripWiseApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("TripWise - Lahore Commute Companion (Prototype)")
        self.geometry("1280x800")
        self.minsize(1050, 700)
        self.data = load_data()
        self.st = {"origin": "Johar Town", "dest": "FAST-NUCES", "filter": "ALL", "sort": "Fastest",
                      "detail": BEST_ID, "alert_filter": "ALL", "period": "All Time",
                      "mode_filter": "All modes", "an_period": "All Time", "tr_notify": True,
                      "tr_share": False, "scen": None, "draft_user": {}}
        self.current = None
        self.stack = []
        self._anim = None
        self.T = NORMAL
        self.style = ttk.Style(self)
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass
        self.build_shell()
        self.show("home" if self.data["signed_up"] else "welcome", push=False)

    # ---- theme / shell ----------------------------------------------------
    def fs(self, n):
        return n + (3 if self.data["settings"]["large_text"] else 0)

    def build_shell(self):
        s = self.data["settings"]
        self.T = CONTRAST if s["high_contrast"] else NORMAL
        T = self.T
        for w in self.winfo_children():
            w.destroy()
        self.configure(bg=T["bg"])
        self.style.configure("TCombobox", padding=6, font=(FONT, self.fs(11)))
        self.option_add("*TCombobox*Listbox.font", (FONT, self.fs(11)))
        self.rail = tk.Frame(self, bg=T["rail"], highlightthickness=1, highlightbackground=T["border"])
        # spacer sets a MINIMUM width; the rail grows automatically if text/fonts are larger
        tk.Frame(self.rail, bg=T["rail"], width=230, height=1).pack()
        tk.Label(self.rail, text="TripWise", bg=T["rail"], fg=T["railtext"],
                 font=(FONT, self.fs(20), "bold")).pack(anchor="w", padx=18, pady=(24, 2))
        tk.Label(self.rail, text="Lahore commute companion", bg=T["rail"], fg=T["railtext"],
                 font=(FONT, self.fs(9))).pack(anchor="w", padx=18, pady=(0, 24))
        self.nav_btns = {}
        for key, label, target in (("home", "Home", "home"), ("planner", "Search", "planner"),
                                   ("tracking", "Tracker", "tracking"), ("profile", "Profile", "profile")):
            b = Btn(self.rail, label, lambda t=target: self.show(t, reset=True), T, "rail", self.fs(12))
            b.configure(anchor="w", padx=18, pady=12)
            b.pack(fill="x", padx=10, pady=3)
            self.nav_btns[key] = b
        tk.Label(self.rail, text="Prototype - sample data only", bg=T["rail"], fg=T["railtext"],
                 font=(FONT, self.fs(8)), wraplength=180, justify="left").pack(side="bottom", anchor="w", padx=18, pady=14)
        self.main = tk.Frame(self, bg=T["bg"])
        self.main.pack(side="right", fill="both", expand=True)
        self.scroll = None

    def style_nav(self, section):
        T = self.T
        for key, b in self.nav_btns.items():
            on = key == section
            bg, fg = (T["primary"], T["onprimary"]) if on else (T["rail"], T["railtext"])
            b.configure(bg=bg, fg=fg, highlightbackground=bg)

    # ---- navigation -------------------------------------------------------
    def show(self, name, push=True, reset=False):
        if self._anim:
            self.after_cancel(self._anim)
            self._anim = None
        if reset:
            self.stack = []
        elif push and self.current and self.current != name:
            self.stack.append(self.current)
        self.current = name
        if self.scroll:
            self.scroll.destroy()
        if name in NO_RAIL:
            self.rail.pack_forget()
        elif not self.rail.winfo_ismapped():
            self.rail.pack(side="left", fill="y", before=self.main)
        self.style_nav(SECTION.get(name))
        self.scroll = Scroll(self.main, self.T["bg"])
        self.scroll.pack(fill="both", expand=True)
        self.body = tk.Frame(self.scroll.inner, bg=self.T["bg"])
        self.body.pack(fill="both", expand=True, padx=36, pady=24)
        getattr(self, "s_" + name)(self.body)

    def back(self):
        self.show(self.stack.pop() if self.stack else "home", push=False)

    # ---- reusable widgets -------------------------------------------------
    def label(self, parent, text, size=11, bold=False, color=None, **kw):
        return tk.Label(parent, text=text, bg=kw.pop("bg", parent["bg"]), fg=color or self.T["text"],
                        font=(FONT, self.fs(size), "bold" if bold else "normal"), anchor="w",
                        justify="left", **kw)

    def btn(self, parent, text, cmd, kind="primary", size=11):
        return Btn(parent, text, cmd, self.T, kind, self.fs(size))

    def card(self, parent, fill="x", side="top", pady=6, padx=0, expand=False, bg=None):
        T = self.T
        outer = tk.Frame(parent, bg=bg or T["card"], highlightthickness=1, highlightbackground=T["border"])
        outer.pack(fill=fill, side=side, pady=pady, padx=padx, expand=expand)
        inner = tk.Frame(outer, bg=bg or T["card"])
        inner.pack(fill="both", expand=True, padx=14, pady=12)
        return inner

    def header(self, parent, title, subtitle=None, back=True):
        row = tk.Frame(parent, bg=self.T["bg"])
        row.pack(fill="x", pady=(0, 10))
        if back and self.stack:
            self.btn(row, "< Back", self.back, "secondary", 10).pack(side="left", padx=(0, 14))
        col = tk.Frame(row, bg=self.T["bg"])
        col.pack(side="left")
        self.label(col, title, 22, True, self.T["navy"]).pack(anchor="w")
        if subtitle:
            self.label(col, subtitle, 11, color=self.T["muted"]).pack(anchor="w")

    def segmented(self, parent, options, current, command):
        row = tk.Frame(parent, bg=parent["bg"])
        for opt in options:
            b = self.btn(row, opt, lambda o=opt: command(o), "chipon" if opt == current else "chip", 10)
            b.pack(side="left", padx=(0, 6))
        return row

    def entry(self, parent, value="", width=34, show=None):
        e = tk.Entry(parent, width=width, font=(FONT, self.fs(12)), relief="solid", bd=1, show=show,
                     bg="#FFFFFF", fg="#000000", insertbackground="#000000",
                     highlightthickness=2, highlightbackground=self.T["border"], highlightcolor=self.T["primary"])
        e.insert(0, value)
        return e

    def combo(self, parent, values, value, width=26):
        c = ttk.Combobox(parent, values=values, state="readonly", width=width, font=(FONT, self.fs(11)))
        c.set(value)
        return c

    def textbox(self, parent, height=5, width=60):
        return tk.Text(parent, height=height, width=width, font=(FONT, self.fs(11)), relief="solid", bd=1,
                       bg="#FFFFFF", fg="#000000", insertbackground="#000000", wrap="word")

    def check(self, parent, text, var, command=None):
        T = self.T
        return tk.Checkbutton(parent, text=text, variable=var, command=command, bg=parent["bg"], fg=T["text"],
                              selectcolor="#FFFFFF" if T is NORMAL else "#000000",
                              activebackground=parent["bg"], activeforeground=T["text"],
                              font=(FONT, self.fs(11)), anchor="w", cursor="hand2")

    def radio(self, parent, text, var, value):
        T = self.T
        return tk.Radiobutton(parent, text=text, variable=var, value=value, bg=parent["bg"], fg=T["text"],
                              selectcolor="#FFFFFF" if T is NORMAL else "#000000", activebackground=parent["bg"],
                              activeforeground=T["text"], font=(FONT, self.fs(11)), cursor="hand2")

    def badge(self, parent, text, color):
        return tk.Label(parent, text=text, bg=color, fg="#FFFFFF" if self.T is NORMAL else "#000000",
                        font=(FONT, self.fs(9), "bold"), padx=8, pady=2)

    def bar(self, parent, pct, color, width=260):
        c = tk.Canvas(parent, width=width, height=14, bg=parent["bg"], highlightthickness=0)
        c.create_rectangle(0, 2, width, 12, fill=self.T["pale"], outline=self.T["border"])
        c.create_rectangle(0, 2, width * pct / 100, 12, fill=color, outline=color)
        return c

    def error_label(self, parent):
        return self.label(parent, "", 10, True, self.T["bad"])

    def info(self, title, msg):
        messagebox.showinfo(title, msg, parent=self)

    def save(self):
        try:
            save_data(self.data)
            return True
        except OSError as exc:
            messagebox.showerror("Save failed", f"Could not write {DATA_FILE}\n{exc}", parent=self)
            return False

    def first_name(self):
        return (self.data["profile"]["name"].split() or ["Ahmed"])[0]

    def route(self, rid):
        return next(r for r in ROUTES if r["id"] == rid)

    def stat_tile(self, parent, value, caption, side="left"):
        c = self.card(parent, fill="both", side=side, padx=5, expand=True)
        self.label(c, value, 20, True, self.T["primary"]).pack(anchor="w")
        self.label(c, caption, 10, color=self.T["muted"]).pack(anchor="w")

    # ==================== SCREEN 1: WELCOME / SIGN IN =====================
    def s_welcome(self, p):
        T = self.T
        wrap = tk.Frame(p, bg=T["bg"])
        wrap.pack(pady=30)
        self.label(wrap, "TripWise", 40, True, T["primary"]).pack()
        self.label(wrap, "Compare City Bus, Orange Line Metro and Careem\nfor your daily commute in Lahore.",
                   13, color=T["muted"]).pack(pady=(4, 24))
        c = self.card(wrap, fill="none")
        box = tk.Frame(c, bg=T["card"], width=380)
        box.pack(padx=40, pady=10)
        self.btn(box, "Get Started", lambda: self.show("create"), "primary", 13).pack(fill="x", pady=5)
        self.btn(box, "Sign In (demo user: Ahmed)", self.demo_sign_in, "secondary", 12).pack(fill="x", pady=5)
        self.label(box, "---------- OR ----------", 10, color=T["muted"]).pack(pady=8)
        for nm in ("Google", "Facebook"):
            self.btn(box, f"Continue with {nm}", self.social, "secondary", 11).pack(fill="x", pady=4)
        tk.Frame(box, height=8, bg=T["card"]).pack()
        self.btn(box, "Create account", lambda: self.show("create"), "chip", 11).pack(fill="x", pady=4)
        self.label(wrap, "Prototype: sign-in is a demo, no real authentication.", 10, color=T["muted"]).pack(pady=12)

    def social(self):
        self.info("Social sign-in", "Social sign-in is simulated in this prototype.")

    def demo_sign_in(self):
        self.data["signed_up"] = True
        self.save()
        self.show("home", reset=True)

    # ==================== SCREEN 2: CREATE ACCOUNT ========================
    def s_create(self, p):
        T = self.T
        self.header(p, "Create account", "Your details are saved on this computer only.")
        c = self.card(p, fill="none")
        self.f = {}
        for key, lab, show in (("name", "Full Name", None), ("email", "Email Address", None),
                               ("password", "Password (min 8 characters)", "*"), ("home", "Home Area / Stop", None)):
            self.label(c, lab, 11, True).pack(anchor="w", pady=(8, 2))
            self.f[key] = self.entry(c, "", 40, show)
            self.f[key].pack(anchor="w", ipady=5)
        self.remember = tk.BooleanVar(value=True)
        self.check(c, "Remember me", self.remember).pack(anchor="w", pady=8)
        self.err = self.error_label(c)
        self.err.pack(anchor="w")
        row = tk.Frame(c, bg=T["card"])
        row.pack(anchor="w", pady=8)
        self.btn(row, "Create account", self.submit_create).pack(side="left")
        self.btn(row, "Cancel", lambda: self.show("welcome", reset=True), "secondary").pack(side="left", padx=8)

    def submit_create(self):
        name, email = self.f["name"].get().strip(), self.f["email"].get().strip()
        pw, home = self.f["password"].get(), self.f["home"].get().strip()
        errors = []
        if not name:
            errors.append("Full name is required.")
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
            errors.append("Enter a valid email (e.g. name@example.com).")
        if len(pw) < 8:
            errors.append("Password must be at least 8 characters.")
        if not home:
            errors.append("Home area / stop is required.")
        if errors:
            self.err.configure(text="\n".join(errors))
            return
        self.data["profile"].update(name=name, email=email, home_area=home)  # password is never stored
        self.data["signed_up"] = True
        if self.save():
            self.show("prefs")

    # ==================== SCREEN 3: PREFERENCES ===========================
    def s_prefs(self, p):
        T = self.T
        pr = self.data["preferences"]
        self.header(p, "Set your preferences", "Tell TripWise how you travel.", back=False)
        c = self.card(p, fill="none")
        self.label(c, "I am a...", 12, True).pack(anchor="w")
        self.ut = tk.StringVar(value=pr["user_type"])
        row = tk.Frame(c, bg=T["card"])
        row.pack(anchor="w", pady=4)
        for v in ("Student", "Worker", "Other"):
            self.radio(row, v, self.ut, v).pack(side="left", padx=(0, 16))
        self.label(c, "Preferred transport", 12, True).pack(anchor="w", pady=(10, 2))
        self.pm = self.combo(c, ["City Bus", "Orange Line Metro", "Car", "Multi-modal Mix"], pr["mode"])
        self.pm.pack(anchor="w", ipady=3)
        self.acc = tk.BooleanVar(value=pr["accessibility_needs"])
        self.voi = tk.BooleanVar(value=pr["voice_guidance"])
        self.hc = tk.BooleanVar(value=pr["high_contrast"])
        for txt, var in (("Accessibility needs", self.acc), ("Voice guidance", self.voi), ("High contrast", self.hc)):
            self.check(c, txt, var).pack(anchor="w", pady=2)
        self.btn(c, "Continue", self.submit_prefs).pack(anchor="w", pady=12)

    def submit_prefs(self):
        self.data["preferences"].update(user_type=self.ut.get(), mode=self.pm.get(),
                                        accessibility_needs=self.acc.get(), voice_guidance=self.voi.get(),
                                        high_contrast=self.hc.get())
        self.data["profile"].update(user_type=self.ut.get(), preferred_mode=self.pm.get())
        self.data["settings"].update(voice=self.voi.get(), high_contrast=self.hc.get())
        if self.save():
            self.build_shell()
            self.show("home", reset=True)

    # ==================== SCREEN 4: HOME ==================================
    def s_home(self, p):
        T = self.T
        self.label(p, f"HI, {self.first_name()}", 28, True, T["navy"]).pack(anchor="w")
        self.label(p, "Where to today?  (sample data - not live)", 11, color=T["muted"]).pack(anchor="w", pady=(0, 10))
        c = self.card(p)
        row = tk.Frame(c, bg=T["card"])
        row.pack(fill="x")
        self.home_dest = self.entry(row, "", 40)
        self.home_dest.pack(side="left", ipady=6)
        self.btn(row, "Search routes", self.home_search).pack(side="left", padx=10)
        chips = tk.Frame(c, bg=T["card"])
        chips.pack(anchor="w", pady=(10, 0))
        self.label(chips, "Saved stops:", 10, color=T["muted"]).pack(side="left", padx=(0, 8))
        for short, full in SAVED_STOPS:
            self.btn(chips, short, lambda f=full: (self.home_dest.delete(0, "end"), self.home_dest.insert(0, f)),
                     "chip", 10).pack(side="left", padx=3)
        grid = tk.Frame(p, bg=T["bg"])
        grid.pack(fill="x")
        left = tk.Frame(grid, bg=T["bg"])
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        right = tk.Frame(grid, bg=T["bg"])
        right.pack(side="left", fill="both", expand=True, padx=(8, 0))
        c = self.card(left)
        self.label(c, "SAVED ROUTE", 10, True, T["muted"]).pack(anchor="w")
        self.label(c, "Home -> FAST-NUCES  .  22 min", 15, True).pack(anchor="w", pady=4)
        self.btn(c, "Open in planner", lambda: self.show("planner"), "secondary", 10).pack(anchor="w")
        c = self.card(left)
        self.label(c, "SMART ALERT", 10, True, T["warn"]).pack(anchor="w")
        self.label(c, "B-17 delayed 8 min  .  Ferozepur Road congestion", 12).pack(anchor="w", pady=4)
        self.btn(c, "View alerts", lambda: self.show("alerts"), "secondary", 10).pack(anchor="w")
        c = self.card(right)
        self.label(c, "ML INSIGHT (sample)", 10, True, T["primary"]).pack(anchor="w")
        self.label(c, "Metro is your most reliable option this morning: 87% confidence.", 12, wraplength=380).pack(anchor="w", pady=4)
        c = self.card(right)
        self.label(c, "MONTHLY SAVINGS", 10, True, T["ok"]).pack(anchor="w")
        self.label(c, "Rs 8,500", 22, True, T["ok"]).pack(anchor="w")
        self.label(c, "Metro vs Careem (illustrative)", 10, color=T["muted"]).pack(anchor="w")
        c = self.card(p)
        self.label(c, "WEATHER", 10, True, T["muted"]).pack(anchor="w")
        self.label(c, "Rain expected 5 PM  -  Metro recommended", 13, True).pack(anchor="w", pady=4)
        row = tk.Frame(p, bg=T["bg"])
        row.pack(anchor="w", pady=8)
        for txt, tgt in (("Scenario planning", "scenario"), ("Analytics", "analytics"), ("Lifetime tracker", "lifetime"),
                         ("Accessibility", "access")):
            self.btn(row, txt, lambda t=tgt: self.show(t), "chip", 10).pack(side="left", padx=(0, 6))

    def home_search(self):
        self.st["origin"] = "Johar Town"
        dest = self.home_dest.get().strip()
        if not dest:
            self.info("Search", "Please enter a destination first.")
            return
        self.st["dest"] = dest
        self.show("planner")

    # ==================== SCREEN 5: ROUTE PLANNER =========================
    def canon(self, text):
        return PLACES.get(text.strip().lower())

    def s_planner(self, p):
        T = self.T
        st = self.st
        self.header(p, "Route planner", "Today . Now . 1 passenger")
        c = self.card(p)
        row = tk.Frame(c, bg=T["card"])
        row.pack(fill="x")
        for lab, key in (("From", "origin"), ("To", "dest")):
            col = tk.Frame(row, bg=T["card"])
            col.pack(side="left", padx=(0, 14))
            self.label(col, lab, 10, True, T["muted"]).pack(anchor="w")
            e = self.entry(col, st[key], 26)
            e.pack(ipady=5)
            setattr(self, "pl_" + key, e)
        col = tk.Frame(row, bg=T["card"])
        col.pack(side="left", anchor="s")
        self.btn(col, "Search", self.do_search).pack()
        self.pl_err = self.error_label(c)
        self.pl_err.pack(anchor="w", pady=(6, 0))
        self.label(c, "Sort:", 10, True, T["muted"]).pack(anchor="w", pady=(8, 2))
        self.segmented(c, ["Fastest", "Cheapest", "Fewest transfers"], st["sort"], self.set_sort).pack(anchor="w")
        self.label(c, "Mode:", 10, True, T["muted"]).pack(anchor="w", pady=(8, 2))
        self.segmented(c, ["ALL", "BUS", "CAR", "METRO"], st["filter"], self.set_filter).pack(anchor="w")
        o, d = self.canon(st["origin"]), self.canon(st["dest"])
        if not st["origin"].strip() or not st["dest"].strip():
            self.empty(p, "Enter both an origin and a destination, then press Search.")
            return
        if not o or not d or o == d:
            msg = ("Origin and destination must be different places." if o and d else
                   "No routes found for these locations in the sample data.")
            self.empty(p, msg + "\nTry: Johar Town, FAST-NUCES, Gulberg, Mall Road, Library, Model Town.")
            return
        routes = [r for r in ROUTES if st["filter"] in ("ALL", r["mode"])]
        key = {"Fastest": lambda r: r["minutes"], "Cheapest": lambda r: r["fare"],
               "Fewest transfers": lambda r: (r["transfers"], r["minutes"])}[st["sort"]]
        routes.sort(key=key)
        self.label(p, f"{o}  ->  {d}", 15, True, T["navy"]).pack(anchor="w", pady=(10, 4))
        if not routes:
            self.empty(p, f"No {st['filter']} routes for this trip. Choose ALL to see every option.")
        for r in routes:
            self.route_card(p, r)
        row = tk.Frame(p, bg=T["bg"])
        row.pack(anchor="w", pady=10)
        self.btn(row, "Compare fares", lambda: self.show("compare")).pack(side="left")
        self.label(p, "Sample routes and ML confidence are illustrative.", 10, color=T["muted"]).pack(anchor="w")

    def empty(self, p, msg):
        c = self.card(p)
        self.label(c, msg, 12, color=self.T["muted"], wraplength=700).pack(anchor="w")

    def route_card(self, p, r):
        T = self.T
        best = r["id"] == BEST_ID
        c = self.card(p, bg=T["pale"] if best else T["card"])
        row = tk.Frame(c, bg=c["bg"])
        row.pack(fill="x")
        self.label(row, r["name"], 14, True, bg=c["bg"]).pack(side="left")
        self.badge(row, r["mode"], T["primary"]).pack(side="left", padx=8)
        if best:
            self.badge(row, "BEST", T["ok"]).pack(side="left")
        sc = T["bad"] if "Delayed" in r["status"] else (T["ok"] if best else T["muted"])
        self.label(row, r["status"], 10, True, sc, bg=c["bg"]).pack(side="right")
        info = f"Rs {r['fare']}   .   {r['minutes']} min   .   {r['transfers']} transfer(s)   .   wait {r['wait']} min"
        self.label(c, info, 12, bg=c["bg"]).pack(anchor="w", pady=4)
        row = tk.Frame(c, bg=c["bg"])
        row.pack(fill="x")
        self.label(row, f"Confidence {r['confidence']}%", 10, True, bg=c["bg"]).pack(side="left", padx=(0, 8))
        self.bar(row, r["confidence"], T["ok"] if r["confidence"] >= 75 else T["warn"], 180).pack(side="left")
        self.btn(row, "Details", lambda i=r["id"]: self.open_detail(i), "secondary", 10).pack(side="right")

    def _read_planner(self):
        self.st["origin"] = self.pl_origin.get()
        self.st["dest"] = self.pl_dest.get()

    def do_search(self):
        self._read_planner()
        if not self.st["origin"].strip() or not self.st["dest"].strip():
            self.pl_err.configure(text="Both origin and destination are required.")
            return
        self.show("planner", push=False)

    def set_sort(self, v):
        self._read_planner()
        self.st["sort"] = v
        self.show("planner", push=False)

    def set_filter(self, v):
        self._read_planner()
        self.st["filter"] = v
        self.show("planner", push=False)

    def open_detail(self, rid):
        self.st["detail"] = rid
        self.show("detail")

    # ==================== SCREEN 6: FARE COMPARE OVERVIEW =================
    def s_compare(self, p):
        T = self.T
        self.header(p, "Fare comparison", "Johar Town -> FAST-NUCES  (sample data)")
        row = tk.Frame(p, bg=T["bg"])
        row.pack(fill="x")
        for r in ROUTES:
            best = r["id"] == BEST_ID
            c = self.card(row, fill="both", side="left", padx=5, expand=True, bg=T["pale"] if best else T["card"])
            top = tk.Frame(c, bg=c["bg"])
            top.pack(fill="x")
            self.label(top, r["name"].replace("Orange Line ", ""), 13, True, bg=c["bg"]).pack(side="left")
            if best:
                self.badge(top, "BEST", T["ok"]).pack(side="right")
            self.label(c, f"Rs {r['fare']}", 24, True, T["primary"], bg=c["bg"]).pack(anchor="w", pady=(8, 0))
            self.label(c, f"{r['minutes']} min", 13, bg=c["bg"]).pack(anchor="w")
            self.label(c, f"{r['transfers']} transfer(s)", 11, color=T["muted"], bg=c["bg"]).pack(anchor="w")
            self.btn(c, f"Select {r['mode'].title()}", lambda i=r["id"]: self.open_detail(i),
                     "primary" if best else "secondary", 10).pack(anchor="w", pady=(10, 0))
        c = self.card(p)
        self.label(c, "HISTORY", 10, True, T["muted"]).pack(anchor="w")
        self.label(c, "Metro historical average 24 min  vs  sample current 22 min", 12).pack(anchor="w", pady=3)
        self.label(c, "Alert: B-17 delayed 8 min", 12, True, T["warn"]).pack(anchor="w")
        self.label(c, "Monthly savings: Rs 8,500 (Metro vs Careem)", 12, True, T["ok"]).pack(anchor="w", pady=3)

    # ==================== SCREEN 7: FARE COMPARE DETAIL ===================
    def s_detail(self, p):
        T = self.T
        r = self.route(self.st["detail"])
        self.header(p, f"{r['name']} - detail", "Confidence values are illustrative (no ML model running)")
        c = self.card(p)
        top = tk.Frame(c, bg=T["card"])
        top.pack(fill="x")
        self.label(top, r["name"], 16, True).pack(side="left")
        if r["id"] == BEST_ID:
            self.badge(top, "BEST", T["ok"]).pack(side="left", padx=8)
        self.label(c, f"Cost Rs {r['fare']}   .   Time {r['minutes']} min   .   Transfers {r['transfers']}   .   Wait {r['wait']} min",
                   12).pack(anchor="w", pady=6)
        self.label(c, "CONFIDENCE BY OPTION", 10, True, T["muted"]).pack(anchor="w", pady=(8, 2))
        for x in sorted(ROUTES, key=lambda z: -z["confidence"]):
            row = tk.Frame(c, bg=T["card"])
            row.pack(fill="x", pady=2)
            self.label(row, x["name"], 11, width=24).pack(side="left")
            self.bar(row, x["confidence"], T["ok"] if x["id"] == BEST_ID else T["primary"], 280).pack(side="left", padx=8)
            self.label(row, f"{x['confidence']}%", 11, True).pack(side="left")
        row = tk.Frame(p, bg=T["bg"])
        row.pack(fill="x")
        self.stat_tile(row, "Rs 8,500", "Monthly savings")
        self.stat_tile(row, "1.2 kg", "CO2 saved (this comparison)")
        self.stat_tile(row, "312", "Session trips")
        self.stat_tile(row, "2,847 km", "Lifetime distance")
        sel = self.data["selected_route"]
        if sel:
            self.label(p, f"Currently selected route: {self.route(sel)['name']}", 11, True, T["ok"]).pack(anchor="w", pady=(8, 0))
        self.btn(p, "Select this route", lambda: self.select_route(r)).pack(anchor="w", pady=10)

    def select_route(self, r):
        self.data["selected_route"] = r["id"]
        if self.save():
            self.info("Route selected", f"{r['name']} selected.\nRs {r['fare']} . {r['minutes']} min . "
                                         f"{r['confidence']}% confidence (sample).")
            self.show("detail", push=False)

    # ==================== SCREEN 8: LIVE TRACKING =========================
    def s_tracking(self, p):
        T = self.T
        st = self.st
        top = tk.Frame(p, bg=T["bg"])
        top.pack(fill="x")
        self.label(top, "Live tracking", 22, True, T["navy"]).pack(side="left")
        self.badge(top, "LIVE", T["ok"]).pack(side="left", padx=10)
        self.label(top, "Sample data - synced 12 s ago (simulated)", 10, color=T["muted"]).pack(side="left")
        c = self.card(p)
        self.cv = tk.Canvas(c, width=860, height=150, bg=T["pale"], highlightthickness=0)
        self.cv.pack()
        stops = ["Johar Town", "Thokar", "Ferozepur Rd", "Gulberg", "FAST-NUCES"]
        self.xs = [60 + i * 185 for i in range(5)]
        self.cv.create_line(self.xs[0], 70, self.xs[-1], 70, fill=T["primary"], width=6)
        for x, s in zip(self.xs, stops):
            self.cv.create_oval(x - 9, 61, x + 9, 79, fill=T["card"], outline=T["primary"], width=3)
            self.cv.create_text(x, 100, text=s, fill=T["text"], font=(FONT, self.fs(9)))
        self.cv.create_text(430, 135, text="Illustrative route - not live GPS", fill=T["muted"], font=(FONT, self.fs(9)))
        self.bus = self.cv.create_rectangle(0, 0, 0, 0, fill=T["warn"], outline=T["text"])
        self.bus_t = 0.18
        self.place_bus()
        if not self.data["settings"]["reduced_motion"]:
            self.animate()
        c = self.card(p)
        self.label(c, "B-17  .  3 min away", 16, True).pack(anchor="w")
        self.label(c, "FAST-NUCES ETA 9:58 AM  .  17 min", 13).pack(anchor="w", pady=3)
        self.label(c, "System status: All Clear", 12, True, T["ok"]).pack(anchor="w")
        self.n_var = tk.BooleanVar(value=st["tr_notify"])
        self.s_var = tk.BooleanVar(value=st["tr_share"])
        self.check(c, "Notify me when the bus is 1 stop away", self.n_var,
                   lambda: st.__setitem__("tr_notify", self.n_var.get())).pack(anchor="w", pady=(8, 0))
        self.check(c, "Share live status (simulated)", self.s_var,
                   lambda: st.__setitem__("tr_share", self.s_var.get())).pack(anchor="w")
        row = tk.Frame(p, bg=T["bg"])
        row.pack(anchor="w", pady=6)
        self.btn(row, "Share", self.share_trip).pack(side="left", padx=(0, 8))
        self.btn(row, "Report an issue", lambda: self.show("report"), "dangerline").pack(side="left")
        self.label(p, "More in Tracker", 13, True, T["navy"]).pack(anchor="w", pady=(14, 4))
        row = tk.Frame(p, bg=T["bg"])
        row.pack(anchor="w")
        for txt, tgt in (("Smart alerts", "alerts"), ("Lifetime tracker", "lifetime"), ("Analytics", "analytics"),
                         ("Scenario planning", "scenario")):
            self.btn(row, txt, lambda t=tgt: self.show(t), "chip", 10).pack(side="left", padx=(0, 6))

    def place_bus(self):
        x = self.xs[0] + (self.xs[-1] - self.xs[0]) * self.bus_t
        self.cv.coords(self.bus, x - 16, 56, x + 16, 84)

    def animate(self):
        self.bus_t = (self.bus_t + 0.004) % 1
        self.place_bus()
        self._anim = self.after(120, self.animate)

    def share_trip(self):
        text = "TripWise: B-17 is 3 min away, ETA FAST-NUCES 9:58 AM (sample data)."
        self.clipboard_clear()
        self.clipboard_append(text)
        self.info("Share", "Trip summary copied to clipboard:\n\n" + text)

    # ==================== SCREEN 9: SMART ALERTS ==========================
    def s_alerts(self, p):
        T = self.T
        self.header(p, "Smart alerts", "Sample alerts - not crowdsourced live")
        self.segmented(p, ["ALL", "Delays", "Reminders", "ML"], self.st["alert_filter"], self.set_alert_filter).pack(anchor="w", pady=6)
        shown = [a for a in ALERTS if self.st["alert_filter"] in ("ALL", a["cat"])]
        if not shown:
            self.empty(p, "No alerts in this category.")
        for a in shown:
            c = self.card(p)
            row = tk.Frame(c, bg=T["card"])
            row.pack(fill="x")
            self.label(row, a["title"], 13, True).pack(side="left")
            self.badge(row, a["cat"], T["primary"]).pack(side="left", padx=8)
            self.label(row, a["time"], 10, color=T["muted"]).pack(side="right")
            self.label(c, a["detail"], 11).pack(anchor="w", pady=3)
            if a["confirms"]:
                self.label(c, f"{a['confirms']} riders confirmed", 10, color=T["muted"]).pack(anchor="w")
        self.btn(p, "Report an issue", lambda: self.show("report"), "dangerline").pack(anchor="w", pady=10)

    def set_alert_filter(self, v):
        self.st["alert_filter"] = v
        self.show("alerts", push=False)

    # ==================== SCREEN 10: REPORT ISSUE =========================
    def s_report(self, p):
        T = self.T
        self.header(p, "Report an issue", "Saved locally only - nothing is sent to a server")
        c = self.card(p)
        self.label(c, "Issue type", 11, True).pack(anchor="w")
        self.r_type = self.combo(c, ["Select..."] + ISSUE_TYPES, "Select...")
        self.r_type.pack(anchor="w", pady=(2, 8), ipady=3)
        self.label(c, "Route / stop", 11, True).pack(anchor="w")
        self.r_where = self.combo(c, WHERE_OPTIONS, WHERE_OPTIONS[0])
        self.r_where.pack(anchor="w", pady=(2, 8), ipady=3)
        self.label(c, "Description", 11, True).pack(anchor="w")
        self.r_text = self.textbox(c, 4, 60)
        self.r_text.pack(anchor="w", pady=2)
        self.r_err = self.error_label(c)
        self.r_err.pack(anchor="w")
        self.btn(c, "Submit report", self.submit_report).pack(anchor="w", pady=8)
        self.label(p, "Recent reports", 14, True, T["navy"]).pack(anchor="w", pady=(10, 2))
        reports = (self.data["reports"][::-1] + SEED_REPORTS)[:6]
        if not reports:
            self.empty(p, "No reports yet.")
        for r in reports:
            cc = self.card(p, pady=3)
            self.label(cc, f"{r['type']}  .  {r['where']}", 12, True).pack(anchor="w")
            self.label(cc, r["text"], 11).pack(anchor="w")
            self.label(cc, r["time"], 9, color=T["muted"]).pack(anchor="w")

    def submit_report(self):
        typ, text = self.r_type.get(), self.r_text.get("1.0", "end").strip()
        if typ == "Select...":
            self.r_err.configure(text="Please choose an issue type.")
            return
        if len(text) < 5:
            self.r_err.configure(text="Please describe the issue (at least 5 characters).")
            return
        self.data["reports"].append({"type": typ, "where": self.r_where.get(), "text": text,
                                     "time": datetime.now().strftime("%d %b %H:%M")})
        if self.save():
            self.info("Report submitted", "Thank you! Your report was added to Recent Reports (local only).")
            self.show("report", push=False)

    # ==================== SCREEN 11: LIFETIME TRACKER =====================
    def s_lifetime(self, p):
        T = self.T
        self.header(p, "Lifetime tracker", "Illustrative sample statistics (demo filters)")
        self.segmented(p, list(LIFETIME), self.st["period"], lambda v: self.set_state("period", v, "lifetime")).pack(anchor="w", pady=4)
        self.segmented(p, ["All modes", "Metro", "Bus", "Careem"], self.st["mode_filter"],
                       lambda v: self.set_state("mode_filter", v, "lifetime")).pack(anchor="w", pady=4)
        km, trips, hrs, spend, co2, avg = LIFETIME[self.st["period"]]
        if self.st["period"] == "All Time":
            trips = self.data["trips"]
        if self.st["mode_filter"] != "All modes":
            self.label(p, f"Demo filter: {self.st['mode_filter']} - figures shown are for all modes.", 10, color=T["warn"]).pack(anchor="w")
        if trips == 0:
            self.empty(p, "Trip history is empty. Use 'Privacy & Data' or restart the demo to restore sample data.")
        row = tk.Frame(p, bg=T["bg"])
        row.pack(fill="x", pady=4)
        self.stat_tile(row, f"{km:,} km", "Distance")
        self.stat_tile(row, f"{trips}", "Trips")
        self.stat_tile(row, f"{hrs} hours", "Total commute time")
        row = tk.Frame(p, bg=T["bg"])
        row.pack(fill="x")
        self.stat_tile(row, f"Rs {spend:,}", "Total spent")
        self.stat_tile(row, f"{co2:,} g", "CO2 saved")
        self.stat_tile(row, f"{avg} min", "Average commute")
        c = self.card(p)
        self.label(c, "Busiest day: Tuesday   .   Average departure: 8:24 AM", 12, True).pack(anchor="w")
        self.btn(p, "View analytics", lambda: self.show("analytics")).pack(anchor="w", pady=8)

    def set_state(self, key, val, screen):
        self.st[key] = val
        self.show(screen, push=False)

    # ==================== SCREEN 12: ANALYTICS ============================
    def s_analytics(self, p):
        T = self.T
        self.header(p, "Analytics", "Charts drawn from fixed sample data")
        per = self.st["an_period"]
        self.segmented(p, ["This Month", "3 Months", "6 Months", "All Time"], per, lambda v: self.set_state("an_period", v, "analytics")).pack(anchor="w", pady=4)
        weeks = {"This Month": 4, "3 Months": 8, "6 Months": 8, "All Time": 8}[per]
        months = {"This Month": 1, "3 Months": 3, "6 Months": 6, "All Time": 6}[per]
        row = tk.Frame(p, bg=T["bg"])
        row.pack(fill="x")
        # heatmap
        c = self.card(row, fill="both", side="left", padx=(0, 6), expand=True)
        self.label(c, f"Commute heatmap ({weeks} weeks)", 12, True).pack(anchor="w")
        cv = tk.Canvas(c, width=330, height=weeks * 22 + 30, bg=T["card"], highlightthickness=0)
        cv.pack(anchor="w", pady=4)
        for d, name in enumerate("MTWTFSS"):
            cv.create_text(40 + d * 38, 8, text=name, fill=T["muted"], font=(FONT, self.fs(9)))
        for w, wk in enumerate(HEATMAP[-weeks:]):
            cv.create_text(12, 28 + w * 22, text=f"W{w + 1}", fill=T["muted"], font=(FONT, self.fs(8)))
            for d, v in enumerate(wk):
                shade = ["#EFF6FF", "#BFDBFE", "#93C5FD", "#60A5FA", "#2563EB", "#1E3A8A"][min(v, 5)]
                if self.T is CONTRAST:
                    shade = ["#222222", "#554400", "#887700", "#BBAA00", "#EECC00", "#FFD400"][min(v, 5)]
                cv.create_rectangle(26 + d * 38, 18 + w * 22, 56 + d * 38, 36 + w * 22, fill=shade, outline=T["border"])
                cv.create_text(41 + d * 38, 27 + w * 22, text=str(v), fill="#000000" if v < 4 else "#FFFFFF", font=(FONT, self.fs(8)))
        # time of day
        c = self.card(row, fill="both", side="left", padx=(6, 0), expand=True)
        self.label(c, "Time-of-day distribution (trips)", 12, True).pack(anchor="w")
        cv = tk.Canvas(c, width=380, height=190, bg=T["card"], highlightthickness=0)
        cv.pack(anchor="w", pady=4)
        mx = max(HOURLY.values())
        for i, (h, v) in enumerate(HOURLY.items()):
            x = 12 + i * 24
            hh = v / mx * 140
            cv.create_rectangle(x, 160 - hh, x + 18, 160, fill=T["primary"], outline=T["primary"])
            cv.create_text(x + 9, 172, text=str(h), fill=T["muted"], font=(FONT, self.fs(8)))
            cv.create_text(x + 9, 152 - hh, text=str(v), fill=T["text"], font=(FONT, self.fs(8)))
        row = tk.Frame(p, bg=T["bg"])
        row.pack(fill="x")
        c = self.card(row, fill="both", side="left", padx=(0, 6), expand=True)
        self.label(c, "Mode breakdown", 12, True).pack(anchor="w", pady=(0, 4))
        for nm, pct, col in MODE_SPLIT:
            r2 = tk.Frame(c, bg=T["card"])
            r2.pack(fill="x", pady=2)
            self.label(r2, f"{nm}  {pct}%", 11, width=12).pack(side="left")
            self.bar(r2, pct, col if self.T is NORMAL else T["primary"], 200).pack(side="left")
        c = self.card(row, fill="both", side="left", padx=(6, 0), expand=True)
        self.label(c, "Monthly trips", 12, True).pack(anchor="w")
        cv = tk.Canvas(c, width=380, height=170, bg=T["card"], highlightthickness=0)
        cv.pack(anchor="w", pady=4)
        data = MONTHLY[-months:]
        mx = max(v for _, v in data)
        for i, (m, v) in enumerate(data):
            x = 20 + i * 60
            hh = v / mx * 110
            cv.create_rectangle(x, 130 - hh, x + 40, 130, fill=T["primary"], outline=T["primary"])
            cv.create_text(x + 20, 120 - hh, text=str(v), fill=T["text"], font=(FONT, self.fs(9), "bold"))
            cv.create_text(x + 20, 145, text=m, fill=T["muted"], font=(FONT, self.fs(9)))
        c = self.card(p, bg=T["pale"])
        self.label(c, "ML INSIGHT (sample, not a trained model)", 10, True, T["primary"], bg=T["pale"]).pack(anchor="w")
        self.label(c, "Your busiest windows are 8-9 AM and 5-6 PM. Leaving 15 minutes earlier could reduce wait by 23%.",
                   12, wraplength=800, bg=T["pale"]).pack(anchor="w", pady=3)
        self.btn(c, "Try in Scenario planning", lambda: self.show("scenario"), "secondary", 10).pack(anchor="w")

    # ==================== SCREEN 13: SCENARIO PLANNING ====================
    def s_scenario(self, p):
        T = self.T
        self.header(p, "Scenario planning", "Deterministic sample lookup - not a predictive model")
        sv = self.data["scenario"] or {"time": "8:00 AM", "traffic": "Normal", "mode": "Metro"}
        c = self.card(p)
        row = tk.Frame(c, bg=T["card"])
        row.pack(anchor="w")
        self.sc = {}
        for key, lab, vals in (("time", "Departure time", SCEN_TIMES), ("traffic", "Traffic", SCEN_TRAFFIC), ("mode", "Mode", SCEN_MODES)):
            col = tk.Frame(row, bg=T["card"])
            col.pack(side="left", padx=(0, 14))
            self.label(col, lab, 10, True, T["muted"]).pack(anchor="w")
            self.sc[key] = self.combo(col, vals, sv[key], 14)
            self.sc[key].pack(ipady=3)
        self.btn(c, "Calculate", self.calc_scenario).pack(anchor="w", pady=10)
        self.sc_out = tk.Frame(c, bg=T["card"])
        self.sc_out.pack(anchor="w", fill="x")
        if self.st["scen"]:
            self.render_scen()

    def calc_scenario(self):
        s = {k: v.get() for k, v in self.sc.items()}
        s["minutes"], s["conf"] = scenario_lookup(s["time"], s["traffic"], s["mode"])
        self.st["scen"] = s
        self.render_scen()

    def render_scen(self):
        T = self.T
        for w in self.sc_out.winfo_children():
            w.destroy()
        s = self.st["scen"]
        self.label(self.sc_out, f"{s['mode']} . {s['time']} . {s['traffic']}", 12, color=T["muted"]).pack(anchor="w")
        self.label(self.sc_out, f"{s['minutes']} min  .  {s['conf']}% confidence", 22, True, T["primary"]).pack(anchor="w", pady=4)
        row = tk.Frame(self.sc_out, bg=T["card"])
        row.pack(anchor="w")
        self.btn(row, "Apply", self.apply_scenario).pack(side="left", padx=(0, 8))
        self.btn(row, "Save preferences", self.save_scenario, "secondary").pack(side="left")

    def apply_scenario(self):
        s = self.st["scen"]
        self.data["scenario"] = {k: s[k] for k in ("time", "traffic", "mode")}
        if self.save():
            self.info("Scenario applied", f"Scenario applied: {s['mode']} at {s['time']} ({s['traffic']}).")

    def save_scenario(self):
        s = self.st["scen"]
        self.data["scenario"] = {k: s[k] for k in ("time", "traffic", "mode")}
        self.data["preferences"]["mode"] = {"Metro": "Orange Line Metro", "Bus": "City Bus", "Mix": "Multi-modal Mix"}[s["mode"]]
        if self.save():
            self.info("Saved", "Scenario saved to your preferences.")

    # ==================== SCREEN 14: ACCESSIBILITY ========================
    def s_access(self, p):
        T = self.T
        s = self.data["settings"]
        self.header(p, "Accessibility", "Changes apply when you press Save")
        c = self.card(p)
        self.av = {k: tk.BooleanVar(value=s[k]) for k in ("voice", "high_contrast", "large_text", "reduced_motion")}
        self.check(c, "Voice guidance", self.av["voice"]).pack(anchor="w", pady=3)
        row = tk.Frame(c, bg=T["card"])
        row.pack(anchor="w", pady=3)
        self.label(row, "Speech rate", 11).pack(side="left", padx=(0, 10))
        self.rate = self.combo(row, ["Slow", "Normal", "Fast"], s["speech_rate"], 12)
        self.rate.pack(side="left")
        for k, txt in (("high_contrast", "High contrast"), ("large_text", "Large text"), ("reduced_motion", "Reduced motion")):
            self.check(c, txt, self.av[k]).pack(anchor="w", pady=3)
        row = tk.Frame(c, bg=T["card"])
        row.pack(anchor="w", pady=3)
        self.label(row, "Cognitive load", 11).pack(side="left", padx=(0, 10))
        self.cog = self.combo(row, ["Simplified", "Standard", "Advanced"], s["cognitive"], 14)
        self.cog.pack(side="left")
        self.btn(c, "Save settings", self.save_access).pack(anchor="w", pady=12)

    def save_access(self):
        self.data["settings"].update({k: v.get() for k, v in self.av.items()})
        self.data["settings"].update(speech_rate=self.rate.get(), cognitive=self.cog.get())
        if self.save():
            self.build_shell()
            self.show("access", push=False)
            self.info("Saved", "Accessibility settings saved.")

    # ==================== SCREEN 15: PROFILE ==============================
    def s_profile(self, p):
        T = self.T
        pr = self.data["profile"]
        s = self.data["settings"]
        self.header(p, "Profile", back=False)
        c = self.card(p)
        self.label(c, pr["name"], 20, True, T["navy"]).pack(anchor="w")
        self.label(c, f"{pr['email']}  .  {pr['phone']}", 11, color=T["muted"]).pack(anchor="w")
        self.label(c, f"Member since {pr['member_since']}  .  {pr['user_type']}", 11, color=T["muted"]).pack(anchor="w")
        row = tk.Frame(p, bg=T["bg"])
        row.pack(fill="x")
        self.stat_tile(row, str(self.data["trips"]), "Trips")
        self.stat_tile(row, "2,847 km", "Distance")
        self.stat_tile(row, "4.2 / 25 MB", "Storage used")
        c = self.card(p)
        self.label(c, "Settings", 13, True).pack(anchor="w")
        self.pv = {}
        for key, txt in (("notifications", "Notifications"), ("location", "Location access"), ("sync", "Data sync"),
                         ("passive", "Passive trip detection"), ("analytics", "Analytics settings")):
            self.pv[key] = tk.BooleanVar(value=s[key])
            self.check(c, txt, self.pv[key], lambda k=key: self.toggle_setting(k, self.pv[k].get())).pack(anchor="w", pady=2)
        row = tk.Frame(p, bg=T["bg"])
        row.pack(anchor="w", pady=6)
        for txt, tgt in (("Edit profile", "edit"), ("Accessibility", "access"), ("Privacy & Data", "privacy"),
                         ("About / Feedback", "about")):
            self.btn(row, txt, lambda t=tgt: self.show(t), "secondary", 10).pack(side="left", padx=(0, 6))
        self.btn(p, "Sign out", self.sign_out, "dangerline").pack(anchor="w", pady=10)

    def toggle_setting(self, key, val):
        self.data["settings"][key] = val
        self.save()

    def sign_out(self):
        if messagebox.askyesno("Sign out", "Sign out of TripWise?", parent=self):
            self.data["signed_up"] = False
            self.save()
            self.show("welcome", reset=True)

    # ==================== SCREEN 16: EDIT PROFILE =========================
    def s_edit(self, p):
        T = self.T
        pr = self.data["profile"]
        self.header(p, "Edit profile")
        c = self.card(p, fill="none")
        self.ef = {}
        for key, lab in (("name", "Full Name"), ("email", "Email"), ("phone", "Phone"), ("home_area", "Home Area / Stop")):
            self.label(c, lab, 11, True).pack(anchor="w", pady=(6, 2))
            self.ef[key] = self.entry(c, pr[key], 40)
            self.ef[key].pack(anchor="w", ipady=5)
        self.label(c, "User type", 11, True).pack(anchor="w", pady=(6, 2))
        self.ef_ut = self.combo(c, ["Student", "Worker", "Other"], pr["user_type"])
        self.ef_ut.pack(anchor="w", ipady=3)
        self.label(c, "Preferred transport", 11, True).pack(anchor="w", pady=(6, 2))
        self.ef_pm = self.combo(c, ["City Bus", "Orange Line Metro", "Car", "Multi-modal Mix"], pr["preferred_mode"])
        self.ef_pm.pack(anchor="w", ipady=3)
        self.ef_err = self.error_label(c)
        self.ef_err.pack(anchor="w", pady=4)
        self.btn(c, "Save", self.save_profile).pack(anchor="w", pady=6)

    def save_profile(self):
        name, email = self.ef["name"].get().strip(), self.ef["email"].get().strip()
        if not name:
            self.ef_err.configure(text="Name is required.")
            return
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
            self.ef_err.configure(text="Enter a valid email address.")
            return
        self.data["profile"].update(name=name, email=email, phone=self.ef["phone"].get().strip(),
                                    home_area=self.ef["home_area"].get().strip(), user_type=self.ef_ut.get(),
                                    preferred_mode=self.ef_pm.get())
        if self.save():
            self.info("Saved", "Profile saved.")
            self.show("profile", reset=True)

    # ==================== SCREEN 17: ABOUT / FEEDBACK =====================
    def s_about(self, p):
        T = self.T
        self.header(p, "About / Feedback")
        c = self.card(p)
        self.label(c, f"TripWise {VERSION}", 16, True, T["navy"]).pack(anchor="w")
        self.label(c, "Applied HCI semester project - local-data prototype", 11, color=T["muted"]).pack(anchor="w")
        c = self.card(p)
        self.label(c, "Rate your experience", 12, True).pack(anchor="w")
        self.stars_row = tk.Frame(c, bg=T["card"])
        self.stars_row.pack(anchor="w", pady=4)
        self.rating = self.data["rating"]
        self.draw_stars()
        self.fb = self.textbox(c, 4, 60)
        self.fb.pack(anchor="w", pady=4)
        self.fb_err = self.error_label(c)
        self.fb_err.pack(anchor="w")
        self.btn(c, "Submit feedback", self.submit_feedback).pack(anchor="w", pady=4)
        row = tk.Frame(p, bg=T["bg"])
        row.pack(anchor="w", pady=6)
        for txt, cmd in (("Website", lambda: self.info("Website", "tripwise.example (placeholder)")),
                         ("Email", lambda: self.info("Email", "support@tripwise.example (placeholder)")),
                         ("Twitter", lambda: self.info("Twitter", "@tripwise (placeholder)")),
                         ("Contact support", lambda: self.info("Support", "This is a prototype - no live support.")),
                         ("Export my data", self.export_data), ("Privacy policy", lambda: self.show("privacy"))):
            self.btn(row, txt, cmd, "chip", 10).pack(side="left", padx=(0, 6))

    def draw_stars(self):
        for w in self.stars_row.winfo_children():
            w.destroy()
        for i in range(1, 6):
            b = self.btn(self.stars_row, "★" if i <= self.rating else "☆",
                         lambda n=i: self.set_rating(n), "chipon" if i <= self.rating else "chip", 14)
            b.pack(side="left", padx=2)

    def set_rating(self, n):
        self.rating = n
        self.draw_stars()

    def submit_feedback(self):
        text = self.fb.get("1.0", "end").strip()
        if not text:
            self.fb_err.configure(text="Please write some feedback first.")
            return
        self.data["feedback"].append({"rating": self.rating, "text": text, "time": datetime.now().strftime("%d %b %Y %H:%M")})
        self.data["rating"] = self.rating
        if self.save():
            self.info("Thank you", "Feedback saved locally.")
            self.show("about", push=False)

    def export_data(self):
        try:
            os.makedirs(STORAGE_DIR, exist_ok=True)
            with open(EXPORT_FILE, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2)
        except OSError as exc:
            messagebox.showerror("Export failed", str(exc), parent=self)
            return
        self.info("Export complete", f"Your data was exported to:\n{EXPORT_FILE}")

    # ==================== SCREEN 18: PRIVACY & DATA =======================
    def s_privacy(self, p):
        T = self.T
        s = self.data["settings"]
        self.header(p, "Privacy & data", "Everything is stored on this computer only")
        c = self.card(p)
        self.pv = {}
        for key, txt in (("location", "Location access"), ("passive", "Passive tracking"),
                         ("analytics", "Analytics & usage"), ("sync", "Data sync")):
            self.pv[key] = tk.BooleanVar(value=s[key])
            self.check(c, txt, self.pv[key], lambda k=key: self.toggle_setting(k, self.pv[k].get())).pack(anchor="w", pady=3)
        c = self.card(p)
        self.label(c, f"Storage: 4.2 MB of 25 MB   .   {self.data['trips']} trips   .   local preferences", 12, True).pack(anchor="w", pady=(0, 6))
        self.bar(c, 4.2 / 25 * 100, T["primary"], 300).pack(anchor="w")
        row = tk.Frame(p, bg=T["bg"])
        row.pack(anchor="w", pady=8)
        self.btn(row, "Export data", self.export_data, "secondary").pack(side="left", padx=(0, 8))
        self.btn(row, "Clear trip history", self.clear_history, "dangerline").pack(side="left", padx=(0, 8))
        self.btn(row, "Delete account", self.delete_account, "danger").pack(side="left")

    def clear_history(self):
        if messagebox.askyesno("Clear trip history", "Clear all trip history and your submitted reports?\nThis cannot be undone.",
                               icon="warning", parent=self):
            self.data["trips"] = 0
            self.data["reports"] = []
            if self.save():
                self.info("Done", "Trip history cleared.")
                self.show("privacy", push=False)

    def delete_account(self):
        if messagebox.askyesno("Delete account", "Permanently delete your local TripWise account and all saved data?",
                               icon="warning", parent=self):
            self.data = default_data()
            if self.save():
                self.build_shell()
                self.info("Account deleted", "All local data was removed.")
                self.show("welcome", reset=True)


if __name__ == "__main__":
    TripWiseApp().mainloop()
