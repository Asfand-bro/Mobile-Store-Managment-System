import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime

conn = sqlite3.connect("mobile_store.db")
cursor = conn.cursor()

cursor.execute("""CREATE TABLE IF NOT EXISTS mobiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT, brand TEXT NOT NULL, model TEXT NOT NULL,
    color TEXT NOT NULL, imei TEXT UNIQUE NOT NULL, price REAL NOT NULL,
    quantity INTEGER NOT NULL, condition TEXT NOT NULL)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT, customer TEXT NOT NULL, phone TEXT,
    mobile_id INTEGER, model TEXT NOT NULL, imei TEXT NOT NULL,
    quantity INTEGER NOT NULL, total REAL NOT NULL, sale_date TEXT NOT NULL)""")

old_imei_updates = {
    "111111111111111": "148699247435351",
    "222222222222222": "235882115728687",
    "333333333333333": "324616101519040",
    "444444444444444": "490878073892882",
    "555555555555555": "695827914401028",
}
cursor.executemany("UPDATE mobiles SET imei = ? WHERE imei = ?",
                   [(new, old) for old, new in old_imei_updates.items()])

sample_mobiles = [
    ("Samsung", "A15", "Black", "148699247435351", 45000, 5, "New"),
    ("Apple", "iPhone 13", "Blue", "235882115728687", 120000, 2, "Used"),
    ("Vivo", "Y21", "Blue", "324616101519040", 35000, 4, "New"),
    ("Oppo", "A57", "Green", "490878073892882", 38000, 3, "Used"),
    ("Redmi", "Note 12", "Grey", "695827914401028", 52000, 6, "New"),
    ("Infinix", "Hot 40i", "Black", "769908160764546", 29000, 5, "New"),
    ("Tecno", "Spark 20", "White", "563720147583756", 32000, 4, "New"),
    ("Realme", "C53", "Gold", "970654757735821", 31000, 3, "Used"),
    ("Samsung", "A24", "Silver", "125736780051957", 58000, 2, "New"),
    ("OnePlus", "Nord CE 3 Lite", "Green", "228227118576423", 65000, 2, "Used"),
    ("Apple", "iPhone 12", "Black", "612967453803675", 95000, 1, "Used"),
    ("Infinix", "Note 30", "Blue", "182981918390864", 42000, 3, "New"),
]
cursor.executemany(
    "INSERT OR IGNORE INTO mobiles (brand, model, color, imei, price, quantity, condition) VALUES (?, ?, ?, ?, ?, ?, ?)",
    sample_mobiles
)
conn.commit()


