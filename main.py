from tkinter import *
from PIL import Image, ImageTk
import subprocess

def open_admin(event=None):
    subprocess.Popen(["python", "admin_login.py"])

def open_pharmacist(event=None):
    subprocess.Popen(["python", "pharmacist_login.py"])

root = Tk()
root.title("PMS")
root.state('zoomed')  # Open maximized
root.configure(bg="white")

# ---------------- Navbar ----------------
top = Frame(root, bg="#17a2b8", height=60)
top.pack(fill="x")

Label(top, text="PMS", bg="#17a2b8", fg="white",
      font=("Arial", 18, "bold")).pack(side="left", padx=20)

# Links on right
links_frame = Frame(top, bg="#17a2b8")
links_frame.pack(side="right", padx=20)

home_link = Label(links_frame, text="Home", bg="#17a2b8", fg="white",
                  font=("Arial", 12, "bold"), cursor="hand2")
home_link.pack(side=LEFT, padx=10)

admin_link = Label(links_frame, text="Admin", bg="#17a2b8", fg="white",
                   font=("Arial", 12, "bold"), cursor="hand2")
admin_link.pack(side=LEFT, padx=10)
admin_link.bind("<Button-1>", open_admin)

pharm_link = Label(links_frame, text="Pharmacist", bg="#17a2b8", fg="white",
                   font=("Arial", 12, "bold"), cursor="hand2")
pharm_link.pack(side=LEFT, padx=10)
pharm_link.bind("<Button-1>", open_pharmacist)




# Main container frame
main_frame = Frame(root, bg="white")
main_frame.pack(fill=BOTH, expand=True, padx=50, pady=50)

# Left: Text frame
text_frame = Frame(main_frame, bg="white")
text_frame.pack(side=LEFT, padx=(150,50), pady=50)

Label(text_frame, text="Pharmacy", font=("Helvetica", 44), bg="white", fg="#2F3E4E").pack(anchor="w")
Label(text_frame, text="Management", font=("Helvetica", 44), bg="white", fg="#2F3E4E").pack(anchor="w")
Label(text_frame, text="System.", font=("Helvetica", 44, "bold"), bg="white", fg="#2F3E4E").pack(anchor="w", pady=(0,10))

# Right: Image
img = Image.open("home.jpg")
img = img.resize((500, 400))  # Adjust as needed
photo = ImageTk.PhotoImage(img)

img_label = Label(main_frame, image=photo, bg="white")
img_label.image = photo
img_label.pack(side=RIGHT, padx=(0,50))

# Vertically center both
main_frame.update_idletasks()  # Needed to calculate sizesp
text_frame.pack_propagate(False)
img_label.pack_propagate(False)

root.mainloop()
