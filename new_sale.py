from tkinter import *
from tkinter import messagebox
import db_config
import sys
from datetime import date, datetime
import subprocess

# ---------------- PHARMACIST ----------------
PHARMACIST_ID = int(sys.argv[1]) if len(sys.argv) > 1 else None
if PHARMACIST_ID is None:
    messagebox.showerror("Error", "Pharmacist ID not provided. Please login first.")
    exit()

# ---------------- GLOBAL ----------------
cart = []
total_amount = 0

# ---------------- WINDOW ----------------
root = Tk()
root.title("New Sale & Billing")
root.state('zoomed')

# ---------------- VARIABLES ----------------
med_id = IntVar()
med_name = StringVar()
med_price = DoubleVar()
med_stock = IntVar()
med_expiry = StringVar()

# ---------------- FUNCTIONS ----------------
def search_medicine():
    name = search_entry.get()
    if not name:
        messagebox.showerror("Error", "Enter medicine name")
        return

    conn = db_config.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, price, quantity, expiry_date FROM medicine WHERE name LIKE %s", (f"%{name}%",))
    result = cursor.fetchone()
    conn.close()

    if result:
        med_id.set(result[0])
        med_name.set(result[1])
        med_price.set(result[2])
        med_stock.set(result[3])
        med_expiry.set(str(result[4]))
    else:
        messagebox.showerror("Error", "Medicine not found")

def add_to_cart():
    global total_amount
    if not med_name.get():
        messagebox.showerror("Error", "Search medicine first")
        return

    try:
        qty = int(qty_entry.get())
        if qty <= 0:
            raise ValueError
    except:
        messagebox.showerror("Error", "Enter valid quantity")
        return

    # Expiry check
    if med_expiry.get() < str(date.today()):
        messagebox.showerror("Error", "Cannot sell expired medicine!")
        return

    # Stock check
    if qty > med_stock.get():
        messagebox.showerror("Error", "Not enough stock")
        return

    if med_stock.get() < 10:
        messagebox.showwarning("Warning", "Low stock!")

    price = med_price.get()
    subtotal = qty * price
    cart.append((med_id.get(), med_name.get(), qty, price, subtotal))

    listbox.insert(END, f"{med_name.get()} | {qty} x {price} = {subtotal}")

    total_amount += subtotal
    total_label.config(text=f"Total: Rs. {total_amount}")

def remove_item():
    global total_amount
    selected = listbox.curselection()
    if not selected:
        return

    index = selected[0]
    item = cart.pop(index)
    total_amount -= item[4]
    listbox.delete(index)
    total_label.config(text=f"Total: Rs. {total_amount}")

def show_bill_popup(items):
    total = sum([item[4] for item in items])
    today = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Fetch pharmacist name
    conn = db_config.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM pharmacist WHERE id=%s", (PHARMACIST_ID,))
    pharmacist = cursor.fetchone()
    pharmacist_name = pharmacist[0] if pharmacist else "Pharmacist"
    conn.close()

    bill_window = Toplevel()
    bill_window.title("Bill")
    bill_window.geometry("450x550")

    Label(bill_window, text="Pharmacy Bill", font=("Arial", 18, "bold")).pack(pady=10)

    text = Text(bill_window, width=55, height=30)
    text.pack(pady=10)

    # Header
    text.insert(END, f"Date: {today}\n")
    text.insert(END, f"Pharmacist: {pharmacist_name}\n")
    text.insert(END, "-"*50 + "\n")
    text.insert(END, "Medicine\tQty\tPrice\tSubtotal\n")
    text.insert(END, "-"*50 + "\n")

    for item in items:
        _, name, qty, price, subtotal = item
        text.insert(END, f"{name}\t{qty}\t{price}\t{subtotal}\n")

    text.insert(END, "-"*50 + "\n")
    text.insert(END, f"Total Amount: Rs. {total}\n")
    text.insert(END, "-"*50 + "\n")
    text.insert(END, "Thank you for your purchase!\n")

    text.config(state=DISABLED)

def generate_bill():
    global total_amount
    if not cart:
        messagebox.showerror("Error", "Cart is empty")
        return

    if not messagebox.askyesno("Confirm", "Generate bill?"):
        return

    conn = db_config.get_connection()
    cursor = conn.cursor()

    for item in cart:
        med_id_val, name, qty, price, subtotal = item
        cursor.execute("""
            INSERT INTO sales (medicine_id, pharmacist_id, quantity, total_price)
            VALUES (%s, %s, %s, %s)
        """, (med_id_val, PHARMACIST_ID, qty, subtotal))

        cursor.execute("""
            UPDATE medicine SET quantity = quantity - %s WHERE id=%s
        """, (qty, med_id_val))

    conn.commit()
    conn.close()

    # Show the bill
    show_bill_popup(cart)

    # Reset cart
    cart.clear()
    listbox.delete(0, END)
    total_amount = 0
    total_label.config(text="Total: Rs. 0")

def back_to_dashboard():
    root.destroy()
    subprocess.Popen(["python", "pharmacist_dashboard.py", str(PHARMACIST_ID)])

# ---------------- UI ----------------
top = Frame(root, bg="teal", height=60)
top.pack(fill="x")
Label(top, text="New Sale & Billing", bg="teal", fg="white", font=("Arial", 18, "bold")).pack(pady=10)

main = Frame(root, bg="white")
main.pack(fill=BOTH, expand=True, padx=20, pady=20)

# LEFT PANEL
left = Frame(main, bg="white", bd=2, relief="groove", width=250)
left.pack(side=LEFT, fill=Y, padx=(0,20))

Label(left, text="Search Medicine", bg="white", font=("Arial", 14, "bold")).pack(pady=10)
search_entry = Entry(left, width=25)
search_entry.pack(pady=5)
Button(left, text="Search", width=20, command=search_medicine).pack(pady=5)

Label(left, text="Name", bg="white").pack()
Entry(left, textvariable=med_name, state="readonly").pack()
Label(left, text="Price", bg="white").pack()
Entry(left, textvariable=med_price, state="readonly").pack()
Label(left, text="Stock", bg="white").pack()
Entry(left, textvariable=med_stock, state="readonly").pack()
Label(left, text="Expiry", bg="white").pack()
Entry(left, textvariable=med_expiry, state="readonly").pack()
Label(left, text="Quantity", bg="white").pack()
qty_entry = Entry(left)
qty_entry.pack(pady=5)
Button(left, text="Add to Cart", width=20, command=add_to_cart).pack(pady=10)

# RIGHT PANEL
right = Frame(main, bg="white", bd=2, relief="groove")
right.pack(side=RIGHT, fill=BOTH, expand=True)

Label(right, text="Cart", bg="white", font=("Arial", 16, "bold")).pack(pady=10)
listbox = Listbox(right, font=("Arial", 12))
listbox.pack(fill=BOTH, expand=True, padx=10, pady=10)
Button(right, text="Remove Selected", command=remove_item).pack(pady=5)
total_label = Label(right, text="Total: Rs. 0", bg="white", font=("Arial", 16, "bold"))
total_label.pack(pady=10)
Button(right, text="Generate Bill", bg="green", fg="white", font=("Arial", 12, "bold"), command=generate_bill).pack(pady=10)
Button(right, text="Go Back", bg="orange", fg="white", font=("Arial", 12, "bold"), command=back_to_dashboard).pack(pady=10)

# ---------------- RUN ----------------
root.mainloop()