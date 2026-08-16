from tkinter import *
from tkinter import messagebox, ttk
from tkcalendar import DateEntry
from db_config import get_connection
from datetime import datetime

# ---------------- FUNCTIONS ----------------

def load_companies():
    """Load company names from the database for the dropdown."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM company")
    companies = [row[0] for row in cursor.fetchall()]
    conn.close()
    return companies

def refresh_company_list():
    """Refresh the Combobox after adding a new company."""
    combo_company['values'] = load_companies()

def load_data():
    """Load all medicines into the Treeview."""
    for row in tree.get_children():
        tree.delete(row)
    
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT m.id, b.batch_id, m.name, m.company, m.unit, m.unit_quantity,
           b.price, b.quantity, b.manufacture_date, b.expiry_date, m.description
    FROM medicine m
    LEFT JOIN medicine_batch b ON m.id = b.medicine_id
""")

    rows = cursor.fetchall()
    conn.close()

    for row in rows:
        tree.insert("", END, values=row)

def add_medicine():
    name = entry_name.get()
    company = combo_company.get()
    unit = combo_unit.get()
    unit_quantity = entry_unit_qty.get()
    price = entry_price.get()
    quantity = entry_quantity.get()
    mfg_date = mfg_date_entry.get_date()
    exp_date = exp_date_entry.get_date()
    description = text_desc.get("1.0", END).strip()

    if not name or not company or not unit or not unit_quantity or not price or not quantity:
        messagebox.showerror("Error", "All fields except description are required")
        return

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # 1. Insert medicine (master)
        cursor.execute("""
            INSERT INTO medicine (name, company, unit, unit_quantity, description)
            VALUES (%s,%s,%s,%s,%s)
        """, (name, company, unit, unit_quantity, description))

        medicine_id = cursor.lastrowid

        # 2. Insert batch
        cursor.execute("""
            INSERT INTO medicine_batch 
            (medicine_id, price, quantity, manufacture_date, expiry_date)
            VALUES (%s,%s,%s,%s,%s)
        """, (medicine_id, price, quantity, mfg_date, exp_date))

        conn.commit()
        messagebox.showinfo("Success", "Medicine Added")
        load_data()
        clear_form()

    except Exception as e:
        messagebox.showerror("Error", f"Error: {e}")

    conn.close()

def update_medicine():
    selected = tree.selection()
    if not selected:
        messagebox.showerror("Error", "Select a medicine")
        return

    mid = tree.item(selected[0])['values'][0]

    name = entry_name.get()
    company = combo_company.get()
    unit = combo_unit.get()
    unit_quantity = entry_unit_qty.get()
    price = entry_price.get()
    quantity = entry_quantity.get()
    mfg_date = mfg_date_entry.get_date()
    exp_date = exp_date_entry.get_date()
    description = text_desc.get("1.0", END).strip()

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # update medicine
        cursor.execute("""
            UPDATE medicine 
            SET name=%s, company=%s, unit=%s, unit_quantity=%s, description=%s
            WHERE id=%s
        """, (name, company, unit, unit_quantity, description, mid))

        # update latest batch
        cursor.execute("""
            UPDATE medicine_batch
            SET price=%s, quantity=%s, manufacture_date=%s, expiry_date=%s
            WHERE medicine_id=%s
            ORDER BY batch_id DESC
            LIMIT 1
        """, (price, quantity, mfg_date, exp_date, mid))

        conn.commit()
        messagebox.showinfo("Updated", "Medicine Updated")
        load_data()
        clear_form()

    except Exception as e:
        messagebox.showerror("Error", f"Error: {e}")

    conn.close()

