from tkinter import *
from tkinter import messagebox, ttk
import db_config
import sys
from datetime import date, datetime
import subprocess

# ---------------- PHARMACIST ----------------
PHARMACIST_ID = int(sys.argv[1]) if len(sys.argv) > 1 else None

if PHARMACIST_ID is None:
    messagebox.showerror("Error", "Pharmacist ID not provided")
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

# ---------------- SEARCH ----------------
def search_medicine():
    name = search_entry.get().strip()

    if not name:
        messagebox.showerror("Error", "Enter medicine name")
        return

    conn = db_config.get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name
        FROM medicine
        WHERE name LIKE %s
        LIMIT 1
    """, (f"%{name}%",))

    med = cursor.fetchone()

    if not med:
        conn.close()
        messagebox.showerror("Error", "Medicine not found")
        return

    mid = med[0]

    cursor.execute("""
        SELECT batch_id, price, quantity, expiry_date
        FROM medicine_batch
        WHERE medicine_id=%s
        ORDER BY expiry_date ASC
    """, (mid,))

    batches = cursor.fetchall()
    conn.close()

    today = date.today()
    selected = None

    for b in batches:
        batch_id, price, qty, expiry = b

        if isinstance(expiry, str):
            expiry = datetime.strptime(expiry, "%Y-%m-%d").date()

        if expiry >= today and qty > 0:
            selected = b
            break

    if not selected:
        messagebox.showerror("Error", "No valid stock available")
        return

    batch_id, price, qty, expiry = selected

    med_id.set(mid)
    med_name.set(med[1])
    med_price.set(price)
    med_stock.set(qty)
    med_expiry.set(str(expiry))

    # store batch for cart use
    med_id.batch_id = batch_id


# ---------------- ADD TO CART ----------------
def add_to_cart():
    global total_amount

    if med_name.get() == "":
        messagebox.showerror("Error", "Search medicine first")
        return

    try:
        qty = int(qty_entry.get())
        if qty <= 0:
            raise ValueError
    except:
        messagebox.showerror("Error", "Invalid quantity")
        return

    expiry = datetime.strptime(med_expiry.get(), "%Y-%m-%d").date()

    if expiry < date.today():
        messagebox.showerror("Error", "Expired medicine")
        return

    if qty > med_stock.get():
        messagebox.showerror("Error", "Not enough stock")
        return

    batch_id = getattr(med_id, "batch_id", None)

    price = med_price.get()
    subtotal = qty * price

    cart.append((med_id.get(), batch_id, med_name.get(), qty, price, subtotal))

    listbox.insert(END, f"{med_name.get()} | {qty} x {price} = {subtotal}")

    total_amount += subtotal
    total_label.config(text=f"Total: Rs. {total_amount}")


# ---------------- REMOVE ----------------
def remove_item():
    global total_amount

    selected = listbox.curselection()
    if not selected:
        return

    item = cart.pop(selected[0])
    total_amount -= item[5]

    listbox.delete(selected[0])
    total_label.config(text=f"Total: Rs. {total_amount}")


# ---------------- BILL POPUP ----------------
def show_bill(items):
    bill = Toplevel()
    bill.title("Bill")
    bill.geometry("500x600")

    text = Text(bill, font=("Arial", 12))
    text.pack(fill=BOTH, expand=True)

    text.insert(END, "======= PHARMACY BILL =======\n\n")

    for item in items:
        _, _, name, qty, price, subtotal = item
        text.insert(END, f"{name} | {qty} x {price} = {subtotal}\n")

    text.insert(END, "\n---------------------------\n")
    text.insert(END, f"TOTAL: Rs. {total_amount}\n")
    text.insert(END, "Thank you!\n")

    text.config(state=DISABLED)


# ---------------- GENERATE BILL ----------------
def generate_bill():
    global total_amount

    if not cart:
        messagebox.showerror("Error", "Cart empty")
        return

    conn = db_config.get_connection()
    cursor = conn.cursor()

    for item in cart:
        mid, batch_id, name, qty, price, subtotal = item

        cursor.execute("""
            UPDATE medicine_batch
            SET quantity = quantity - %s
            WHERE batch_id = %s
        """, (qty, batch_id))

        cursor.execute("""
            INSERT INTO sales (medicine_id, pharmacist_id, quantity, total_price)
            VALUES (%s, %s, %s, %s)
        """, (mid, PHARMACIST_ID, qty, subtotal))

    conn.commit()
    conn.close()

    show_bill(cart)

    cart.clear()
    listbox.delete(0, END)
    total_amount = 0
    total_label.config(text="Total: Rs. 0")


# ---------------- BACK ----------------
def back():
    root.destroy()
    subprocess.Popen(["python", "pharmacist_dashboard.py", str(PHARMACIST_ID)])


# ---------------- UI ----------------
top = Frame(root, bg="teal", height=60)
top.pack(fill="x")

Label(top, text="New Sale & Billing", bg="teal", fg="white",
      font=("Arial", 18, "bold")).pack(pady=10)

main = Frame(root)
main.pack(fill=BOTH, expand=True)

# LEFT
left = Frame(main)
left.pack(side=LEFT, fill=Y)

Label(left, text="Search Medicine").pack()

search_entry = Entry(left, width=25)
search_entry.pack(pady=5)

Button(left, text="Search", command=search_medicine).pack()

Label(left, text="Name").pack()
Entry(left, textvariable=med_name, state="readonly").pack()

Label(left, text="Price").pack()
Entry(left, textvariable=med_price, state="readonly").pack()

Label(left, text="Stock").pack()
Entry(left, textvariable=med_stock, state="readonly").pack()

Label(left, text="Expiry").pack()
Entry(left, textvariable=med_expiry, state="readonly").pack()

qty_entry = Entry(left)
qty_entry.pack()

Button(left, text="Add to Cart", command=add_to_cart).pack()

# RIGHT
right = Frame(main)
right.pack(side=RIGHT, fill=BOTH, expand=True)

# BIG FONT CART LIST
listbox = Listbox(right, font=("Arial", 16))  # 👈 BIGGER FONT
listbox.pack(fill=BOTH, expand=True)

Button(right, text="Remove", command=remove_item).pack()

total_label = Label(right, text="Total: Rs. 0", font=("Arial", 16, "bold"))
total_label.pack()

Button(right, text="Generate Bill", command=generate_bill).pack()
Button(right, text="Back", command=back).pack()

root.mainloop()
