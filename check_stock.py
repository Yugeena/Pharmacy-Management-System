from tkinter import *
from tkinter import ttk, messagebox
import db_config
import subprocess
import sys
from datetime import date, datetime

# ---------------- PHARMACIST ----------------
try:
    PHARMACIST_ID = int(sys.argv[1])
except (IndexError, ValueError):
    PHARMACIST_ID = 3  # fallback for testing

# ---------------- WINDOW ----------------
root = Tk()
root.title("Check Stock")
root.state('zoomed')

# ---------------- FUNCTIONS ----------------
def load_stock():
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

    today = date.today()

    for med in medicines:
        med_id, name, company, price, qty, mfg, expiry, desc, unit, unit_qty = med

        # ✅ Ensure expiry is a date object
        if isinstance(expiry, str):
            expiry = datetime.strptime(expiry, "%Y-%m-%d").date()

        days_left = (expiry - today).days

        # ---------------- COLOR ALGORITHM ----------------
        if days_left < 0:
            tag = "expired"          # 🔴 RED
        elif days_left <= 30:
            tag = "expiring"         # 🟡 YELLOW
        else:
            tag = "normal"
        # ------------------------------------------------

        tree.insert("", END,
                    values=(med_id, name, company, price, qty, mfg, expiry, desc, unit, unit_qty),
                    tags=(tag,))

    # ---------------- TAG COLORS ----------------
    tree.tag_configure('expired', background='#ff4d4d')   # RED
    tree.tag_configure('expiring', background='#fff176')  # YELLOW
    tree.tag_configure('normal', background='white')

def back_to_dashboard():
    root.destroy()
    subprocess.Popen(["python", "pharmacist_dashboard.py", str(PHARMACIST_ID)])

# ---------------- UI ----------------
top = Frame(root, bg="teal", height=60)
top.pack(fill="x")

Label(top, text="Medicine Stock", bg="teal",
      fg="white", font=("Arial", 20, "bold")).pack(pady=10)

main = Frame(root, bg="white")
main.pack(fill=BOTH, expand=True, padx=20, pady=20)

# ---------------- TABLE ----------------
cols = ("ID", "Name", "Company", "Price", "Quantity",
        "MFG Date", "Expiry Date", "Description", "Unit", "Unit Qty")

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
load_stock()

# ---------------- BACK BUTTON ----------------
Button(root, text="Go Back", bg="orange", fg="white",
       font=("Arial", 12, "bold"),
       command=back_to_dashboard).pack(pady=10)

# ---------------- RUN ----------------
root.mainloop()