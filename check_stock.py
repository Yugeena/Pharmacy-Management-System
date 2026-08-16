from tkinter import *
from tkinter import ttk, messagebox
from db_config import get_connection
from datetime import date, datetime
import sys
import subprocess

# ---------------- PHARMACIST ----------------
try:
    PHARMACIST_ID = int(sys.argv[1])
except:
    PHARMACIST_ID = 3  # fallback

LOW_STOCK_THRESHOLD = 10

# ---------------- WINDOW ----------------
root = Tk()
root.title("Check Stock")
root.state('zoomed')

# ---------------- FUNCTIONS ----------------
def load_stock():
    for row in tree.get_children():
        tree.delete(row)

    conn = get_connection()
    if conn is None:
        messagebox.showerror("Error", "Database connection failed")
        return

    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            m.id,
            m.name,
            m.company,
            m.unit,
            m.unit_quantity,
            b.batch_id,
            b.price,
            b.quantity,
            b.expiry_date
        FROM medicine m
        JOIN medicine_batch b ON m.id = b.medicine_id
        ORDER BY b.expiry_date ASC
    """)

    rows = cursor.fetchall()
    conn.close()

    today = date.today()

    for row in rows:
        mid, name, company, unit, unit_qty, batch_id, price, qty, expiry = row

        if isinstance(expiry, str):
            expiry = datetime.strptime(expiry, "%Y-%m-%d").date()

        days_left = (expiry - today).days

        if days_left < 0:
            tag = "expired"
        elif days_left <= 30:
            tag = "expiring"
        elif qty < LOW_STOCK_THRESHOLD:
            tag = "low"
        else:
            tag = "normal"

        tree.insert("", END, values=row, tags=(tag,))

    tree.tag_configure("expired", background="#ff4d4d")
    tree.tag_configure("expiring", background="#fff176")
    tree.tag_configure("low", background="#cce5ff")
    tree.tag_configure("normal", background="white")


# ---------------- GO BACK FUNCTION ----------------
def back_to_dashboard():
    root.destroy()
    subprocess.Popen(["python", "pharmacist_dashboard.py", str(PHARMACIST_ID)])


# ---------------- UI ----------------
top = Frame(root, bg="teal", height=60)
top.pack(fill="x")

Label(
    top,
    text="Check Stock",
    bg="teal",
    fg="white",
    font=("Arial", 20, "bold")
).pack(pady=10)

main = Frame(root)
main.pack(fill=BOTH, expand=True, padx=20, pady=20)

# ---------------- TABLE ----------------
cols = (
    "ID", "Name", "Company", "Unit", "Unit Qty",
    "Batch ID", "Price", "Quantity", "Expiry"
)

tree = ttk.Treeview(main, columns=cols, show="headings")

for col in cols:
    tree.heading(col, text=col)
    tree.column(col, anchor=CENTER, width=120)

tree.pack(fill=BOTH, expand=True)

# ---------------- LOAD DATA ----------------
load_stock()

# ---------------- GO BACK BUTTON ----------------
Button(
    root,
    text="Go Back",
    bg="orange",
    fg="white",
    font=("Arial", 12, "bold"),
    command=back_to_dashboard
).pack(pady=10)

# ---------------- RUN ----------------
root.mainloop()
