from tkinter import *
from tkinter import messagebox
from PIL import Image, ImageTk
import os
import db_config  # ✅ import database config
import admin_dashboard

# ---------------- Functions ----------------
def login_admin():
    username = entry_user.get().strip()
    password = entry_pass.get().strip()

    if not username or not password:
        messagebox.showerror("Error", "Please enter username and password")
        return

    conn = db_config.get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM admin WHERE username=%s AND password=%s",
            (username, password)
        )
        result = cursor.fetchone()
        conn.close()

        if result:
            messagebox.showinfo("Success", "Login Successful")
            root.destroy()
            import admin_dashboard
            admin_dashboard.open_dashboard(username)  # pass the actual username
        else:
            messagebox.showerror("Error", "Invalid Username or Password")

def go_back():
    root.destroy()
    import main  # return to home page

def forgot_password():
    username = entry_user.get().strip()  # get the username typed in the Entry
    if not username:
        messagebox.showerror("Error", "Please enter your username first")
        return

    conn = db_config.get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT password FROM admin WHERE username=%s", (username,))
        result = cursor.fetchone()
        conn.close()
        if result:
            messagebox.showinfo("Forgot Password", f"Your username: {username}\nYour password: {result[0]}")
        else:
            messagebox.showerror("Error", "Username not found in database")

# ---------------- Window ----------------
root = Tk()
root.title("Admin Login")
root.state('zoomed')  # full screen

# ---------------- Background Image ----------------
bg_file = "background.jpg"  # your image
if not os.path.exists(bg_file):
    root.configure(bg="white")
else:
    bg_image = Image.open(bg_file)
    bg_image = bg_image.resize((root.winfo_screenwidth(), root.winfo_screenheight()))
    bg_photo = ImageTk.PhotoImage(bg_image)
    bg_label = Label(root, image=bg_photo)
    bg_label.place(x=0, y=0, relwidth=1, relheight=1)

# ---------------- Login Panel ----------------
panel_width = 500
panel_height = 450
panel = Frame(root, bg="#add8e6", bd=0)
panel.place(relx=0.5, rely=0.5, anchor="c", width=panel_width, height=panel_height)

# Panel Title
Label(panel, text="Admin Login", font=("Helvetica", 26, "bold"),
      fg="#003366", bg="#add8e6").pack(pady=25)

# Username
Label(panel, text="Username", font=("Helvetica", 14), bg="#add8e6", fg="black").pack(anchor="w", padx=50)
entry_user = Entry(panel, font=("Helvetica", 14), bd=2, relief="flat")
entry_user.pack(padx=50, pady=10, fill="x")

# Password
Label(panel, text="Password", font=("Helvetica", 14), bg="#add8e6", fg="black").pack(anchor="w", padx=50, pady=(15,0))
entry_pass = Entry(panel, show="*", font=("Helvetica", 14), bd=2, relief="flat")
entry_pass.pack(padx=50, pady=10, fill="x")

# Login Button
login_btn = Button(panel, text="Login", font=("Helvetica", 14, "bold"),
                   bg="#17a2b8", fg="white", bd=0, relief="flat", command=login_admin)
login_btn.pack(pady=(20, 20), ipadx=10, ipady=6)

# Forgot Password Button
forgot_btn = Button(panel, text="Forgot Password?", font=("Helvetica", 12, "italic"),
                    bg="#add8e6", fg="red", bd=0, relief="flat", command=forgot_password)
forgot_btn.pack(ipadx=5, ipady=3, pady=(0, 15))

# Back Button
back_btn = Button(panel, text="Go Back to Home Page", font=("Helvetica", 12, "underline"),
                  bg="#add8e6", fg="#003366", bd=0, relief="flat", command=go_back, cursor="hand2")
back_btn.pack(ipadx=5, ipady=3, pady=(0, 15))

root.mainloop()
