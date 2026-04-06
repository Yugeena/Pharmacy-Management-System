from tkinter import *
from tkinter import ttk, messagebox
import db_config
import subprocess
import sys

# ---------------- PHARMACIST ----------------
try:
    PHARMACIST_ID = int(sys.argv[1])
except (IndexError, ValueError):
    PHARMACIST_ID = 3  # fallback for testing

if PHARMACIST_ID is None:
    messagebox.showerror("Error", "Pharmacist ID not provided. Please login first.")
    exit()

# ---------------- WINDOW ----------------
root = Tk()
root.title("View Medicines")
root.state('zoomed')

# ---------------- FUNCTIONS ----------------
def load_medicines():
    for row in tree.get_children():
        tree.delete(row)

    conn = db_config.get_connection()
    if conn is None:
        messagebox.showerror("Error", "Database connection failed")
        return

    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, name, company, price, quantity, manufacture_date, expiry_date, description, unit, unit_quantity
        FROM medicine
    """)
    medicines = cursor.fetchall()
    conn.close()

    for med in medicines:
        med_id, name, company, price, qty, mfg, expiry, desc, unit, unit_qty = med
        if qty < 10:
            tree.insert("", END, values=(med_id, name, company, price, qty, mfg, expiry, desc, unit, unit_qty), tags=('low_stock',))
        else:
            tree.insert("", END, values=(med_id, name, company, price, qty, mfg, expiry, desc, unit, unit_qty))

    tree.tag_configure('low_stock', background='#ffcccc')  # highlight low stock

def back_to_dashboard():
    root.destroy()
    subprocess.Popen(["python", "pharmacist_dashboard.py", str(PHARMACIST_ID)])

# ---------------- UI ----------------
top = Frame(root, bg="teal", height=60)
top.pack(fill="x")
Label(top, text="All Medicines", bg="teal", fg="white", font=("Arial", 20, "bold")).pack(pady=10)

main = Frame(root, bg="white")
main.pack(fill=BOTH, expand=True, padx=20, pady=20)

# ---------------- TABLE ----------------
cols = ("ID", "Name", "Company", "Price", "Quantity", "MFG Date", "Expiry Date", "Description", "Unit", "Unit Qty")
tree = ttk.Treeview(main, columns=cols, show='headings')
for col in cols:
    tree.heading(col, text=col)
    tree.column(col, anchor=CENTER, width=120)
tree.pack(fill=BOTH, expand=True, side=LEFT)

# Scrollbar
scrollbar = Scrollbar(main, orient=VERTICAL, command=tree.yview)
scrollbar.pack(side=RIGHT, fill=Y)
tree.configure(yscrollcommand=scrollbar.set)

# ---------------- LOAD DATA ----------------
load_medicines()

# ---------------- BACK BUTTON ----------------
back_btn = Button(root, text="Go Back", bg="orange", fg="white", font=("Arial", 12, "bold"),
                  command=back_to_dashboard)
back_btn.pack(pady=10)

# ---------------- RUN ----------------
root.mainloop()