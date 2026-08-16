from tkinter import *
from tkinter import messagebox, ttk
from db_config import get_connection

# ---------------- FUNCTIONS ----------------
def load_data():
    for row in tree.get_children():
        tree.delete(row)
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, username, gender, email, phone FROM pharmacist")
    rows = cursor.fetchall()
    for row in rows:
        tree.insert("", END, values=row)
    conn.close()

def add_pharmacist():
    name = entry_name.get()
    username = entry_user.get()
    password = entry_pass.get()
    gender = gender_var.get()
    email = entry_email.get()
    phone = entry_phone.get()

    if name == "" or username == "" or password == "":
        messagebox.showerror("Error", "Name, Username, and Password are required")
        return

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO pharmacist (name, username, password, gender, email, phone) VALUES (%s,%s,%s,%s,%s,%s)",
            (name, username, password, gender, email, phone)
        )
        conn.commit()
        messagebox.showinfo("Success", "Pharmacist Added")
        load_data()
        clear_form()
    except:
        messagebox.showerror("Error", "Username already exists")
    conn.close()

def delete_pharmacist():
    selected = tree.selection()
    if not selected:
        messagebox.showerror("Error", "Select a pharmacist")
        return
    pid = tree.item(selected[0])['values'][0]

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM pharmacist WHERE id=%s", (pid,))
    conn.commit()
    conn.close()

    messagebox.showinfo("Deleted", "Pharmacist Removed")
    load_data()
    clear_form()

def update_pharmacist():
    selected = tree.selection()
    if not selected:
        messagebox.showerror("Error", "Select a pharmacist")
        return
    pid = tree.item(selected[0])['values'][0]

    name = entry_name.get()
    username = entry_user.get()
    password = entry_pass.get()
    gender = gender_var.get()
    email = entry_email.get()
    phone = entry_phone.get()

    if name == "" or username == "":
        messagebox.showerror("Error", "Name and Username are required")
        return

    conn = get_connection()
    cursor = conn.cursor()
    try:
        if password:
            cursor.execute(
                "UPDATE pharmacist SET name=%s, username=%s, password=%s, gender=%s, email=%s, phone=%s WHERE id=%s",
                (name, username, password, gender, email, phone, pid)
            )
        else:
            cursor.execute(
                "UPDATE pharmacist SET name=%s, username=%s, gender=%s, email=%s, phone=%s WHERE id=%s",
                (name, username, gender, email, phone, pid)
            )
        conn.commit()
        messagebox.showinfo("Updated", "Pharmacist Updated")
        load_data()
        clear_form()
    except:
        messagebox.showerror("Error", "Username already exists")
    conn.close()

def select_pharmacist(event):
    selected = tree.selection()
    if selected:
        values = tree.item(selected[0])['values']
        entry_name.delete(0, END)
        entry_name.insert(0, values[1])
        entry_user.delete(0, END)
        entry_user.insert(0, values[2])
        entry_pass.delete(0, END)  # leave blank for password
        gender_var.set(values[3])
        entry_email.delete(0, END)
        entry_email.insert(0, values[4])
        entry_phone.delete(0, END)
        entry_phone.insert(0, values[5])

def clear_form():
    entry_name.delete(0, END)
    entry_user.delete(0, END)
    entry_pass.delete(0, END)
    gender_var.set("Male")
    entry_email.delete(0, END)
    entry_phone.delete(0, END)

def go_back():
    root.destroy()
    import admin_dashboard

# ---------------- UI ----------------
root = Tk()
root.title("Manage Pharmacists")
root.state("zoomed")

# Top Bar
top = Frame(root, bg="#17a2b8", height=60)
top.pack(fill="x")
Label(top, text="Manage Pharmacists", bg="#17a2b8",
      fg="white", font=("Arial", 18, "bold")).pack(side=LEFT, padx=20)
Button(top, text="Back", command=go_back).pack(side=RIGHT, padx=20, pady=10)

# Left Form
left = Frame(root, bg="white")
left.pack(side=LEFT, fill=Y, padx=20, pady=20)
Label(left, text="Add / Update Pharmacist", font=("Arial", 16, "bold"), bg="white").pack(pady=10)

Label(left, text="Name", bg="white").pack(anchor="w")
entry_name = Entry(left)
entry_name.pack(pady=5)

Label(left, text="Username", bg="white").pack(anchor="w")
entry_user = Entry(left)
entry_user.pack(pady=5)

Label(left, text="Password", bg="white").pack(anchor="w")
entry_pass = Entry(left, show="*")
entry_pass.pack(pady=5)

Label(left, text="Gender", bg="white").pack(anchor="w")
gender_var = StringVar()
gender_var.set("Male")
OptionMenu(left, gender_var, "Male", "Female", "Other").pack(pady=5)

Label(left, text="Email", bg="white").pack(anchor="w")
entry_email = Entry(left)
entry_email.pack(pady=5)

Label(left, text="Phone", bg="white").pack(anchor="w")
entry_phone = Entry(left)
entry_phone.pack(pady=5)

Button(left, text="Add", bg="#28a745", fg="white", command=add_pharmacist).pack(pady=5)
Button(left, text="Update", bg="#ffc107", fg="white", command=update_pharmacist).pack(pady=5)
Button(left, text="Clear Form", bg="#6c757d", fg="white", command=clear_form).pack(pady=5)

# Right Table
right = Frame(root, bg="#f8f9fa")
right.pack(side=RIGHT, fill=BOTH, expand=True, padx=20, pady=20)
Label(right, text="Pharmacist List", font=("Arial", 16, "bold"), bg="#f8f9fa").pack(pady=10)

columns = ("ID", "Name", "Username", "Gender", "Email", "Phone")
tree = ttk.Treeview(right, columns=columns, show="headings")
for col in columns:
    tree.heading(col, text=col)
tree.pack(fill=BOTH, expand=True)
tree.bind("<<TreeviewSelect>>", select_pharmacist)

Button(right, text="Delete Selected", bg="#dc3545", fg="white", command=delete_pharmacist).pack(pady=10)

# Load data
load_data()

root.mainloop()
