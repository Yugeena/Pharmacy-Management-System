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
    messagebox.showerror("Error", "Pharmacist ID not provided")
    exit()

# ---------------- WINDOW ----------------
root = Tk()
root.title("Sales Report")
root.state('zoomed')

# ---------------- FUNCTIONS ----------------
def load_sales():
    for row in tree.get_children():
        tree.delete(row)

    conn = db_config.get_connection()
    if conn is None:
        messagebox.showerror("Error", "Database connection failed")
        return

    cursor = conn.cursor()

    # ✅ UPDATED QUERY (batch-aware)
    cursor.execute("""
        SELECT 
            s.id,
            m.name,
            s.batch_id,
            s.quantity,
            s.total_price,
            s.sale_date
        FROM sales s
        JOIN medicine m ON s.medicine_id = m.id
        WHERE s.pharmacist_id = %s
        ORDER BY s.sale_date DESC
    """, (PHARMACIST_ID,))

    sales = cursor.fetchall()
    conn.close()

    total_sales = 0

    for sale in sales:
        sale_id, med_name, batch_id, qty, total, date_ = sale

        tree.insert("", END, values=(
            sale_id,
            med_name,
            batch_id,
            qty,
            total,
            date_
        ))

        total_sales += total

    total_label.config(text=f"Total Sales: Rs. {total_sales}")


# ---------------- BACK ----------------
def back_to_dashboard():
    root.destroy()
    subprocess.Popen(["python", "pharmacist_dashboard.py", str(PHARMACIST_ID)])


# ---------------- UI ----------------
top = Frame(root, bg="teal", height=60)
top.pack(fill="x")

Label(
    top,
    text="My Sales Report",
    bg="teal",
    fg="white",
    font=("Arial", 20, "bold")
).pack(pady=10)

main = Frame(root, bg="white")
main.pack(fill=BOTH, expand=True, padx=20, pady=20)

# ---------------- TABLE ----------------
cols = (
    "Sale ID",
    "Medicine Name",
    "Batch ID",
    "Quantity",
    "Total Price",
    "Sale Date"
)

tree = ttk.Treeview(main, columns=cols, show='headings')

for col in cols:
    tree.heading(col, text=col)
    tree.column(col, anchor=CENTER, width=150)

tree.pack(fill=BOTH, expand=True, side=LEFT)

# Scrollbar
scrollbar = Scrollbar(main, orient=VERTICAL, command=tree.yview)
scrollbar.pack(side=RIGHT, fill=Y)
tree.configure(yscrollcommand=scrollbar.set)

# ---------------- TOTAL ----------------
total_label = Label(
    root,
    text="Total Sales: Rs. 0",
    font=("Arial", 14, "bold"),
    bg="white",
    fg="green"
)
total_label.pack(pady=10)

# ---------------- BACK BUTTON ----------------
Button(
    root,
    text="Go Back",
    bg="orange",
    fg="white",
    font=("Arial", 12, "bold"),
    command=back_to_dashboard
).pack(pady=10)

# ---------------- LOAD DATA ----------------
load_sales()

root.mainloop()