def open_dashboard():
    root = tk.Tk()
    root.title("Mobile Store Management System")
    root.geometry("1050x650")
    root.configure(bg="#f1f5f9")
    selected_id = None

    tk.Label(root, text="MOBILE STORE MANAGEMENT SYSTEM", font=("Arial", 19, "bold"),
             bg="#183153", fg="white", pady=15).pack(fill="x")

    form = tk.LabelFrame(root, text="Mobile Details", font=("Arial", 11, "bold"),
                         bg="#f1f5f9", padx=12, pady=10)
    form.pack(fill="x", padx=15, pady=12)

    labels = ["Brand", "Model", "Color", "IMEI", "Price", "Quantity"]
    entries = {}
    for i, name in enumerate(labels):
        r, c = i // 3, (i % 3) * 2
        tk.Label(form, text=name, bg="#f1f5f9").grid(row=r, column=c, padx=5, pady=7, sticky="w")
        entries[name] = tk.Entry(form, width=22)
        entries[name].grid(row=r, column=c + 1, padx=5, pady=7)

    tk.Label(form, text="Condition", bg="#f1f5f9").grid(row=2, column=0, padx=5, pady=7, sticky="w")
    condition_box = ttk.Combobox(form, values=["New", "Used"], width=19, state="readonly")
    condition_box.grid(row=2, column=1, padx=5, pady=7)
    condition_box.set("New")

    search_frame = tk.Frame(root, bg="#f1f5f9")
    search_frame.pack(fill="x", padx=15)
    tk.Label(search_frame, text="Search (Model or IMEI):", bg="#f1f5f9").pack(side="left")
    search_entry = tk.Entry(search_frame, width=30)
    search_entry.pack(side="left", padx=8)

    table_frame = tk.Frame(root)
    table_frame.pack(fill="both", expand=True, padx=15, pady=12)
    columns = ("ID", "Brand", "Model", "Color", "IMEI", "Price", "Quantity", "Condition")
    table = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
    for col in columns:
        table.heading(col, text=col)
        table.column(col, width=45 if col == "ID" else 110, anchor="center")
    table.pack(fill="both", expand=True)

    def clear_fields():
        nonlocal selected_id
        selected_id = None
        for entry in entries.values():
            entry.delete(0, tk.END)
        condition_box.set("New")
        table.selection_remove(table.selection())

    def load_data(query="SELECT * FROM mobiles ORDER BY id DESC", params=()):
        table.delete(*table.get_children())
        for row in cursor.execute(query, params).fetchall():
            table.insert("", tk.END, values=row)

    def get_form_data():
        vals = [entries[name].get().strip() for name in labels]
        if not all(vals):
            messagebox.showwarning("Missing Data", "Please fill all fields")
            return None
        try:
            price, qty = float(vals[4]), int(vals[5])
            if price < 0 or qty < 0:
                raise ValueError
            return (vals[0], vals[1], vals[2], vals[3], price, qty, condition_box.get())
        except ValueError:
            messagebox.showerror("Error", "Price must be a number and quantity must be a whole number")
            return None

    def save_mobile(is_update=False):
        if is_update and selected_id is None:
            return messagebox.showwarning("Select Mobile", "Please select a mobile first")
        data = get_form_data()
        if not data:
            return
        try:
            if is_update:
                cursor.execute(
                    "UPDATE mobiles SET brand=?, model=?, color=?, imei=?, price=?, quantity=?, condition=? WHERE id=?",
                    data + (selected_id,)
                )
                msg = "Mobile updated successfully"
            else:
                cursor.execute(
                    "INSERT INTO mobiles (brand, model, color, imei, price, quantity, condition) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    data
                )
                msg = "Mobile added successfully"
            conn.commit()
            messagebox.showinfo("Success", msg)
            clear_fields()
            load_data()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "This IMEI already exists")

    def select_mobile(event):
        nonlocal selected_id
        selected = table.focus()
        if selected:
            data = table.item(selected, "values")
            selected_id = data[0]
            for i, name in enumerate(labels):
                entries[name].delete(0, tk.END)
                entries[name].insert(0, data[i + 1])
            condition_box.set(data[7])

    def delete_mobile():
        if selected_id is None:
            return messagebox.showwarning("Select Mobile", "Please select a mobile first")
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this mobile?"):
            cursor.execute("DELETE FROM mobiles WHERE id=?", (selected_id,))
            conn.commit()
            clear_fields()
            load_data()
            messagebox.showinfo("Success", "Mobile deleted successfully")

    def search_mobile():
        word = f"%{search_entry.get().strip()}%"
        load_data("SELECT * FROM mobiles WHERE model LIKE ? OR imei LIKE ? ORDER BY id DESC", (word, word))

    def show_all():
        search_entry.delete(0, tk.END)
        load_data()

    def open_invoice():
        selected = table.focus()
        if not selected:
            return messagebox.showwarning("Select Mobile", "Please select a mobile first")

        mobile_id, brand, model, color, imei, price, available_qty, _ = table.item(selected, "values")
        price, available_qty = float(price), int(available_qty)

        win = tk.Toplevel(root)
        win.title("Create Invoice")
        win.geometry("520x620")
        win.configure(bg="#f1f5f9")

        tk.Label(win, text="MOBILE STORE INVOICE", font=("Arial", 18, "bold"),
                 bg="#183153", fg="white", pady=12).pack(fill="x")

        details = tk.LabelFrame(win, text="Customer Details", bg="#f1f5f9", padx=12, pady=10)
        details.pack(fill="x", padx=15, pady=12)
        tk.Label(details, text="Customer Name", bg="#f1f5f9").grid(row=0, column=0, sticky="w", pady=7)
        customer_entry = tk.Entry(details, width=30)
        customer_entry.grid(row=0, column=1, pady=7)
        tk.Label(details, text="Phone Number", bg="#f1f5f9").grid(row=1, column=0, sticky="w", pady=7)
        phone_entry = tk.Entry(details, width=30)
        phone_entry.grid(row=1, column=1, pady=7)

        info = tk.LabelFrame(win, text="Selected Mobile", bg="#f1f5f9", padx=12, pady=10)
        info.pack(fill="x", padx=15, pady=5)
        tk.Label(info, text=f"{brand} {model} | Color: {color} | IMEI: {imei}",
                 bg="#f1f5f9", wraplength=420).pack(anchor="w", pady=4)
        tk.Label(info, text=f"Price: Rs. {price:,.2f}    Available Quantity: {available_qty}",
                 bg="#f1f5f9").pack(anchor="w", pady=4)
        tk.Label(info, text="Quantity to Sell", bg="#f1f5f9").pack(anchor="w", pady=(8, 2))
        qty_entry = tk.Entry(info, width=15)
        qty_entry.pack(anchor="w")

        btn_frame = tk.Frame(win, bg="#f1f5f9")
        btn_frame.pack(side="bottom", fill="x", padx=15, pady=(4, 12))
        invoice_box = tk.Text(win, height=9, width=55)
        invoice_box.pack(padx=15, pady=10, fill="both", expand=True)

        def generate_invoice():
            customer, phone, qty_text = customer_entry.get().strip(), phone_entry.get().strip(), qty_entry.get().strip()
            if not customer or not qty_text:
                return messagebox.showwarning("Missing Information", "Please enter customer name and quantity")
            try:
                qty = int(qty_text)
                if qty <= 0 or qty > available_qty:
                    raise ValueError
            except ValueError:
                return messagebox.showerror("Invalid Quantity", "Enter a valid quantity that is available in stock")

            total = price * qty
            sale_date = datetime.now().strftime("%d-%m-%Y %H:%M")
            cursor.execute("UPDATE mobiles SET quantity = quantity - ? WHERE id = ?", (qty, mobile_id))
            cursor.execute(
                "INSERT INTO sales (customer, phone, mobile_id, model, imei, quantity, total, sale_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (customer, phone, mobile_id, model, imei, qty, total, sale_date)
            )
            conn.commit()

            receipt = (
                "             MOBILE STORE\n"
                "                 INVOICE\n"
                "----------------------------------------\n"
                f"Date: {sale_date}\nCustomer: {customer}\nPhone: {phone}\n"
                "----------------------------------------\n"
                f"Mobile: {brand} {model}\nColor: {color}\nIMEI: {imei}\n"
                f"Price: Rs. {price:,.2f}\nQuantity: {qty}\n"
                "----------------------------------------\n"
                f"TOTAL: Rs. {total:,.2f}\n"
                "----------------------------------------\n"
                "Thank you for shopping with us!\n"
            )
            invoice_box.delete("1.0", tk.END)
            invoice_box.insert(tk.END, receipt)
            messagebox.showinfo("Invoice Created", "Invoice saved successfully")
            load_data()
            save_btn.config(state="disabled")

        save_btn = tk.Button(btn_frame, text="CHECKOUT", command=generate_invoice,
                             bg="#16a34a", fg="white", width=18, pady=9, font=("Arial", 10, "bold"))
        save_btn.pack(side="left", padx=5)
        tk.Button(btn_frame, text="Close", command=win.destroy, width=12, pady=9).pack(side="right", padx=5)

    table.bind("<<TreeviewSelect>>", select_mobile)
    btn_frame = tk.Frame(root, bg="#f1f5f9")
    btn_frame.pack(pady=(0, 8))
    buttons = [
        ("Add Mobile", lambda: save_mobile(False), "#16a34a", "white"),
        ("Update", lambda: save_mobile(True), "#2563eb", "white"),
        ("Delete", delete_mobile, "#dc2626", "white"),
        ("Search", search_mobile, "#475569", "white"),
        ("Show All", show_all, "#64748b", "white"),
        ("Clear", clear_fields, None, None),
        ("Create Invoice", open_invoice, "#9333ea", "white"),
    ]
    for col, (text, cmd, bg, fg) in enumerate(buttons):
        tk.Button(btn_frame, text=text, command=cmd, bg=bg, fg=fg, width=13).grid(row=0, column=col, padx=5)

    load_data()
    root.mainloop()


def login():
    if username_entry.get() == "admin" and password_entry.get() == "admin123":
        login_window.destroy()
        open_dashboard()
    else:
        messagebox.showerror("Login Error", "Wrong username or password")


login_window = tk.Tk()
login_window.title("Mobile Store - Login")
login_window.geometry("350x300")
login_window.configure(bg="#eaf0f6")
login_window.resizable(False, False)

tk.Label(login_window, text="MOBILE STORE", font=("Arial", 20, "bold"), bg="#eaf0f6", fg="#183153").pack(pady=(25, 5))
tk.Label(login_window, text="Management System", font=("Arial", 11), bg="#eaf0f6").pack(pady=(0, 20))
tk.Label(login_window, text="Username", bg="#eaf0f6").pack()
username_entry = tk.Entry(login_window, width=28)
username_entry.pack(pady=5)
tk.Label(login_window, text="Password", bg="#eaf0f6").pack()
password_entry = tk.Entry(login_window, width=28, show="*")
password_entry.pack(pady=5)
tk.Button(login_window, text="LOGIN", command=login, bg="#2563eb", fg="white", width=20, pady=6).pack(pady=18)

login_window.mainloop()
conn.close()
