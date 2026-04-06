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
        SELECT s.id, m.name, p.name, s.quantity, s.total_price, s.sale_date
        FROM sales s
        JOIN medicine m ON s.medicine_id = m.id
        JOIN pharmacist p ON s.pharmacist_id = p.id
        ORDER BY s.sale_date DESC
    """)
    rows = cursor.fetchall()
    for row in rows:
        tree.insert("", END, values=row)
    conn.close()
    calculate_total()

def filter_by_date():
    start = start_date.get_date()
    end = end_date.get_date()
    
    for row in tree.get_children():
        tree.delete(row)
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.id, m.name, p.name, s.quantity, s.total_price, s.sale_date
        FROM sales s
        JOIN medicine m ON s.medicine_id = m.id
        JOIN pharmacist p ON s.pharmacist_id = p.id
        WHERE s.sale_date BETWEEN %s AND %s
        ORDER BY s.sale_date DESC
    """, (start, end))
    
    rows = cursor.fetchall()
    for row in rows:
        tree.insert("", END, values=row)
    conn.close()
    calculate_total()

def filter_by_pharmacist():
    selected_pharma = pharmacist_var.get()
    if selected_pharma == "All":
        load_all_sales()
        return
    
    for row in tree.get_children():
        tree.delete(row)
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.id, m.name, p.name, s.quantity, s.total_price, s.sale_date
        FROM sales s
        JOIN medicine m ON s.medicine_id = m.id
        JOIN pharmacist p ON s.pharmacist_id = p.id
        WHERE p.name=%s
        ORDER BY s.sale_date DESC
    """, (selected_pharma,))
    
    rows = cursor.fetchall()
    for row in rows:
        tree.insert("", END, values=row)
    conn.close()
    calculate_total()

def filter_by_year():
    selected_year = year_var.get()
    if selected_year == "All":
        load_all_sales()
        return
    
    for row in tree.get_children():
        tree.delete(row)
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.id, m.name, p.name, s.quantity, s.total_price, s.sale_date
        FROM sales s
        JOIN medicine m ON s.medicine_id = m.id
        JOIN pharmacist p ON s.pharmacist_id = p.id
        WHERE YEAR(s.sale_date)=%s
        ORDER BY s.sale_date DESC
    """, (selected_year,))
    
    rows = cursor.fetchall()
    for row in rows:
        tree.insert("", END, values=row)
    conn.close()
    calculate_total()

def calculate_total():
    total = 0
    for item in tree.get_children():
        total += float(tree.item(item)['values'][4])
    total_label.config(text=f"Total Sales: Rs. {total:.2f}")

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
Label(top, text="Sales Reports", bg="#17a2b8", fg="white", font=("Arial", 18, "bold")).pack(side=LEFT, padx=20)
Button(top, text="Back", command=go_back).pack(side=RIGHT, padx=20, pady=10)

# Filters
filter_frame = Frame(root, bg="white")
filter_frame.pack(side=TOP, fill=X, padx=20, pady=10)

Label(filter_frame, text="Date From:", bg="white").pack(side=LEFT, padx=5)
start_date = DateEntry(filter_frame, width=12)
start_date.pack(side=LEFT, padx=5)
Label(filter_frame, text="To:", bg="white").pack(side=LEFT)
end_date = DateEntry(filter_frame, width=12)
end_date.pack(side=LEFT, padx=5)
Button(filter_frame, text="Filter by Date", bg="#17a2b8", fg="white", command=filter_by_date).pack(side=LEFT, padx=10)

Label(filter_frame, text="Pharmacist:", bg="white").pack(side=LEFT, padx=10)
pharmacist_var = StringVar()
pharmacist_dropdown = ttk.Combobox(filter_frame, textvariable=pharmacist_var)
pharmacist_dropdown.pack(side=LEFT)
# Fill pharmacist dropdown
conn = get_connection()
cursor = conn.cursor()
cursor.execute("SELECT name FROM pharmacist")
pharmas = [row[0] for row in cursor.fetchall()]
cursor.close()
conn.close()
pharmas.insert(0, "All")
pharmacist_dropdown['values'] = pharmas
pharmacist_dropdown.current(0)
Button(filter_frame, text="Filter by Pharmacist", bg="#28a745", fg="white", command=filter_by_pharmacist).pack(side=LEFT, padx=10)

Label(filter_frame, text="Year:", bg="white").pack(side=LEFT, padx=10)
year_var = StringVar()
year_dropdown = ttk.Combobox(filter_frame, textvariable=year_var)
year_dropdown.pack(side=LEFT)
# Fill year dropdown from sales table
conn = get_connection()
cursor = conn.cursor()
cursor.execute("SELECT DISTINCT YEAR(sale_date) FROM sales ORDER BY sale_date DESC")
years = [str(row[0]) for row in cursor.fetchall()]
cursor.close()
conn.close()
years.insert(0, "All")
year_dropdown['values'] = years
year_dropdown.current(0)
Button(filter_frame, text="Filter by Year", bg="#ffc107", fg="white", command=filter_by_year).pack(side=LEFT, padx=10)

# Table
columns = ("ID", "Medicine", "Pharmacist", "Quantity", "Total Price", "Sale Date")
tree = ttk.Treeview(root, columns=columns, show="headings")
for col in columns:
    tree.heading(col, text=col)
tree.pack(fill=BOTH, expand=True, padx=20, pady=10)

# Total
total_label = Label(root, text="Total Sales: Rs. 0.00", font=("Arial", 14, "bold"))
total_label.pack(pady=10)

# Load all sales
load_all_sales()

root.mainloop()