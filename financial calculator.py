import tkinter as tk
from tkinter import ttk, messagebox
from math import pow
from flask import Flask
app = Flask(__name__)

@app.route("/")
def home():
    return "Hello from Python!"


def cumulative_interest(total, years):
    inc = total / years
    c, arr = 0, []
    for _ in range(years):
        c += inc
        arr.append(round(c, 2))
    return arr

def fd(P, r, t, n):
    r /= 100
    A = P * pow((1 + r/n), n*t)
    I = A - P
    return {"type": "FD", "principal": P, "final": A, "interest": I, "years": int(t),
            "yearly": cumulative_interest(I, int(t))}


def rd(P, r, t):
    n = int(t * 12)
    M = P*n + P*(n*(n+1)/2)*(r/(100*12))
    I = M - P*n
    return {"type": "RD", "principal": P*n, "final": M, "interest": I, "years": int(t),
            "yearly": cumulative_interest(I, int(t))}


def sip(P, r, t):
    r = r/(12*100)
    n = int(t*12)
    FV = P*(((1+r)**n - 1)/r)*(1+r)
    inv = P*n
    g = FV - inv
    return {"type": "SIP", "principal": inv, "final": FV, "interest": g, "years": int(t),
            "yearly": cumulative_interest(g, int(t))}


def loan(P, r, t, name):
    r = r/(12*100)
    n = int(t*12)
    EMI = (P*r*(1+r)**n)/((1+r)**n - 1)
    total = EMI*n
    I = total - P
    return {"type": name, "principal": P, "final": total, "interest": I, "years": int(t),
            "yearly": cumulative_interest(I, int(t))}


def suggest_goal_plan(target, years, risk):
    if risk == 1:
        inv = "FD / RD / Liquid Mutual Funds (Low Risk)"
        rate = 0.06
    elif risk == 2:
        inv = "Hybrid Mutual Fund SIP (Moderate Risk)"
        rate = 0.10
    else:
        inv = "Equity Index SIP (Nifty / Sensex) (High Risk)"
        rate = 0.13

    r = rate / 12
    n = years * 12
    sip = target / (((((1 + r) ** n) - 1) / r) * (1 + r))
    return inv, rate, sip

