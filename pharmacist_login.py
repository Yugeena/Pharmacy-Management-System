from tkinter import *
from tkinter import messagebox, simpledialog
from PIL import Image, ImageTk
from db_config import get_connection  # reusable DB module
import os

# ---------------- Functions ----------------
def login_pharmacist():
    username = entry_user.get()
    password = entry_pass.get()

    conn = get_connection()
    if conn is None:
        messagebox.showerror("Error", "Database connection failed")
        return

    cursor = conn.cursor()
    cursor.execute("SELECT * FROM pharmacist WHERE username=%s AND password=%s", (username, password))
    user = cursor.fetchone()
    conn.close()

    if user:
        pharmacist_id = user[0]  # user[0] = ID of logged-in pharmacist
        messagebox.showinfo("Success", f"Welcome {user[3]}!")  # user[3] = name

        # Hide the login window instead of destroying
        root.withdraw()

        # Open dashboard in same Python process (no subprocess)
        import pharmacist_dashboard
        pharmacist_dashboard.open_dashboard(root, pharmacist_id)

    else:
        messagebox.showerror("Error", "Invalid Username or Password")


def change_password():
    username = entry_user.get()
    old_pass = entry_pass.get()

    if username == "" or old_pass == "":
        messagebox.showerror("Error", "Enter username and current password first")
        return

    conn = get_connection()
    if conn is None:
        messagebox.showerror("Error", "Database connection failed")
        return

    cursor = conn.cursor()
    cursor.execute("SELECT * FROM pharmacist WHERE username=%s AND password=%s", (username, old_pass))
    user = cursor.fetchone()

    if not user:
        messagebox.showerror("Error", "Invalid Username or Current Password")
        conn.close()
        return

    new_pass = simpledialog.askstring("Change Password", "Enter new password:", show="*")
    if new_pass:
        cursor.execute("UPDATE pharmacist SET password=%s WHERE username=%s", (new_pass, username))
        conn.commit()
        messagebox.showinfo("Success", "Password changed successfully!")
    conn.close()


def go_back():
    root.destroy()
    import main  # return to home page


# ---------------- Window ----------------
root = Tk()
root.title("Pharmacist Login")
root.state('zoomed')

# ---------------- Background Image ----------------
bg_file = "background.jpg"
if os.path.exists(bg_file):
    bg_image = Image.open(bg_file)
    bg_image = bg_image.resize((root.winfo_screenwidth(), root.winfo_screenheight()))
    bg_photo = ImageTk.PhotoImage(bg_image)
    bg_label = Label(root, image=bg_photo)
    bg_label.place(x=0, y=0, relwidth=1, relheight=1)
else:
    root.configure(bg="white")

# ---------------- Login Panel ----------------
panel = Frame(root, bg="#add8e6")
panel.place(relx=0.5, rely=0.5, anchor="c", width=500, height=450)

Label(panel, text="Pharmacist Login", font=("Helvetica", 26, "bold"), fg="#003366", bg="#add8e6").pack(pady=25)
Label(panel, text="Username", font=("Helvetica", 14), bg="#add8e6").pack(anchor="w", padx=50)
entry_user = Entry(panel, font=("Helvetica", 14))
entry_user.pack(padx=50, pady=10, fill="x")
Label(panel, text="Password", font=("Helvetica", 14), bg="#add8e6").pack(anchor="w", padx=50)
entry_pass = Entry(panel, font=("Helvetica", 14), show="*")
entry_pass.pack(padx=50, pady=10, fill="x")

Button(panel, text="Login", font=("Helvetica", 14, "bold"), bg="#28a745", fg="white",
       bd=0, relief="flat", command=login_pharmacist).pack(pady=(20, 15))
Button(panel, text="Change Password", font=("Helvetica", 12, "italic"), bg="#add8e6", fg="blue",
       bd=0, relief="flat", command=change_password, cursor="hand2").pack(pady=(0, 15))
Button(panel, text="Go Back to Home Page", font=("Helvetica", 12, "underline"), bg="#add8e6", fg="#003366",
       bd=0, relief="flat", command=go_back, cursor="hand2").pack(pady=(0, 15))

root.mainloop()