def add_batch():
    selected = tree.selection()
    if not selected:
        messagebox.showerror("Error", "Select a medicine first")
        return

    mid = tree.item(selected[0])['values'][0]

    price = entry_price.get()
    quantity = entry_quantity.get()
    mfg_date = mfg_date_entry.get_date()
    exp_date = exp_date_entry.get_date()

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO medicine_batch 
            (medicine_id, price, quantity, manufacture_date, expiry_date)
            VALUES (%s,%s,%s,%s,%s)
        """, (mid, price, quantity, mfg_date, exp_date))

        conn.commit()
        messagebox.showinfo("Success", "New Batch Added")
        load_data()
        clear_form()

    except Exception as e:
        messagebox.showerror("Error", f"Error: {e}")

    conn.close()

def delete_medicine():
    selected = tree.selection()
    if not selected:
        messagebox.showerror("Error", "Select a medicine")
        return

    mid = tree.item(selected[0])['values'][0]

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM medicine_batch WHERE medicine_id=%s", (mid,))
    cursor.execute("DELETE FROM medicine WHERE id=%s", (mid,))

    conn.commit()
    conn.close()

    messagebox.showinfo("Deleted", "Medicine Removed")
    load_data()
    clear_form()

def select_medicine(event):
    selected = tree.selection()
    if selected:
        values = tree.item(selected[0])['values']

        entry_name.delete(0, END)
        entry_name.insert(0, values[2])   # name

        combo_company.set(values[3])      # company
        combo_unit.set(values[4])         # unit

        entry_unit_qty.delete(0, END)
        entry_unit_qty.insert(0, values[5])

        entry_price.delete(0, END)
        entry_price.insert(0, values[6])

        entry_quantity.delete(0, END)
        entry_quantity.insert(0, values[7])

        # ---------------- Date Fix ----------------
        try:
            def parse_date(value):
                if value is None:
                    return None
                if isinstance(value, date):
                    return value
                if isinstance(value, str):
                    return datetime.strptime(value, "%Y-%m-%d").date()
                return None

            mfg_date = parse_date(values[8])
            exp_date = parse_date(values[9])

            if mfg_date:
                mfg_date_entry.set_date(mfg_date)

            if exp_date:
                exp_date_entry.set_date(exp_date)

        except Exception as e:
            messagebox.showerror("Date Error", f"Cannot parse date: {e}")
            return

        text_desc.delete("1.0", END)
        text_desc.insert(END, values[10])

        update_unit_label(None)

from datetime import date

def clear_form():
    entry_name.delete(0, END)
    combo_company.set("")
    combo_unit.set("")
    entry_unit_qty.delete(0, END)
    entry_price.delete(0, END)
    entry_quantity.delete(0, END)
    # Set dates to today instead of empty string
    today = date.today()
    mfg_date_entry.set_date(today)
    exp_date_entry.set_date(today)
    text_desc.delete("1.0", END)
    unit_label_text.set("Quantity per Unit (pieces/ml)")

def update_unit_label(event):
    unit = combo_unit.get()
    if unit in ["Tablet", "Strip", "Capsule"]:
        unit_label_text.set("Quantity per Unit (pieces)")
    elif unit in ["Bottle", "Syrup", "Injection"]:
        unit_label_text.set("Quantity per Unit (ml)")
    else:
        unit_label_text.set("Quantity per Unit")

def go_back():
    root.destroy()
    import admin_dashboard

# ---------------- UI ----------------
root = Tk()
root.title("Manage Medicines")
root.state("zoomed")

# Top Bar
top = Frame(root, bg="#17a2b8", height=60)
top.pack(fill="x")
Label(top, text="Manage Medicines", bg="#17a2b8",
      fg="white", font=("Arial", 18, "bold")).pack(side=LEFT, padx=20)
Button(top, text="Back", command=go_back).pack(side=RIGHT, padx=20, pady=10)

# Left Form
left = Frame(root, bg="white")
left.pack(side=LEFT, fill=Y, padx=20, pady=20)

Label(left, text="Add / Update Medicine", font=("Arial", 16, "bold"), bg="white").pack(pady=10)

Label(left, text="Name", bg="white").pack(anchor="w")
entry_name = Entry(left)
entry_name.pack(pady=5)

Label(left, text="Company", bg="white").pack(anchor="w")
combo_company = ttk.Combobox(left, values=load_companies(), state="readonly", width=30)
combo_company.pack(pady=5)

Label(left, text="Unit / Form", bg="white").pack(anchor="w")
combo_unit = ttk.Combobox(left, values=["Tablet", "Strip", "Bottle", "Capsule", "Syrup", "Injection"], state="readonly")
combo_unit.pack(pady=5)
combo_unit.bind("<<ComboboxSelected>>", update_unit_label)

unit_label_text = StringVar()
unit_label_text.set("Quantity per Unit (pieces/ml)")
Label(left, textvariable=unit_label_text, bg="white").pack(anchor="w")
entry_unit_qty = Entry(left)
entry_unit_qty.pack(pady=5)

Label(left, text="Price per Unit", bg="white").pack(anchor="w")
entry_price = Entry(left)
entry_price.pack(pady=5)

Label(left, text="Quantity in Stock", bg="white").pack(anchor="w")
entry_quantity = Entry(left)
entry_quantity.pack(pady=5)

Label(left, text="Manufacture Date", bg="white").pack(anchor="w")
mfg_date_entry = DateEntry(left, width=12)
mfg_date_entry.pack(pady=5)

Label(left, text="Expiry Date", bg="white").pack(anchor="w")
exp_date_entry = DateEntry(left, width=12)
exp_date_entry.pack(pady=5)

Label(left, text="Description", bg="white").pack(anchor="w")
text_desc = Text(left, width=30, height=4)
text_desc.pack(pady=5)

Button(left, text="Add", bg="#28a745", fg="white", command=add_medicine).pack(pady=5)
Button(left, text="Update", bg="#ffc107", fg="white", command=update_medicine).pack(pady=5)
Button(left, text="Clear Form", bg="#6c757d", fg="white", command=clear_form).pack(pady=5)
Button(left, text="Add Stock (Batch)", bg="#007bff", fg="white", command=add_batch).pack(pady=5)

# Right Table
right = Frame(root, bg="#f8f9fa")
right.pack(side=RIGHT, fill=BOTH, expand=True, padx=20, pady=20)

Label(right, text="Medicine List", font=("Arial", 16, "bold"), bg="#f8f9fa").pack(pady=10)

columns = ("ID", "Batch No", "Name", "Company", "Unit", "Unit Qty", "Price", "Quantity", "MFG Date", "EXP Date", "Description")
tree = ttk.Treeview(right, columns=columns, show="headings")
for col in columns:
    tree.heading(col, text=col)
tree.pack(fill=BOTH, expand=True)
tree.bind("<<TreeviewSelect>>", select_medicine)

Button(right, text="Delete Selected", bg="#dc3545", fg="white", command=delete_medicine).pack(pady=10)

# Load data
load_data()

root.mainloop()