class App:
    def __init__(self, root):
        self.root = root
        self.assets = []
        self.loans = []

        root.title("FinancePro - Financial Planner")
        root.geometry("1000x600")

        self.tabs = ttk.Notebook(root)
        self.tabs.pack(fill="both", expand=True)

        self.tab_assets = ttk.Frame(self.tabs)
        self.tab_loans = ttk.Frame(self.tabs)
        self.tab_net = ttk.Frame(self.tabs)
        self.tab_goals = ttk.Frame(self.tabs)

        self.tabs.add(self.tab_assets, text="Assets")
        self.tabs.add(self.tab_loans, text="Liabilities")
        self.tabs.add(self.tab_net, text="Net Difference")
        self.tabs.add(self.tab_goals, text="Goals")

        self.build_assets()
        self.build_loans()
        self.build_net()
        self.build_goals()

    def popup(self, title, fields, callback, allow_text_first=False):
        win = tk.Toplevel(self.root)
        win.title(title)
        entries = {}

        for i, f in enumerate(fields):
            ttk.Label(win, text=f).pack()
            e = ttk.Entry(win)
            e.pack()
            entries[f] = e

        def go():
            try:
                values = []
                for i, f in enumerate(fields):
                    val = entries[f].get()
                    if i == 0 and allow_text_first:
                        values.append(val)
                    else:
                        values.append(float(val))
                callback(*values)
                win.destroy()
            except:
                messagebox.showerror("Error", "Enter valid values!")
        ttk.Button(win, text="Add", command=go).pack(pady=5)

    def table(self, parent, cols):
        t = ttk.Treeview(parent, columns=cols, show="headings", height=10)

        for c in cols:
            t.heading(c, text=c)

            if c == "Investment Type":
                t.column(c, anchor="w", width=350)  # ⬅ widened + left-align
            else:
                t.column(c, anchor="center", width=140)

        t.pack(fill="x", pady=10)
        return t

    def build_assets(self):
        f = self.tab_assets
        ttk.Button(f, text="Add FD",
                   command=lambda: self.popup("Add FD", ["Principal", "Rate %", "Years", "Comp/Year"],
                                              lambda P, r, t, n: self.assets.append(fd(P, r, t, n)))).pack(pady=5)

        ttk.Button(f, text="Add RD",
                   command=lambda: self.popup("Add RD", ["Monthly Deposit", "Rate %", "Years"],
                                              lambda P, r, t: self.assets.append(rd(P, r, t)))).pack(pady=5)

        ttk.Button(f, text="Add SIP",
                   command=lambda: self.popup("Add SIP", ["Monthly Investment", "Rate %", "Years"],
                                              lambda P, r, t: self.assets.append(sip(P, r, t)))).pack(pady=5)

        ttk.Button(f, text="Show Summary", command=self.show_assets).pack(pady=5)
        self.asset_table = self.table(f, ["Type", "Invested", "Final", "Interest", "Years"])

    def show_assets(self):
        for r in self.asset_table.get_children():
            self.asset_table.delete(r)
        for a in self.assets:
            self.asset_table.insert("", "end",
                                   values=(a["type"], f"{a['principal']:.2f}",
                                           f"{a['final']:.2f}", f"{a['interest']:.2f}", a["years"]))

    def build_loans(self):
        f = self.tab_loans
        for name in ["Personal Loan", "Home Loan", "Car Loan", "Other Loan"]:
            ttk.Button(f, text=name,
                       command=lambda n=name: self.popup(n, ["Amount", "Rate %", "Years"],
                              lambda P, r, t, n=n: self.loans.append(loan(P, r, t, n)))).pack(pady=5)

        ttk.Button(f, text="Show Summary", command=self.show_loans).pack(pady=5)
        self.loan_table = self.table(f, ["Type", "Loan", "Total Pay", "Interest", "Years"])

    def show_loans(self):
        for r in self.loan_table.get_children():
            self.loan_table.delete(r)
        for l in self.loans:
            self.loan_table.insert("", "end",
                                   values=(l["type"], f"{l['principal']:.2f}",
                                           f"{l['final']:.2f}", f"{l['interest']:.2f}", l["years"]))

    def build_net(self):
        f = self.tab_net
        ttk.Button(f, text="Calculate Net Difference", command=self.calc_net).pack(pady=5)
        self.net_table = self.table(f, ["Year", "Asset", "Loan", "Net"])

    def calc_net(self):
        for r in self.net_table.get_children():
            self.net_table.delete(r)

        if not self.assets and not self.loans:
            return

        max_years = max([a["years"] for a in self.assets] + [l["years"] for l in self.loans], default=1)
        A = {y: 0 for y in range(1, max_years+1)}
        L = {y: 0 for y in range(1, max_years+1)}

        for a in self.assets:
            for y in range(1, a["years"]+1): A[y] += a["yearly"][y-1]
        for l in self.loans:
            for y in range(1, l["years"]+1): L[y] += l["yearly"][y-1]

        for y in range(1, max_years+1):
            self.net_table.insert("", "end",
                                 values=(y, f"{A[y]:.2f}", f"{L[y]:.2f}", f"{A[y]-L[y]:.2f}"))

    def build_goals(self):
        f = self.tab_goals
        ttk.Button(f, text="Add Goal",
                   command=lambda: self.popup("Add Goal",
                       ["Goal Name", "Target Amount", "Years", "Risk (1 Safe, 2 Bal, 3 Agg)"],
                       self.add_goal, allow_text_first=True)
                   ).pack(pady=5)

        self.goal_table = self.table(f, ["Goal", "Target", "Years", "Investment Type", "Est. Return", "Monthly SIP"])

    def add_goal(self, name, target, years, risk):
        invest, rate, sip_val = suggest_goal_plan(target, years, int(risk))
        self.goal_table.insert("", "end",
                              values=(name, f"{target:.2f}", years,
                                      invest, f"{rate*100:.1f}%", f"{sip_val:.2f}"))

root = tk.Tk()
App(root)
root.mainloop()
