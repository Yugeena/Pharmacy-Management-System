from tkinter import *
import db_config

# ---------------- DASHBOARD FUNCTION ----------------
def open_dashboard(previous_window, pharmacist_id):
    # ---------------- FETCH PHARMACIST NAME ----------------
    def get_pharmacist_name(pharmacist_id):
        conn = db_config.get_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM pharmacist WHERE id=%s", (pharmacist_id,))
            result = cursor.fetchone()
            conn.close()
            if result and result[0]:
                return result[0]
        return "Pharmacist"

    pharmacist_name = get_pharmacist_name(pharmacist_id)

    # ---------------- SALES DATA ----------------
    def get_today_sales():
        conn = db_config.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT SUM(total_price) FROM sales
            WHERE DATE(sale_date)=CURDATE() AND pharmacist_id=%s
        """, (pharmacist_id,))
        result = cursor.fetchone()[0]
        conn.close()
        return result if result else 0

    def get_total_sales():
        conn = db_config.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT SUM(total_price) FROM sales
            WHERE pharmacist_id=%s
        """, (pharmacist_id,))
        result = cursor.fetchone()[0]
        conn.close()
        return result if result else 0

    # ---------------- BUTTON FUNCTIONS ----------------
    def new_sale():
        import subprocess
        subprocess.Popen(["python", "new_sale.py", str(pharmacist_id)])

    def view_medicine():
        import subprocess
        subprocess.Popen(["python", "view_medicine.py", str(pharmacist_id)])

    def check_stock():
        import subprocess
        subprocess.Popen(["python", "check_stock.py", str(pharmacist_id)])

    def sales_report():
        import subprocess
        subprocess.Popen(["python", "pharmacist_sales.py", str(pharmacist_id)])

    def logout():
        dash_win.destroy()
        previous_window.deiconify()  # show login window again

    # ---------------- MAIN WINDOW ----------------
    dash_win = Toplevel(previous_window)
    dash_win.title("Pharmacist Dashboard")
    dash_win.state('zoomed')
    dash_win.config(bg="#f4f6f7")

    # ---------------- TOP BAR ----------------
    top = Frame(dash_win, bg="teal", height=60)
    top.pack(fill="x")

    Label(top, text="Pharmacist Dashboard", bg="teal",
          fg="white", font=("Arial", 20, "bold")).pack(side=LEFT, padx=20)

    profile_label = Label(top, text=f"{pharmacist_name} ▼", bg="teal",
                          fg="white", font=("Arial", 12, "bold"), cursor="hand2")
    profile_label.pack(side=RIGHT, padx=20)

    profile_menu = Menu(dash_win, tearoff=0)
    profile_menu.add_command(label="Logout", command=logout)

    def show_profile_menu(event):
        profile_menu.tk_popup(event.x_root, event.y_root)

    profile_label.bind("<Button-1>", show_profile_menu)

    # ---------------- MAIN FRAME ----------------
    main = Frame(dash_win, bg="#f4f6f7")
    main.pack(fill=BOTH, expand=True, padx=20, pady=20)

    # ---------------- LEFT PANEL ----------------
    left = Frame(main, bg="white", bd=2, relief="groove")
    left.pack(side=LEFT, fill=Y, padx=(0, 20))

    Label(left, text="Options", bg="white",
          font=("Arial", 16, "bold")).pack(pady=20)

    def styled_btn(parent, text, cmd):
        return Button(parent, text=text, command=cmd,
                      font=("Arial", 11, "bold"),
                      bg="#17a2b8", fg="white",
                      activebackground="#138496",
                      width=22, height=2, bd=0)

    styled_btn(left, "🧾 New Sale & Billing", new_sale).pack(pady=10)
    styled_btn(left, "💊 View Medicines", view_medicine).pack(pady=10)
    styled_btn(left, "📦 Check Stock", check_stock).pack(pady=10)
    styled_btn(left, "📊 Sales Report", sales_report).pack(pady=10)
    styled_btn(left, "🚪 Logout", logout).pack(pady=10)

    # ---------------- RIGHT PANEL ----------------
    right = Frame(main, bg="#eaf2f8", bd=2, relief="groove")
    right.pack(side=RIGHT, fill=BOTH, expand=True)

    Label(right, text=f"Welcome, {pharmacist_name}",
          bg="#eaf2f8", font=("Arial", 26, "bold")).pack(pady=30)

    # ---------------- CARDS ----------------
    cards = Frame(right, bg="#eaf2f8")
    cards.pack(pady=20)

    def create_card(parent, title, value):
        frame = Frame(parent, bg="white", width=250, height=120,
                      bd=1, relief="solid")
        frame.pack_propagate(False)
        frame.pack(side=LEFT, padx=20)

        Label(frame, text=title, bg="white",
              fg="#007bff", font=("Arial", 13, "bold")).pack(pady=15)

        Label(frame, text=f"Rs. {value}", bg="white",
              font=("Arial", 18, "bold")).pack()

    # ---------------- REFRESH ----------------
    def refresh_cards():
        for widget in cards.winfo_children():
            widget.destroy()

        create_card(cards, "Today's Sales", get_today_sales())
        create_card(cards, "Total Sales", get_total_sales())

        dash_win.after(5000, refresh_cards)

    refresh_cards()

    # ---------------- RUN ----------------
    dash_win.mainloop()