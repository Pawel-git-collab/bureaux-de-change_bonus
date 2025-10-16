import tkinter as tk
from tkinter import ttk


class MainView:
    def __init__(self, root, controller):
        self.root = root
        self.controller = controller
        self.root.title("💰 Kantor złota (Złoto/PLN)")
        self.root.geometry("900x700")
        self.root.minsize(700, 600)

        self.setup_ui()

    def setup_ui(self):
        main = tk.Frame(self.root, padx=15, pady=15)
        main.grid(row=0, column=0, sticky="nsew")
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        main.columnconfigure((0, 1), weight=1)
        main.rowconfigure(10, weight=1)

        tk.Label(main, text="Obecna cena złota (PLN / g):", font=("Arial", 11, "bold")).grid(row=0, column=0,
                                                                                             sticky="w")
        self.lbl_price = tk.Label(main, text="(loading…)", font=("Arial", 11))
        self.lbl_price.grid(row=0, column=1, sticky="ew")

        tk.Label(main, text="Cena zakupu (+1%):", font=("Arial", 11, "bold")).grid(row=1, column=0, sticky="w")
        self.lbl_buy = tk.Label(main, text="-", font=("Arial", 11), fg="green")
        self.lbl_buy.grid(row=1, column=1, sticky="ew")

        tk.Label(main, text="Cena sprzedaży (–1%):", font=("Arial", 11, "bold")).grid(row=2, column=0, sticky="w")
        self.lbl_sell = tk.Label(main, text="-", font=("Arial", 11), fg="red")
        self.lbl_sell.grid(row=2, column=1, sticky="ew")

        tk.Label(main, text="Kwota za ile chcesz kupić złoto w PLN:").grid(row=3, column=0, sticky="w", pady=(15, 0))
        self.entry_pln = tk.Entry(main)
        self.entry_pln.grid(row=3, column=1, sticky="ew", padx=(0, 10))

        tk.Label(main, text="Waga złota w gramach:").grid(row=4, column=0, sticky="w")
        self.entry_gold = tk.Entry(main)
        self.entry_gold.grid(row=4, column=1, sticky="ew", padx=(0, 10))

        btn_frame = tk.Frame(main)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=15, sticky="ew")
        btn_frame.columnconfigure((0, 1, 2), weight=1)
        tk.Button(btn_frame, text="PLN → Złoto", command=self.controller.pln_to_gold).grid(row=0, column=0, padx=5, sticky="ew")
        tk.Button(btn_frame, text="Złoto → PLN", command=self.controller.gold_to_pln).grid(row=0, column=1, padx=5, sticky="ew")
        tk.Button(btn_frame, text="Odśwież", command=self.controller.refresh_price).grid(row=0, column=2, padx=5, sticky="ew")

        action_frame = tk.Frame(main)
        action_frame.grid(row=6, column=0, columnspan=2, pady=10, sticky="ew")
        action_frame.columnconfigure((0, 1), weight=1)
        tk.Button(action_frame, text="💵 Kup Złoto", bg="#b3ffb3", command=self.controller.buy_gold).grid(row=0, column=0, padx=5,
                                                                                              sticky="ew")
        tk.Button(action_frame, text="💸 Sprzedaj Złoto", bg="#ffb3b3", command=self.controller.sell_gold).grid(row=0, column=1,
                                                                                                    padx=5,
                                                                                                    sticky="ew")

        summary_frame = tk.Frame(main)
        summary_frame.grid(row=7, column=0, columnspan=2, pady=5, sticky="ew")
        summary_frame.columnconfigure((0, 1, 2), weight=1)
        tk.Button(summary_frame, text="📦 Sprawdź zapasy  ", command=self.controller.show_inventory).grid(row=0, column=0, padx=5,
                                                                                              sticky="ew")
        tk.Button(summary_frame, text="📜 Podgląd Transakcji", command=self.controller.show_transactions).grid(row=0, column=1,
                                                                                                   padx=5, sticky="ew")
        tk.Button(summary_frame, text="📈 Wyniki Inwestycji", command=self.controller.show_result).grid(row=0, column=2, padx=5,
                                                                                            sticky="ew")

        tk.Label(main, text="Ostatnie transakcje", font=("Arial", 12, "bold"), fg="#004d66").grid(row=8, column=0,
                                                                                                  columnspan=2,
                                                                                                  pady=(20, 5),                                                                                   sticky="w")
        self.preview_frame = tk.Frame(main)
        self.preview_frame.grid(row=9, column=0, columnspan=2, sticky="nsew")

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Preview.Treeview",
                        background="#ffffff",
                        foreground="black",
                        rowheight=25,
                        fieldbackground="#ffffff",
                        font=("Arial", 10))
        style.configure("Preview.Treeview.Heading",
                        font=("Arial", 10, "bold"),
                        background="#004d66",
                        foreground="white")
        style.map("Preview.Treeview", background=[("selected", "#b3e6ff")])

        tree_scroll_y = tk.Scrollbar(self.preview_frame, orient="vertical")
        tree_scroll_y.pack(side="right", fill="y")

        self.tree = ttk.Treeview(
            self.preview_frame,
            columns=("Typ", "Ilość", "Cena", "Wartość", "Data"),
            show="headings",
            style="Preview.Treeview",
            yscrollcommand=tree_scroll_y.set
        )
        tree_scroll_y.config(command=self.tree.yview)

        for col, width in [("Typ", 80), ("Ilość", 100), ("Cena", 120), ("Wartość", 120), ("Data", 200)]:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor="center")

        self.tree.tag_configure("odd", background="#f2f9ff")
        self.tree.tag_configure("even", background="#ffffff")

        self.tree.pack(fill="both", expand=True)











