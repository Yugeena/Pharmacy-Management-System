from tkinter import *
from tkinter import ttk
from tkcalendar import DateEntry
from db_config import get_connection
from datetime import datetime

# ---------------- FUNCTIONS ----------------

def load_all_sales():
    for row in tree.get_children():
        tree.delete(row)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            s.id,
            m.name,
            p.name,
            s.batch_id,
            s.quantity,
            s.total_price,
            s.sale_date
        FROM sales s
        JOIN medicine m ON s.medicine_id = m.id
        JOIN pharmacist p ON s.pharmacist_id = p.id
        ORDER BY s.sale_date DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    for row in rows:
        tree.insert("", END, values=row)

    calculate_total()


# ---------------- FILTER BY DATE ----------------
def filter_by_date():
    start = start_date.get_date()
    end = end_date.get_date()

    for row in tree.get_children():
        tree.delete(row)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            s.id,
            m.name,
            p.name,
            s.batch_id,
            s.quantity,
            s.total_price,
            s.sale_date
        FROM sales s
        JOIN medicine m ON s.medicine_id = m.id
        JOIN pharmacist p ON s.pharmacist_id = p.id
        WHERE s.sale_date BETWEEN %s AND %s
        ORDER BY s.sale_date DESC
    """, (start, end))

    rows = cursor.fetchall()
    conn.close()

    for row in rows:
        tree.insert("", END, values=row)

    calculate_total()


# ---------------- FILTER BY PHARMACIST ----------------
def filter_by_pharmacist():
    selected = pharmacist_var.get()

    if selected == "All":
        load_all_sales()
        return

    for row in tree.get_children():
        tree.delete(row)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            s.id,
            m.name,
            p.name,
            s.batch_id,
            s.quantity,
            s.total_price,
            s.sale_date
        FROM sales s
        JOIN medicine m ON s.medicine_id = m.id
        JOIN pharmacist p ON s.pharmacist_id = p.id
        WHERE p.name=%s
        ORDER BY s.sale_date DESC
    """, (selected,))

    rows = cursor.fetchall()
    conn.close()

    for row in rows:
        tree.insert("", END, values=row)

    calculate_total()


# ---------------- FILTER BY YEAR ----------------
def filter_by_year():
    year = year_var.get()

    if year == "All":
        load_all_sales()
        return

    for row in tree.get_children():
        tree.delete(row)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            s.id,
            m.name,
            p.name,
            s.batch_id,
            s.quantity,
            s.total_price,
            s.sale_date
        FROM sales s
        JOIN medicine m ON s.medicine_id = m.id
        JOIN pharmacist p ON s.pharmacist_id = p.id
        WHERE YEAR(s.sale_date)=%s
        ORDER BY s.sale_date DESC
    """, (year,))

    rows = cursor.fetchall()
    conn.close()

    for row in rows:
        tree.insert("", END, values=row)

    calculate_total()


# ---------------- TOTAL CALCULATION ----------------
def calculate_total():
    total = 0
    for item in tree.get_children():
        total += float(tree.item(item)['values'][5])
    total_label.config(text=f"Total Sales: Rs. {total:.2f}")


# ---------------- BACK ----------------
def go_back():
    root.destroy()
    import admin_dashboard


# ---------------- UI ----------------
root = Tk()
root.title("Sales Reports")
root.state("zoomed")

# Top bar
top = Frame(root, bg="#17a2b8", height=60)
top.pack(fill=X)

Label(
    top,
    text="Sales Reports",
    bg="#17a2b8",
    fg="white",
    font=("Arial", 18, "bold")
).pack(side=LEFT, padx=20)

Button(top, text="Back", command=go_back).pack(side=RIGHT, padx=20, pady=10)

# ---------------- FILTERS ----------------
filter_frame = Frame(root, bg="white")
filter_frame.pack(fill=X, padx=20, pady=10)

Label(filter_frame, text="Date From:", bg="white").pack(side=LEFT)
start_date = DateEntry(filter_frame)
start_date.pack(side=LEFT, padx=5)

Label(filter_frame, text="To:", bg="white").pack(side=LEFT)
end_date = DateEntry(filter_frame)
end_date.pack(side=LEFT, padx=5)

Button(filter_frame, text="Filter Date", command=filter_by_date).pack(side=LEFT, padx=10)

# Pharmacist filter
Label(filter_frame, text="Pharmacist:", bg="white").pack(side=LEFT, padx=10)

pharmacist_var = StringVar()
pharmacist_dropdown = ttk.Combobox(filter_frame, textvariable=pharmacist_var)

conn = get_connection()
cursor = conn.cursor()
cursor.execute("SELECT name FROM pharmacist")
pharmas = [r[0] for r in cursor.fetchall()]
conn.close()

pharmas.insert(0, "All")
pharmacist_dropdown['values'] = pharmas
pharmacist_dropdown.current(0)
pharmacist_dropdown.pack(side=LEFT)

Button(filter_frame, text="Filter", command=filter_by_pharmacist).pack(side=LEFT, padx=10)

# Year filter
Label(filter_frame, text="Year:", bg="white").pack(side=LEFT, padx=10)

year_var = StringVar()
year_dropdown = ttk.Combobox(filter_frame, textvariable=year_var)

conn = get_connection()
cursor = conn.cursor()
cursor.execute("SELECT DISTINCT YEAR(sale_date) FROM sales ORDER BY sale_date DESC")
years = [str(r[0]) for r in cursor.fetchall()]
conn.close()

years.insert(0, "All")
year_dropdown['values'] = years
year_dropdown.current(0)
year_dropdown.pack(side=LEFT)

Button(filter_frame, text="Filter Year", command=filter_by_year).pack(side=LEFT, padx=10)

# ---------------- TABLE ----------------
columns = ("ID", "Medicine", "Pharmacist", "Batch ID", "Quantity", "Total Price", "Sale Date")

tree = ttk.Treeview(root, columns=columns, show="headings")

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, anchor=CENTER, width=140)

tree.pack(fill=BOTH, expand=True, padx=20, pady=10)

# ---------------- TOTAL ----------------
total_label = Label(root, text="Total Sales: Rs. 0.00", font=("Arial", 14, "bold"))
total_label.pack(pady=10)

# ---------------- LOAD ----------------
load_all_sales()

root.mainloop()
