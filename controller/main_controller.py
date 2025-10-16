import threading
import tkinter as tk
from tkinter import messagebox, ttk, filedialog
import csv
from model.gold_price_api import fetch_gold_price


class MainController:
    def __init__(self, root, db):
        self.root = root
        self.db = db
        self.view = None

        self.gold_price = 0.0
        self.buy_price = 0.0
        self.sell_price = 0.0

    def set_view(self, view):
        self.view = view
        self.refresh_transactions_preview()
        threading.Thread(target=self.refresh_price, daemon=True).start()

    def refresh_price(self):
        self.view.lbl_price.config(text="Loading...")
        price = fetch_gold_price()

        if price:
            self.gold_price = price
            self.db.save_cached_price(price)
        else:
            cached = self.db.get_cached_price()
            if cached:
                self.gold_price = cached[0]
                messagebox.showwarning(
                    "Brak połączenia z internetem!",
                    f"Nie można pobrać nowej ceny z API.\nPobrano ostanio zapisaną z {cached[1]}."
                )
            else:
                messagebox.showerror("Błąd",
                                     "Nie można pobrać ceny złota i nie znaleziono danych w pamięci.")
                return

        self.buy_price = round(self.gold_price * 1.01, 2)
        self.sell_price = round(self.gold_price * 0.99, 2)
        self._update_price_labels()

    def _update_price_labels(self):
        self.view.lbl_price.config(text=f"{self.gold_price:.2f} PLN")
        self.view.lbl_buy.config(text=f"{self.buy_price:.2f} PLN/g")
        self.view.lbl_sell.config(text=f"{self.sell_price:.2f} PLN/g")

    def _validate_float(self, value, name, max_decimals):
        try:
            val = float(value)
            if max_decimals == 4:
                return round(val, 4)
            elif max_decimals == 2:
                return round(val, 2)
            return val
        except ValueError:
            messagebox.showerror("Nieprawidłowe dane", f"Nieprawidłowa wartość {name}, Spróbuj ponownie.")
            return None

    def buy_gold(self):
        grams = self._validate_float(self.view.entry_gold.get(), "grams", 4)
        if grams is None:
            return
        total = grams * self.buy_price
        self.db.save_transaction("Kupno", grams, self.buy_price, total)
        self.refresh_transactions_preview()
        messagebox.showinfo("Kupiłeś Złoto", f"Kupiłeś {grams:.4f} g za {total:.2f} PLN (+1%)")

    def sell_gold(self):
        grams = self._validate_float(self.view.entry_gold.get(), "grams", 4)
        if grams is None:
            return

        total_buy, total_sell, available = self.db.get_inventory()
        if grams > available:
            messagebox.showerror("Brak złota!",
                                 f"Nie możesz sprzedaż {grams:.4f} g.\nDostępne: {available:.4f} g")
            return

        total_revenue = grams * self.sell_price
        self.db.save_transaction("Sprzedaż", grams, self.sell_price, total_revenue)
        self.refresh_transactions_preview()
        messagebox.showinfo("Sprzedałeś Złoto", f"Sprzedałeś {grams:.4f} g za {total_revenue:.2f} PLN (–1%)")

    def pln_to_gold(self):
        pln = self._validate_float(self.view.entry_pln.get(), "PLN", 2)
        if pln is None:
            return
        if self.buy_price == 0:
            messagebox.showerror("Błąd", "Cena złota nie jest dostępna.")
            return
        grams = round(pln / self.buy_price, 4)
        self.view.entry_gold.delete(0, tk.END)
        self.view.entry_gold.insert(0, str(grams))

    def gold_to_pln(self):
        grams = self._validate_float(self.view.entry_gold.get(), "grams", 4)
        if grams is None:
            return
        if self.sell_price == 0:
            messagebox.showerror("Błąd", "Cena złota nie jest dostępna.")
            return
        total = round(grams * self.sell_price, 2)
        self.view.entry_pln.delete(0, tk.END)
        self.view.entry_pln.insert(0, str(total))

    def refresh_transactions_preview(self):
        transactions = self.db.get_transactions(limit=10)
        for row in self.view.tree.get_children():
            self.view.tree.delete(row)
        for _, ttype, grams, price, total, date in transactions:
            self.view.tree.insert("", "end", values=(ttype, grams, price, total, date))

    def show_inventory(self):
        total_buy, total_sell, available = self.db.get_inventory()
        messagebox.showinfo("Sprawdź zapasy",
                            f"🏦 Kupiłeś: {total_buy:.4f} g\n💸 Sprzedałeś: {total_sell:.4f} g\n📦 Ilość Złota: {available:.4f} g")

    def show_result(self):
        total_sell, total_buy, result = self.db.get_exchange_result()
        messagebox.showinfo("Wyniki",
                            f"📊 Sprzedaż: {total_sell:.2f} PLN\n🛒 Kupno: {total_buy:.2f} PLN\n💰 Zysk/Strata: {result:.2f} PLN")

    def show_transactions(self):
        win = tk.Toplevel(self.root)
        win.title("Historia Transakcji")
        win.geometry("900x500")
        win.configure(bg="#f7f7f7")

        header = tk.Frame(win, bg="#004d66", height=60)
        header.pack(fill="x")
        tk.Label(header, text="💼 Historia Transakcji", fg="white", bg="#004d66",
                 font=("Arial", 16, "bold")).pack(pady=10)

        control_frame = tk.Frame(win, bg="#e6f2ff", padx=10, pady=5)
        control_frame.pack(fill="x")

        tk.Label(control_frame, text="Filtr przez Typ:", bg="#e6f2ff",
                 font=("Arial", 10, "bold")).pack(side="left", padx=(5, 2))
        filter_var = tk.StringVar(value="Cała lista")
        filter_box = ttk.Combobox(
            control_frame, textvariable=filter_var,
            values=["Cała lista", "Kupno", "Sprzedaż"], width=10, state="readonly"
        )
        filter_box.pack(side="left")

        frame = tk.Frame(win)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        style = ttk.Style()
        style.configure("Custom.Treeview.Heading",
                        font=("Arial", 11, "bold"), background="#004d66", foreground="white")
        tree = ttk.Treeview(
            frame, columns=("ID", "Typ", "Ilość", "Cena", "Wartość", "Data"),
            show="headings", style="Custom.Treeview"
        )
        for col, width in [("ID", 40), ("Typ", 80), ("Ilość", 100),
                           ("Cena", 120), ("Wartość", 120), ("Data", 180)]:
            tree.heading(col, text=col)
            tree.column(col, anchor="center")
        tree.pack(fill="both", expand=True)
        tree.tag_configure("oddrow", background="#e6f2ff")
        tree.tag_configure("evenrow", background="#ffffff")

        transactions = self.db.get_transactions()
        for idx, row in enumerate(transactions):
            tag = "evenrow" if idx % 2 == 0 else "oddrow"
            tree.insert("", tk.END, values=row, tags=(tag,))

        footer = tk.Frame(win, bg="#004d66")
        footer.pack(fill="x")

        def load_data(transaction_type="Cała lista"):
            for row in tree.get_children():
                tree.delete(row)
            transactions = self.db.get_transactions()
            if transaction_type != "Cała lista":
                transactions = [t for t in transactions if t[1].upper() == transaction_type.upper()]
            for row in transactions:
                tree.insert("", "end", values=row)
            return transactions

        transactions = load_data()

        def apply_filter():
            nonlocal transactions
            selected = filter_var.get()
            transactions = load_data(selected)

        tk.Button(control_frame, text="🔍 Filtruj", bg="#007399", fg="white", font=("Arial", 9, "bold"),
                  command=apply_filter).pack(side="left", padx=8)

        # ----------------- EXPORT CSV ----------------- #
        def export_csv():
            file_path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV Files", "*.csv")],
                title="Save Transactions As"
            )

            if not file_path:
                return

            try:
                with open(file_path, mode="w", newline="", encoding="utf-8") as file:
                    writer = csv.writer(file)
                    writer.writerow(["ID", "Typ", "Ilość", "Cena", "Wartość", "Data"])
                    for row in transactions:
                        writer.writerow(row)

                messagebox.showinfo("Export Successful",
                                    f"Transakcje zostały pomyślnie wyeksportowane do:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Export Error", f"Wystąpił błąd podczas eksportowania:\n{e}")

        export_button = tk.Button(
            footer,
            text="⬇️ Eksport CSV",
            bg="#008CBA",
            fg="white",
            font=("Arial", 10, "bold"),
            command=export_csv
        )
        export_button.pack(side="right", padx=10, pady=5)
