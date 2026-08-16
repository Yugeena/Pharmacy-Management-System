from tkinter import *
from tkinter import messagebox
from PIL import Image, ImageTk
import subprocess
import mysql.connector
from mysql.connector import Error

# ---------------- Database Connection ----------------
def get_connection():
    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='',
            database='pharmacy_system'
        )
        return conn
    except Error as e:
        print("Error connecting to MySQL:", e)
        return None


# ---------------- Dashboard Function ----------------
def open_dashboard(username):

    root = Tk()
    root.title("Admin Dashboard")
    root.state('zoomed')
    root.configure(bg="white")

    # ---------------- Data Functions ----------------
    def get_total_pharmacists():
        conn = get_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM pharmacist")
            total = cursor.fetchone()[0]
            conn.close()
            return total
        return 0

    def get_total_companies():
        conn = get_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM company")
            total = cursor.fetchone()[0]
            conn.close()
            return total
        return 0

    def get_total_medicines():
        conn = get_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM medicine")
            total = cursor.fetchone()[0]
            conn.close()
            return total
        return 0

    # ✅ NEW: batch-based stock
    def get_total_stock():
        conn = get_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT SUM(quantity) FROM medicine_batch")
            total = cursor.fetchone()[0]
            conn.close()
            return total if total else 0
        return 0

    def get_today_sales():
        conn = get_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT SUM(total_price) FROM sales WHERE DATE(sale_date)=CURDATE()")
            total = cursor.fetchone()[0]
            conn.close()
            return total if total else 0
        return 0

    def get_total_sales():
        conn = get_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT SUM(total_price) FROM sales")
            total = cursor.fetchone()[0]
            conn.close()
            return total if total else 0
        return 0

    # ---------------- Navigation ----------------
    def logout():
        root.destroy()
        subprocess.Popen(["python", "main.py"])

    def manage_pharmacists():
        subprocess.Popen(["python", "manage_pharmacist.py"])

    def manage_medicine():
        subprocess.Popen(["python", "manage_medicine.py"])

    def manage_company():
        subprocess.Popen(["python", "manage_company.py"])

    def manage_stock():
        subprocess.Popen(["python", "manage_stock.py"])

    def view_reports():
        subprocess.Popen(["python", "sales_report.py"])

    # ---------------- Update Profile ----------------
    def update_profile():
        win = Toplevel(root)
        win.title("Update Profile")
        win.geometry("400x250")

        Label(win, text="Update Profile", font=("Arial", 16, "bold")).pack(pady=10)

        Label(win, text="Username:").pack()
        user_entry = Entry(win)
        user_entry.insert(0, username)
        user_entry.pack()

        Label(win, text="Password:").pack()
        pass_entry = Entry(win, show="*")
        pass_entry.pack()

        def save():
            conn = get_connection()
            if conn:
                cursor = conn.cursor()
                cursor.execute(
                    "UPDATE admin SET username=%s, password=%s WHERE username=%s",
                    (user_entry.get(), pass_entry.get(), username)
                )
                conn.commit()
                conn.close()
                messagebox.showinfo("Success", "Profile Updated")
                win.destroy()

        Button(win, text="Save", command=save).pack(pady=10)

    # ---------------- TOP BAR ----------------
    top = Frame(root, bg="#17a2b8", height=60)
    top.pack(fill="x")

    Label(
        top,
        text="Admin Dashboard",
        bg="#17a2b8",
        fg="white",
        font=("Arial", 18, "bold")
    ).pack(side=LEFT, padx=20)

    menu = Menu(root, tearoff=0)
    menu.add_command(label="Update Profile", command=update_profile)
    menu.add_separator()
    menu.add_command(label="Logout", command=logout)

    def show_menu(event):
        menu.tk_popup(event.x_root, event.y_root)

    user_btn = Button(
        top,
        text=username,
        bg="#17a2b8",
        fg="white",
        font=("Arial", 12, "bold"),
        bd=0
    )
    user_btn.pack(side=RIGHT, padx=20)
    user_btn.bind("<Button-1>", show_menu)

    # ---------------- MAIN ----------------
    main = Frame(root, bg="#f8f9fa")
    main.pack(fill=BOTH, expand=True, padx=50, pady=50)

    left = Frame(main, bg="white", bd=2, relief="groove")
    left.pack(side=LEFT, fill=Y, padx=(0, 20))

    Label(left, text="Admin Options", bg="white",
          font=("Arial", 16, "bold")).pack(pady=20)

    Button(left, text="Manage Pharmacists", width=20, command=manage_pharmacists).pack(pady=10)
    Button(left, text="Manage Medicine", width=20, command=manage_medicine).pack(pady=10)
    Button(left, text="Manage Company", width=20, command=manage_company).pack(pady=10)
    Button(left, text="Manage Stock", width=20, command=manage_stock).pack(pady=10)
    Button(left, text="View Reports", width=20, command=view_reports).pack(pady=10)

    # ---------------- RIGHT ----------------
    right = Frame(main, bg="#d0ebff", bd=2, relief="groove")
    right.pack(side=RIGHT, fill=BOTH, expand=True)

    Label(
        right,
        text=f"Welcome, {username}",
        bg="#d0ebff",
        font=("Arial", 22, "bold")
    ).pack(pady=20)

    # ---------------- CARDS ----------------
    def create_card(parent, title, value):
        frame = Frame(parent, bg="white", width=200, height=110, bd=1, relief="solid")
        frame.pack_propagate(False)

        Label(frame, text=title, bg="white", fg="#007bff",
              font=("Arial", 12, "bold")).pack(pady=(15, 5))

        Label(frame, text=value, bg="white",
              font=("Arial", 16, "bold")).pack()

        return frame

    cards = Frame(right, bg="#d0ebff")
    cards.pack(pady=20)

    def refresh_cards():
        for w in cards.winfo_children():
            w.destroy()

        card_data = [
            ("Pharmacists", get_total_pharmacists()),
            ("Companies", get_total_companies()),
            ("Medicines", get_total_medicines()),
            ("Total Stock", get_total_stock()),   # ✅ FIXED
            ("Today's Sales", get_today_sales()),
            ("Total Sales", get_total_sales())
        ]

        row = col = 0
        for title, value in card_data:
            card = create_card(cards, title, value)
            card.grid(row=row, column=col, padx=15, pady=15)
            col += 1
            if col > 2:
                col = 0
                row += 1

        root.after(5000, refresh_cards)

    refresh_cards()

    root.mainloop()


# ---------------- RUN ----------------
if __name__ == "__main__":
    open_dashboard("admin")
