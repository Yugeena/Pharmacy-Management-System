from tkinter import *
from tkinter import messagebox, ttk
from db_config import get_connection
from datetime import date, datetime

# ---------------- CONSTANT ----------------
LOW_STOCK_THRESHOLD = 10

# =========================================================
# ALGORITHM : LOW STOCK & REORDER ALERT
# =========================================================
#
# 1. Fetch medicine batch data from database
# 2. Calculate remaining quantity of each medicine
# 3. Compare quantity with LOW_STOCK_THRESHOLD
# 4. If quantity == 0:
#        Mark as Out of Stock
# 5. Else if quantity < 10:
#        Mark as Low Stock
#        Generate Reorder Notification
# 6. Else if expiry <= 30 days:
#        Mark as Expiring Soon
# 7. Else if expiry date passed:
#        Mark as Expired
# 8. Display alerts using color indicators
#
# =========================================================


# ---------------- LOAD DATA ----------------
def load_data():

    # Clear existing rows
    for row in tree.get_children():
        tree.delete(row)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT m.id, m.name, m.company, m.unit, m.unit_quantity,
               b.batch_id, b.price, b.quantity, b.expiry_date
        FROM medicine m
        JOIN medicine_batch b ON m.id = b.medicine_id
        ORDER BY b.expiry_date ASC
    """)

    rows = cursor.fetchall()
    conn.close()

    today = date.today()

    # Store low stock medicines
    low_stock_list = []

    for row in rows:

        mid, name, company, unit, unit_qty, batch_id, price, qty, expiry = row

        # Convert expiry string to date
        if isinstance(expiry, str):
            expiry = datetime.strptime(expiry, "%Y-%m-%d").date()

        # Calculate remaining days
        days_left = (expiry - today).days

        # =========================================================
        # STATE CHECKING LOGIC
        # =========================================================

        # Out of stock
        if qty == 0:
            tag = "out"

        # Expired
        elif days_left < 0:
            tag = "expired"

        # Expiring soon
        elif days_left <= 30:
            tag = "expiring"

        # Low stock
        elif qty < LOW_STOCK_THRESHOLD:
            tag = "low"

            # Add medicine to reorder list
            low_stock_list.append(f"{name} ({qty} left)")

        # Normal stock
        else:
            tag = "normal"

        # Insert into table
        tree.insert("", END, values=row, tags=(tag,))

    # =========================================================
    # REORDER NOTIFICATION
    # =========================================================
    if low_stock_list:

        medicines = "\n".join(low_stock_list)

        messagebox.showwarning(
            "Low Stock Alert",
            f"The following medicines need reorder:\n\n{medicines}"
        )

    # =========================================================
    # COLOR ALERTS
    # =========================================================
    tree.tag_configure("expired", background="#ff4d4d")      # Red
    tree.tag_configure("expiring", background="#fff176")     # Yellow
    tree.tag_configure("low", background="#cce5ff")          # Blue
    tree.tag_configure("out", background="#b0b0b0")          # Gray
    tree.tag_configure("normal", background="white")


# ---------------- SELECT MEDICINE ----------------
def select_medicine(event):

    selected = tree.selection()

    if selected:

        values = tree.item(selected[0])['values']

        for entry in entries:
            entry.config(state="normal")
            entry.delete(0, END)

        entry_name.insert(0, values[1])
        entry_company.insert(0, values[2])
        entry_unit.insert(0, values[3])
        entry_unit_qty.insert(0, values[4])
        entry_price.insert(0, values[6])
        entry_quantity.insert(0, values[7])
        entry_expiry.insert(0, values[8])

        for entry in entries:
            entry.config(state="readonly")


# ---------------- ADD STOCK ----------------
def add_stock():

    selected = tree.selection()

    if not selected:
        messagebox.showerror("Error", "Select a medicine")
        return

    try:

        add_qty = int(entry_add_qty.get())
        price = float(entry_price.get())

        if add_qty <= 0:
            raise ValueError

    except:
        messagebox.showerror("Error", "Invalid input")
        return

    try:
        expiry_date = datetime.strptime(
            entry_expiry.get(),
            "%Y-%m-%d"
        ).date()

    except:
        messagebox.showerror(
            "Error",
            "Invalid expiry format (YYYY-MM-DD)"
        )
        return

    mid = tree.item(selected[0])['values'][0]

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO medicine_batch
        (medicine_id, price, quantity, manufacture_date, expiry_date)
        VALUES (%s,%s,%s,%s,%s)
    """, (mid, price, add_qty, date.today(), expiry_date))

    conn.commit()
    conn.close()

    messagebox.showinfo("Success", "New batch added")

    load_data()


