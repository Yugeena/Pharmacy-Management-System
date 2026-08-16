from tkinter import *
from tkinter import messagebox, ttk
from db_config import get_connection

# ---------------- FUNCTIONS ----------------
def load_data():
    for row in tree.get_children():
        tree.delete(row)
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, email, phone, address FROM company")
    rows = cursor.fetchall()
    for row in rows:
        tree.insert("", END, values=row)
    conn.close()

def add_company():
    name = entry_name.get()
    email = entry_email.get()
    phone = entry_phone.get()
    address = entry_address.get("1.0", END).strip()

    if name == "":
        messagebox.showerror("Error", "Company name required")
        return

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO company (name, email, phone, address) VALUES (%s,%s,%s,%s)",
            (name, email, phone, address)
        )
        conn.commit()
        messagebox.showinfo("Success", "Company Added")
        load_data()
        clear_form()
    except Exception as e:
        messagebox.showerror("Error", f"Error: {e}")
    conn.close()

def update_company():
    selected = tree.selection()
    if not selected:
        messagebox.showerror("Error", "Select a company")
        return
    cid = tree.item(selected[0])['values'][0]

    name = entry_name.get()
    email = entry_email.get()
    phone = entry_phone.get()
    address = entry_address.get("1.0", END).strip()

    if name == "":
        messagebox.showerror("Error", "Company name required")
        return

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE company SET name=%s, email=%s, phone=%s, address=%s WHERE id=%s",
            (name, email, phone, address, cid)
        )
        conn.commit()
        messagebox.showinfo("Updated", "Company Updated")
        load_data()
        clear_form()
    except Exception as e:
        messagebox.showerror("Error", f"Error: {e}")
    conn.close()

def delete_company():
    selected = tree.selection()
    if not selected:
        messagebox.showerror("Error", "Select a company")
        return
    cid = tree.item(selected[0])['values'][0]

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM company WHERE id=%s", (cid,))
    conn.commit()
    conn.close()

    messagebox.showinfo("Deleted", "Company Removed")
    load_data()
    clear_form()

def select_company(event):
    selected = tree.selection()
    if selected:
        values = tree.item(selected[0])['values']
        entry_name.delete(0, END)
        entry_name.insert(0, values[1])
        entry_email.delete(0, END)
        entry_email.insert(0, values[2])
        entry_phone.delete(0, END)
        entry_phone.insert(0, values[3])
        entry_address.delete("1.0", END)
        entry_address.insert(END, values[4])

def clear_form():
    entry_name.delete(0, END)
    entry_email.delete(0, END)
    entry_phone.delete(0, END)
    entry_address.delete("1.0", END)

def go_back():
    root.destroy()
    import admin_dashboard

# ---------------- UI ----------------
root = Tk()
root.title("Manage Companies")
root.state("zoomed")

# Top Bar
top = Frame(root, bg="#17a2b8", height=60)
top.pack(fill="x")
Label(top, text="Manage Companies", bg="#17a2b8",
      fg="white", font=("Arial", 18, "bold")).pack(side=LEFT, padx=20)
Button(top, text="Back", command=go_back).pack(side=RIGHT, padx=20, pady=10)

# Left Form
left = Frame(root, bg="white")
left.pack(side=LEFT, fill=Y, padx=20, pady=20)
Label(left, text="Add / Update Company", font=("Arial", 16, "bold"), bg="white").pack(pady=10)

Label(left, text="Company Name", bg="white").pack(anchor="w")
entry_name = Entry(left, width=30)
entry_name.pack(pady=5)

Label(left, text="Email", bg="white").pack(anchor="w")
entry_email = Entry(left, width=30)
entry_email.pack(pady=5)

Label(left, text="Phone", bg="white").pack(anchor="w")
entry_phone = Entry(left, width=30)
entry_phone.pack(pady=5)

Label(left, text="Address", bg="white").pack(anchor="w")
entry_address = Text(left, width=30, height=4)
entry_address.pack(pady=5)

Button(left, text="Add", bg="#28a745", fg="white", command=add_company).pack(pady=5)
Button(left, text="Update", bg="#ffc107", fg="white", command=update_company).pack(pady=5)
Button(left, text="Clear Form", bg="#6c757d", fg="white", command=clear_form).pack(pady=5)

# Right Table
right = Frame(root, bg="#f8f9fa")
right.pack(side=RIGHT, fill=BOTH, expand=True, padx=20, pady=20)
Label(right, text="Company List", font=("Arial", 16, "bold"), bg="#f8f9fa").pack(pady=10)

columns = ("ID", "Name", "Email", "Phone", "Address")
tree = ttk.Treeview(right, columns=columns, show="headings")
for col in columns:
    tree.heading(col, text=col)
tree.pack(fill=BOTH, expand=True)
tree.bind("<<TreeviewSelect>>", select_company)

Button(right, text="Delete Selected", bg="#dc3545", fg="white", command=delete_company).pack(pady=10)

# Load data
load_data()

root.mainloop()
