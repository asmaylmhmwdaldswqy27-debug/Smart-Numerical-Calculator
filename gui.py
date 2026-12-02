import tkinter as tk
from tkinter import ttk, messagebox
import sympy as sp


def compute_nonlinear(eq_str, x0, tol, method):
    x = sp.Symbol('x')
    expr = sp.sympify(eq_str.replace('^', '**'))
    df = sp.diff(expr, x)
    x_val = float(x0)
    tol = float(tol)
    steps = []

    for n in range(1, 31):
        fx = float(expr.subs(x, x_val))
        dfx = float(df.subs(x, x_val))

        if "Newton" in method:
            if dfx == 0:
                raise ValueError("Derivative is zero! Division by zero error.")
            x_next = x_val - (fx / dfx)
        else:
            x_next = fx

        err = abs(x_next - x_val)
        steps.append((n, round(x_val, 5), round(fx, 5), round(x_next, 5), round(err, 5)))

        if err < tol:
            return steps, f"Result: Root ≈ {x_next:.5f}  (Converged in {n} iterations)"
        x_val = x_next

    return steps, f"Result: Max iterations reached. Approx Root ≈ {x_val:.5f}"


def compute_linear(A, b, tol, method):
    x = [0.0, 0.0, 0.0]
    steps = [(0, 0.0, 0.0, 0.0, "-")]

    for k in range(1, 31):
        x_old = x.copy()
        for i in range(3):
            if A[i][i] == 0:
                raise ValueError("Zero on main diagonal! Cannot divide by zero.")
            vals = x_old if "Jacobi" in method else x
            sigma = sum(A[i][j] * vals[j] for j in range(3) if j != i)
            x[i] = (b[i] - sigma) / A[i][i]

        err = max(abs(x[i] - x_old[i]) for i in range(3))
        steps.append((k, round(x[0], 4), round(x[1], 4), round(x[2], 4), round(err, 5)))

        if err < tol:
            return steps, f"Result: x = {x[0]:.4f},  y = {x[1]:.4f},  z = {x[2]:.4f}  (in {k} iterations)"

    return steps, f"Result: x = {x[0]:.4f},  y = {x[1]:.4f},  z = {x[2]:.4f}  (Max iterations reached)"


def compute_errors(t_val, a_val):
    if t_val == 0:
        raise ValueError("True value cannot be zero.")
    abs_err = abs(t_val - a_val)
    rel_err = abs_err / abs(t_val)
    perc_err = rel_err * 100
    return f"Result: Absolute Error = {abs_err:g}   |   Relative Error = {rel_err:.5f}   |   Percentage Error = {perc_err:.3f} %"



class NumericalStudioApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Smart Numerical Cal")
        self.geometry("1150x650")
        self.configure(bg="#f4f7f6")

        self.c_sidebar = "#0d261d"
        self.c_accent = "#12b878"
        self.c_bg = "#f4f7f6"
        self.c_card = "#ffffff"
        self.c_border = "#dce5e2"
        self.c_res_bg = "#f2fbf7"
        self.c_res_fg = "#0b5e40"

        self._setup_styles()
        self._build_sidebar()

        self.main_area = tk.Frame(self, bg=self.c_bg)
        self.main_area.pack(side="right", fill="both", expand=True, padx=25, pady=20)

        self.switch_tab(2)

    def _setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure(
            "TCombobox",
            fieldbackground="#f8faf9",
            background=self.c_accent,
            foreground="#1f2937",
            arrowcolor="#ffffff",
            bordercolor=self.c_border,
            lightcolor=self.c_border,
            darkcolor=self.c_border,
            padding=5,
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", "#f8faf9")],
            selectbackground=[("readonly", "#f8faf9")],
            selectforeground=[("readonly", "#1f2937")],
            background=[("readonly", self.c_accent)],
        )

        style.configure(
            "Treeview",
            background="#ffffff",
            fieldbackground="#ffffff",
            foreground="#334155",
            rowheight=32,
            font=("Segoe UI", 9),
            borderwidth=0,
        )
        style.configure(
            "Treeview.Heading",
            background=self.c_sidebar,
            foreground="#ffffff",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padding=(0, 8),
        )
        style.map("Treeview.Heading", background=[("active", self.c_sidebar)])
        style.map("Treeview", background=[("selected", "#d1fae5")], foreground=[("selected", "#065f46")])

    def _build_sidebar(self):
        self.sidebar = tk.Frame(self, bg=self.c_sidebar, width=185)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        title_lbl = tk.Label(
            self.sidebar,
            text="❖ NUMERICAL\n   STUDIO",
            bg=self.c_sidebar,
            fg=self.c_accent,
            font=("Segoe UI", 13, "bold"),
            justify="left",
        )
        title_lbl.pack(anchor="w", padx=18, pady=(28, 35))

        self.nav_btns = {}
        tabs = [
            (1, "1. Nonlinear Equations"),
            (2, "2. Linear Systems (3×3)"),
            (3, "3. Error Analysis"),
        ]

        for idx, text in tabs:
            btn = tk.Button(
                self.sidebar,
                text=text,
                font=("Segoe UI", 9, "bold"),
                bd=0,
                cursor="hand2",
                anchor="w",
                padx=15,
                pady=11,
                command=lambda i=idx: self.switch_tab(i),
            )
            btn.pack(fill="x", padx=10, pady=4)
            self.nav_btns[idx] = btn

    def switch_tab(self, tab_idx):
        for idx, btn in self.nav_btns.items():
            if idx == tab_idx:
                btn.configure(bg=self.c_accent, fg="#ffffff", activebackground=self.c_accent, activeforeground="#ffffff")
            else:
                btn.configure(bg=self.c_sidebar, fg="#cbd5e1", activebackground="#163a2d", activeforeground="#ffffff")

        for widget in self.main_area.winfo_children():
            widget.destroy()

        if tab_idx == 1:
            self._build_nonlinear_tab()
        elif tab_idx == 2:
            self._build_linear_tab()
        elif tab_idx == 3:
            self._build_error_tab()


    def _create_header(self, title, subtitle):
        tk.Label(
            self.main_area, text=title, bg=self.c_bg, fg="#111827", font=("Segoe UI", 16, "bold")
        ).pack(anchor="w")
        tk.Label(
            self.main_area, text=subtitle, bg=self.c_bg, fg="#6b7280", font=("Segoe UI", 9)
        ).pack(anchor="w", pady=(2, 12))

    def _create_card(self, pady=(0, 12)):
        card = tk.Frame(
            self.main_area, bg=self.c_card, highlightbackground=self.c_border, highlightthickness=1
        )
        card.pack(fill="x", pady=pady)
        return card

    def _create_entry(self, parent, default_val="", width=10):
        ent = tk.Entry(
            parent,
            width=width,
            font=("Segoe UI", 9, "bold"),
            bg="#f8faf9",
            fg="#111827",
            justify="center",
            relief="solid",
            bd=1,
            highlightthickness=0, 
        )
        ent.insert(0, default_val)
        return ent

    def _create_result_banner(self):
        banner = tk.Frame(
            self.main_area, bg=self.c_res_bg, highlightbackground="#a7f3d0", highlightthickness=1, height=42
        )
        banner.pack(fill="x", pady=(0, 12))
        banner.pack_propagate(False)

        tk.Frame(banner, bg=self.c_accent, width=5).pack(side="left", fill="y")

        lbl = tk.Label(
            banner,
            text="✦ Result: Ready to compute...",
            bg=self.c_res_bg,
            fg=self.c_res_fg,
            font=("Segoe UI", 10, "bold"),
        )
        lbl.pack(side="left", padx=12)
        return lbl

    def _create_table(self, columns):
        table_frame = tk.Frame(self.main_area, bg=self.c_card)
        table_frame.pack(fill="both", expand=True)

        tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, anchor="center", width=120)

        tree.tag_configure("even", background="#f2f9f6")
        tree.tag_configure("odd", background="#ffffff")

        tree.pack(fill="both", expand=True)
        return tree


    def _build_nonlinear_tab(self):
        self._create_header("Nonlinear Equations", "Root finding solvers: Newton-Raphson & Fixed-Point Iteration")

        card = self._create_card()
        inner = tk.Frame(card, bg=self.c_card)
        inner.pack(fill="x", padx=15, pady=12)

        tk.Label(inner, text="Method:", bg=self.c_card, fg="#64748b", font=("Segoe UI", 9, "bold")).pack(side="left")
        self.nl_method = ttk.Combobox(
            inner, values=["Newton-Raphson Method", "Fixed-Point Iteration"], state="readonly", width=22, font=("Segoe UI", 9)
        )
        self.nl_method.current(0)
        self.nl_method.pack(side="left", padx=(8, 20))

        tk.Label(inner, text="Equation f(x) / g(x):", bg=self.c_card, fg="#64748b", font=("Segoe UI", 9, "bold")).pack(side="left")
        self.nl_eq = self._create_entry(inner, "x^3 - x - 2", width=18)
        self.nl_eq.pack(side="left", padx=(8, 20), ipady=4)

        tk.Label(inner, text="x0:", bg=self.c_card, fg="#64748b", font=("Segoe UI", 9, "bold")).pack(side="left")
        self.nl_x0 = self._create_entry(inner, "1.5", width=8)
        self.nl_x0.pack(side="left", padx=(8, 20), ipady=4)

        tk.Label(inner, text="Tolerance:", bg=self.c_card, fg="#64748b", font=("Segoe UI", 9, "bold")).pack(side="left")
        self.nl_tol = self._create_entry(inner, "0.0001", width=10)
        self.nl_tol.pack(side="left", padx=(8, 0), ipady=4)

        solve_btn = tk.Button(
            inner,
            text="Solve Equation →",
            bg=self.c_accent,
            fg="#ffffff",
            font=("Segoe UI", 9, "bold"),
            bd=0,
            padx=18,
            pady=7,
            cursor="hand2",
            command=self._run_nonlinear,
        )
        solve_btn.pack(side="right")

        self.nl_res_lbl = self._create_result_banner()
        self.nl_tree = self._create_table(("Iteration (n)", "x_n", "f(x_n)", "x_{n+1}", "Error"))
        self._run_nonlinear()

    def _run_nonlinear(self):
        try:
            steps, res_text = compute_nonlinear(
                self.nl_eq.get(), self.nl_x0.get(), self.nl_tol.get(), self.nl_method.get()
            )
            self.nl_res_lbl.config(text=f"✦ {res_text}")
            self.nl_tree.delete(*self.nl_tree.get_children())
            for idx, row in enumerate(steps):
                tag = "even" if idx % 2 == 0 else "odd"
                self.nl_tree.insert("", "end", values=row, tags=(tag,))
        except Exception as e:
            messagebox.showerror("Error", str(e))


    def _build_linear_tab(self):
        self._create_header("Linear Systems (3×3)", "Iterative matrix solvers: Jacobi & Gauss-Seidel")

        top_card = self._create_card()
        top_inner = tk.Frame(top_card, bg=self.c_card)
        top_inner.pack(fill="x", padx=15, pady=12)

        tk.Label(top_inner, text="Method:", bg=self.c_card, fg="#64748b", font=("Segoe UI", 9, "bold")).pack(side="left")
        self.lin_method = ttk.Combobox(
            top_inner, values=["Jacobi Method", "Gauss-Seidel Method"], state="readonly", width=18, font=("Segoe UI", 9)
        )
        self.lin_method.current(0)
        self.lin_method.pack(side="left", padx=(8, 20))

        tk.Label(top_inner, text="Tolerance:", bg=self.c_card, fg="#64748b", font=("Segoe UI", 9, "bold")).pack(side="left")
        self.lin_tol = self._create_entry(top_inner, "0.0005", width=10)
        self.lin_tol.pack(side="left", padx=(8, 0), ipady=4)

        solve_btn = tk.Button(
            top_inner,
            text="Solve Matrix →",
            bg=self.c_accent,
            fg="#ffffff",
            font=("Segoe UI", 9, "bold"),
            bd=0,
            padx=18,
            pady=7,
            cursor="hand2",
            command=self._run_linear,
        )
        solve_btn.pack(side="right")

        mat_card = self._create_card()
        mat_inner = tk.Frame(mat_card, bg=self.c_card)
        mat_inner.pack(anchor="w", padx=15, pady=12)

        default_matrix = [
            ["15", "3", "-2", "85"],
            ["2", "10", "1", "51"],
            ["1", "-2", "8", "5"],
        ]
        labels = ["x  +", "y  +", "z  ="]

        self.a_entries = []
        self.b_entries = []

        for r in range(3):
            row_entries = []
            for c in range(3):
                ent = self._create_entry(mat_inner, default_matrix[r][c], width=7)
                ent.grid(row=r, column=c * 2, padx=4, pady=5, ipady=4)
                row_entries.append(ent)

                lbl = tk.Label(mat_inner, text=labels[c], bg=self.c_card, fg=self.c_accent, font=("Segoe UI", 9, "bold"))
                lbl.grid(row=r, column=c * 2 + 1, padx=6)

            b_ent = self._create_entry(mat_inner, default_matrix[r][3], width=7)
            b_ent.grid(row=r, column=6, padx=4, pady=5, ipady=4)

            self.a_entries.append(row_entries)
            self.b_entries.append(b_ent)

        self.lin_res_lbl = self._create_result_banner()
        self.lin_tree = self._create_table(("Iteration (k)", "x", "y", "z", "Max Error"))

        self._run_linear()

    def _run_linear(self):
        try:
            A = [[float(self.a_entries[r][c].get()) for c in range(3)] for r in range(3)]
            b = [float(self.b_entries[r].get()) for r in range(3)]
            tol = float(self.lin_tol.get())
            method = self.lin_method.get()

            steps, res_text = compute_linear(A, b, tol, method)
            self.lin_res_lbl.config(text=f"✦ {res_text}")

            self.lin_tree.delete(*self.lin_tree.get_children())
            for idx, row in enumerate(steps):
                tag = "even" if idx % 2 == 0 else "odd"
                self.lin_tree.insert("", "end", values=row, tags=(tag,))
        except Exception as e:
            messagebox.showerror("Error", str(e))


    def _build_error_tab(self):
        self._create_header("Error Analysis", "Calculate Absolute, Relative, and Percentage Errors")

        card = self._create_card()
        inner = tk.Frame(card, bg=self.c_card)
        inner.pack(fill="x", padx=15, pady=15)

        tk.Label(inner, text="True Value:", bg=self.c_card, fg="#64748b", font=("Segoe UI", 9, "bold")).pack(side="left")
        self.err_true = self._create_entry(inner, "3.14159265", width=15)
        self.err_true.pack(side="left", padx=(8, 25), ipady=4)

        tk.Label(inner, text="Approximate Value:", bg=self.c_card, fg="#64748b", font=("Segoe UI", 9, "bold")).pack(side="left")
        self.err_approx = self._create_entry(inner, "3.14285714", width=15)
        self.err_approx.pack(side="left", padx=(8, 0), ipady=4)

        calc_btn = tk.Button(
            inner,
            text="Calculate Errors →",
            bg=self.c_accent,
            fg="#ffffff",
            font=("Segoe UI", 9, "bold"),
            bd=0,
            padx=18,
            pady=7,
            cursor="hand2",
            command=self._run_errors,
        )
        calc_btn.pack(side="right")

        self.err_res_lbl = self._create_result_banner()
        self._run_errors()

    def _run_errors(self):
        try:
            t_val = float(self.err_true.get())
            a_val = float(self.err_approx.get())
            res_text = compute_errors(t_val, a_val)
            self.err_res_lbl.config(text=f"✦ {res_text}")
        except Exception as e:
            messagebox.showerror("Error", str(e))


if __name__ == "__main__":
    app = NumericalStudioApp()
    app.mainloop()
