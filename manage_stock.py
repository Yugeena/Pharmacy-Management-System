from tkinter import *
from tkinter import messagebox, ttk
from db_config import get_connection
from datetime import date, datetime

# ---------------- CONFIG ----------------
LOW_STOCK_THRESHOLD = 10

# ---------------- FUNCTIONS ----------------
def load_data():
    """Load medicines with smart highlighting"""
    for row in tree.get_children():
        tree.delete(row)
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, company, unit, unit_quantity, price, quantity, expiry_date FROM medicine")
    rows = cursor.fetchall()
    conn.close()

    today = date.today()

    for row in rows:
        med_id, name, company, unit, unit_qty, price, qty, expiry = row

        # Convert expiry to date if needed
        if isinstance(expiry, str):
            expiry = datetime.strptime(expiry, "%Y-%m-%d").date()

        days_left = (expiry - today).days

        # -------- ALGORITHM --------
        if days_left < 0:
            tag = "expired"        # 🔴
        elif days_left <= 30:
            tag = "expiring"       # 🟡
        elif qty < LOW_STOCK_THRESHOLD:
            tag = "low"            # 🔵
        else:
            tag = "normal"
        # --------------------------

        tree.insert("", END, values=row, tags=(tag,))

    # -------- COLORS --------
    tree.tag_configure("expired", background="#ff4d4d")
    tree.tag_configure("expiring", background="#fff176")
    tree.tag_configure("low", background="#cce5ff")
    tree.tag_configure("normal", background="white")


def select_medicine(event):
    selected = tree.selection()
    if selected:
        values = tree.item(selected[0])['values']

        for entry in [entry_name, entry_company, entry_unit, entry_unit_qty,
                      entry_price, entry_quantity, entry_expiry]:
            entry.config(state="normal")
            entry.delete(0, END)

        entry_name.insert(0, values[1])
        entry_company.insert(0, values[2])
        entry_unit.insert(0, values[3])
        entry_unit_qty.insert(0, values[4])
        entry_price.insert(0, values[5])
        entry_quantity.insert(0, values[6])
        entry_expiry.insert(0, values[7])

        for entry in [entry_name, entry_company, entry_unit, entry_unit_qty,
                      entry_price, entry_quantity, entry_expiry]:
            entry.config(state="readonly")


def add_stock():
    selected = tree.selection()
    if not selected:
        messagebox.showerror("Error", "Select a medicine")
        return
    
    try:
        add_qty = int(entry_add_qty.get())
        if add_qty <= 0:
            raise ValueError
    except ValueError:
        messagebox.showerror("Error", "Enter valid quantity")
        return
    
    mid = tree.item(selected[0])['values'][0]

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE medicine SET quantity = quantity + %s WHERE id=%s", (add_qty, mid))
    conn.commit()
    conn.close()

    messagebox.showinfo("Success", "Stock Updated")
    entry_add_qty.delete(0, END)
    load_data()


def reduce_stock():
    selected = tree.selection()
    if not selected:
        messagebox.showerror("Error", "Select a medicine")
        return
    
    try:
        reduce_qty = int(entry_reduce_qty.get())
        if reduce_qty <= 0:
            raise ValueError
    except ValueError:
        messagebox.showerror("Error", "Enter valid quantity")
        return
    
    values = tree.item(selected[0])['values']
    mid = values[0]
    current_qty = int(values[6])

    if reduce_qty > current_qty:
        messagebox.showerror("Error", "Cannot reduce more than stock")
        return

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE medicine SET quantity = quantity - %s WHERE id=%s", (reduce_qty, mid))
    conn.commit()
    conn.close()

    messagebox.showinfo("Success", "Stock Reduced")
    entry_reduce_qty.delete(0, END)
    load_data()


def go_back():
    root.destroy()
    import admin_dashboard


# ---------------- UI ----------------
root = Tk()
root.title("Manage Stock")
root.state("zoomed")

# Top Bar
top = Frame(root, bg="#17a2b8", height=60)
top.pack(fill="x")

Label(top, text="Manage Stock", bg="#17a2b8",
      fg="white", font=("Arial", 18, "bold")).pack(side=LEFT, padx=20)

Button(top, text="Back", command=go_back).pack(side=RIGHT, padx=20, pady=10)

# Left Panel
left = Frame(root, bg="white")
left.pack(side=LEFT, fill=Y, padx=20, pady=20)

Label(left, text="Selected Medicine Details",
      font=("Arial", 16, "bold"), bg="white").pack(pady=10)

def create_entry(label_text):
    Label(left, text=label_text, bg="white").pack(anchor="w")
    e = Entry(left, state="readonly")
    e.pack(pady=5)
    return e

entry_name = create_entry("Name")
entry_company = create_entry("Company")
entry_unit = create_entry("Unit")
entry_unit_qty = create_entry("Unit Quantity")
entry_price = create_entry("Price")
entry_quantity = create_entry("Current Quantity")
entry_expiry = create_entry("Expiry Date")

Label(left, text="Add Quantity", bg="white").pack(anchor="w")
entry_add_qty = Entry(left)
entry_add_qty.pack(pady=5)
Button(left, text="Add Stock", bg="#28a745", fg="white",
       command=add_stock).pack(pady=5)

Label(left, text="Reduce Quantity", bg="white").pack(anchor="w")
entry_reduce_qty = Entry(left)
entry_reduce_qty.pack(pady=5)
Button(left, text="Reduce Stock", bg="#dc3545", fg="white",
       command=reduce_stock).pack(pady=5)

# Right Panel
right = Frame(root, bg="#f8f9fa")
right.pack(side=RIGHT, fill=BOTH, expand=True, padx=20, pady=20)

Label(right, text="Stock List",
      font=("Arial", 16, "bold"), bg="#f8f9fa").pack(pady=10)

columns = ("ID", "Name", "Company", "Unit", "Unit Qty", "Price", "Quantity", "Expiry Date")
tree = ttk.Treeview(right, columns=columns, show="headings")

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, anchor=CENTER)

tree.pack(fill=BOTH, expand=True)
tree.bind("<<TreeviewSelect>>", select_medicine)

# Load Data
load_data()

# Run
root.mainloop()