# ---------------- REDUCE STOCK USING FIFO ----------------
def reduce_stock():

    selected = tree.selection()

    if not selected:
        messagebox.showerror("Error", "Select a medicine")
        return

    try:

        reduce_qty = int(entry_reduce_qty.get())

        if reduce_qty <= 0:
            raise ValueError

    except:
        messagebox.showerror("Error", "Invalid quantity")
        return

    mid = tree.item(selected[0])['values'][0]

    conn = get_connection()
    cursor = conn.cursor()

    # FIFO: oldest expiry batch first
    cursor.execute("""
        SELECT batch_id, quantity
        FROM medicine_batch
        WHERE medicine_id=%s AND quantity > 0
        ORDER BY expiry_date ASC
    """, (mid,))

    batches = cursor.fetchall()

    for batch_id, qty in batches:

        if reduce_qty <= 0:
            break

        # Empty whole batch
        if qty <= reduce_qty:

            cursor.execute("""
                UPDATE medicine_batch
                SET quantity=0
                WHERE batch_id=%s
            """, (batch_id,))

            reduce_qty -= qty

        # Reduce partial quantity
        else:

            cursor.execute("""
                UPDATE medicine_batch
                SET quantity=quantity-%s
                WHERE batch_id=%s
            """, (reduce_qty, batch_id))

            reduce_qty = 0

    # Not enough stock
    if reduce_qty > 0:

        conn.rollback()
        conn.close()

        messagebox.showerror(
            "Error",
            "Not enough total stock"
        )

        return

    conn.commit()
    conn.close()

    messagebox.showinfo(
        "Success",
        "Stock reduced using FIFO"
    )

    load_data()


# =========================================================
# USER INTERFACE
# =========================================================

root = Tk()

root.title("Manage Stock")
root.state("zoomed")


# ---------------- TOP BAR ----------------
top = Frame(root, bg="#17a2b8", height=60)
top.pack(fill="x")

Label(
    top,
    text="Manage Stock",
    bg="#17a2b8",
    fg="white",
    font=("Arial", 18, "bold")
).pack(side=LEFT, padx=20)

Button(
    top,
    text="Back",
    command=lambda: root.destroy()
).pack(side=RIGHT, padx=20)


# ---------------- LEFT PANEL ----------------
left = Frame(root, bg="white")
left.pack(side=LEFT, fill=Y, padx=20, pady=20)


# Create readonly entries
def create_entry(text):

    Label(left, text=text, bg="white").pack(anchor="w")

    e = Entry(left, state="readonly")
    e.pack(pady=5)

    return e


entry_name = create_entry("Name")
entry_company = create_entry("Company")
entry_unit = create_entry("Unit")
entry_unit_qty = create_entry("Unit Qty")
entry_price = create_entry("Price")
entry_quantity = create_entry("Quantity")
entry_expiry = create_entry("Expiry (YYYY-MM-DD)")


entries = [
    entry_name,
    entry_company,
    entry_unit,
    entry_unit_qty,
    entry_price,
    entry_quantity,
    entry_expiry
]


# ---------------- ADD STOCK ----------------
Label(left, text="Add Stock Qty", bg="white").pack()

entry_add_qty = Entry(left)
entry_add_qty.pack()

Button(
    left,
    text="Add Stock",
    bg="green",
    fg="white",
    command=add_stock
).pack(pady=5)


# ---------------- REDUCE STOCK ----------------
Label(left, text="Reduce Qty", bg="white").pack()

entry_reduce_qty = Entry(left)
entry_reduce_qty.pack()

Button(
    left,
    text="Reduce Stock (FIFO)",
    bg="red",
    fg="white",
    command=reduce_stock
).pack(pady=5)


# ---------------- RIGHT PANEL ----------------
right = Frame(root)
right.pack(side=RIGHT, fill=BOTH, expand=True)

columns = (
    "ID",
    "Name",
    "Company",
    "Unit",
    "UnitQty",
    "BatchID",
    "Price",
    "Qty",
    "Expiry"
)

tree = ttk.Treeview(
    right,
    columns=columns,
    show="headings"
)

for c in columns:
    tree.heading(c, text=c)

tree.pack(fill=BOTH, expand=True)

tree.bind("<<TreeviewSelect>>", select_medicine)


# ---------------- INITIAL LOAD ----------------
load_data()

root.mainloop()
