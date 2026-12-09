

import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os
import shutil
from datetime import date

# ================= DATABASE =================

DB_FILE = "campusfind.db"

def connect_db():
    return sqlite3.connect(DB_FILE)


def setup_database():
    if os.path.exists(DB_FILE):
        try:
            db = sqlite3.connect(DB_FILE)
            columns = db.execute(
                "PRAGMA table_info(items)"
            ).fetchall()

            names = [col[1] for col in columns]

            required = [
                "id", "name", "category", "item_type",
                "location", "item_date", "description",
                "contact", "status"
            ]

            db.close()

            if columns and not all(c in names for c in required):
                backup = "campusfind_old_backup.db"

                if not os.path.exists(backup):
                    shutil.copy2(DB_FILE, backup)

                os.remove(DB_FILE)

        except sqlite3.Error:
            backup = "campusfind_old_backup.db"

            if not os.path.exists(backup):
                shutil.copy2(DB_FILE, backup)

            os.remove(DB_FILE)

    with connect_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                item_type TEXT NOT NULL,
                location TEXT NOT NULL,
                item_date TEXT NOT NULL,
                description TEXT,
                contact TEXT,
                status TEXT DEFAULT 'Active'
            )
        """)


# ================= COLORS =================

BLUE = "#173B68"
GREEN = "#159669"
ORANGE = "#D97706"
WHITE = "#FFFFFF"
BG = "#F1F5F9"

setup_database()

# ================= MAIN WINDOW =================

root = tk.Tk()
root.title("CampusFind - Lost & Found System")
root.geometry("1200x750")
root.minsize(1000, 650)
root.configure(bg=BG)

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    rowheight=30,
    font=("Arial", 10),
    background=WHITE,
    fieldbackground=WHITE
)

style.configure(
    "Treeview.Heading",
    background=BLUE,
    foreground=WHITE,
    font=("Arial", 10, "bold")
)

# ================= HEADER =================

header = tk.Frame(root, bg=BLUE, height=100)
header.pack(fill="x")

tk.Label(
    header,
    text="CampusFind",
    font=("Arial", 29, "bold"),
    bg=BLUE,
    fg=WHITE
).pack(pady=(12, 0))

tk.Label(
    header,
    text="University Lost & Found Management System",
    font=("Arial", 12),
    bg=BLUE,
    fg=WHITE
).pack()

# ================= DASHBOARD =================

dashboard = tk.Frame(root, bg=BG)
dashboard.pack(fill="x", padx=20, pady=15)


def create_card(title, color):
    card = tk.Frame(dashboard, bg=WHITE, padx=20, pady=12)
    card.pack(side="left", expand=True, fill="x", padx=7)

    number = tk.Label(
        card,
        text="0",
        font=("Arial", 25, "bold"),
        fg=color,
        bg=WHITE
    )
    number.pack()

    tk.Label(
        card,
        text=title,
        font=("Arial", 10, "bold"),
        bg=WHITE
    ).pack()

    return number


lost_count = create_card("LOST ITEMS", ORANGE)
found_count = create_card("FOUND ITEMS", GREEN)
recovered_count = create_card("RECOVERED ITEMS", BLUE)
total_count = create_card("TOTAL REPORTS", "#64748B")

# ================= MAIN CONTENT =================

main = tk.Frame(root, bg=BG)
main.pack(fill="both", expand=True, padx=20, pady=5)

# ================= REPORT FORM =================

form = tk.LabelFrame(
    main,
    text=" REPORT AN ITEM ",
    font=("Arial", 13, "bold"),
    bg=WHITE,
    fg=BLUE,
    padx=15,
    pady=12
)
form.pack(side="left", fill="y", padx=(0, 15))

fields = {}


def add_field(label, row, options=None):
    tk.Label(
        form,
        text=label,
        font=("Arial", 10, "bold"),
        bg=WHITE
    ).grid(row=row, column=0, sticky="w", pady=8)

    if options:
        widget = ttk.Combobox(
            form,
            values=options,
            state="readonly",
            width=22
        )
        widget.current(0)
    else:
        widget = tk.Entry(form, width=25, font=("Arial", 10))

    widget.grid(row=row, column=1, padx=5, pady=8)
    fields[label] = widget


add_field("Item Name", 0)
add_field("Category", 1, [
    "ID Card", "Books", "Wallet",
    "Mobile Phone", "Laptop", "Keys",
    "Water Bottle", "Clothing", "Other"
])
add_field("Item Type", 2, ["Lost", "Found"])
add_field("Location", 3)
add_field("Date (YYYY-MM-DD)", 4)
add_field("Contact", 5)
add_field("Description", 6)


def get_value(label):
    return fields[label].get().strip()


def clear_form():
    for widget in fields.values():
        if isinstance(widget, ttk.Combobox):
            widget.current(0)
        else:
            widget.delete(0, tk.END)


# ================= SUBMIT REPORT =================

def submit_item():
    name = get_value("Item Name")
    category = get_value("Category")
    item_type = get_value("Item Type")
    location = get_value("Location")
    item_date = get_value("Date (YYYY-MM-DD)")
    contact = get_value("Contact")
    description = get_value("Description")

    if not name or not location:
        messagebox.showwarning(
            "Missing Information",
            "Please enter Item Name and Location."
        )
        return

    if not item_date:
        item_date = date.today().isoformat()

    try:
        date.fromisoformat(item_date)
    except ValueError:
        messagebox.showerror(
            "Invalid Date",
            "Use YYYY-MM-DD date format."
        )
        return

    try:
        with connect_db() as db:
            db.execute("""
                INSERT INTO items (
                    name, category, item_type, location,
                    item_date, description, contact, status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, 'Active')
            """, (
                name, category, item_type, location,
                item_date, description, contact
            ))

        refresh_data()
        clear_form()

        messagebox.showinfo(
            "Success",
            name + " reported successfully as " + item_type
        )

    except sqlite3.Error as error:
        messagebox.showerror("Database Error", str(error))


tk.Button(
    form,
    text="SUBMIT REPORT",
    command=submit_item,
    bg=GREEN,
    fg=WHITE,
    font=("Arial", 10, "bold"),
    width=24,
    pady=10,
    relief="flat"
).grid(row=7, column=0, columnspan=2, pady=12)

tk.Button(
    form,
    text="CLEAR FORM",
    command=clear_form,
    bg="#64748B",
    fg=WHITE,
    width=24,
    pady=9,
    relief="flat"
).grid(row=8, column=0, columnspan=2)

# ================= RECORDS SECTION =================

right = tk.Frame(main, bg=WHITE)
right.pack(side="right", fill="both", expand=True)

tk.Label(
    right,
    text="LOST & FOUND RECORDS",
    font=("Arial", 16, "bold"),
    bg=WHITE,
    fg=BLUE
).pack(anchor="w", padx=15, pady=15)

# ================= SEARCH =================

search_frame = tk.Frame(right, bg=WHITE)
search_frame.pack(fill="x", padx=15)

search_var = tk.StringVar()
filter_var = tk.StringVar(value="All")

tk.Entry(
    search_frame,
    textvariable=search_var,
    font=("Arial", 11)
).pack(side="left", fill="x", expand=True, ipady=8)

filter_box = ttk.Combobox(
    search_frame,
    textvariable=filter_var,
    values=["All", "Lost", "Found", "Recovered"],
    state="readonly",
    width=13
)
filter_box.pack(side="right", padx=7)

# ================= TABLE =================

table_frame = tk.Frame(right, bg=WHITE)
table_frame.pack(fill="both", expand=True, padx=15, pady=15)

columns = (
    "ID", "Item Name", "Category",
    "Type", "Location", "Status"
)

tree = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings"
)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=90, anchor="center")

tree.column("Item Name", width=125)
tree.column("Location", width=110)

scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=tree.yview
)

tree.configure(yscrollcommand=scrollbar.set)
tree.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

tree.tag_configure("Lost", foreground=ORANGE)
tree.tag_configure("Found", foreground=GREEN)
tree.tag_configure("Recovered", foreground=BLUE)

# ================= DASHBOARD UPDATE =================

def update_dashboard():
    with connect_db() as db:
        lost = db.execute("""
            SELECT COUNT(*) FROM items
            WHERE item_type='Lost' AND status='Active'
        """).fetchone()[0]

        found = db.execute("""
            SELECT COUNT(*) FROM items
            WHERE item_type='Found' AND status='Active'
        """).fetchone()[0]

        recovered = db.execute("""
            SELECT COUNT(*) FROM items
            WHERE status='Recovered'
        """).fetchone()[0]

        total = db.execute(
            "SELECT COUNT(*) FROM items"
        ).fetchone()[0]

    lost_count.config(text=str(lost))
    found_count.config(text=str(found))
    recovered_count.config(text=str(recovered))
    total_count.config(text=str(total))


# ================= REFRESH TABLE =================

def refresh_data():
    for row in tree.get_children():
        tree.delete(row)

    search = search_var.get().lower()
    selected_filter = filter_var.get()

    with connect_db() as db:
        records = db.execute("""
            SELECT id, name, category, item_type,
                   location, status
            FROM items
            ORDER BY id DESC
        """).fetchall()

    for item in records:
        item_id, name, category, item_type, location, status = item

        if selected_filter == "Lost":
            if item_type != "Lost" or status != "Active":
                continue

        elif selected_filter == "Found":
            if item_type != "Found" or status != "Active":
                continue

        elif selected_filter == "Recovered":
            if status != "Recovered":
                continue

        searchable = f"{name} {category} {item_type} {location}".lower()

        if search not in searchable:
            continue

        tag = "Recovered" if status == "Recovered" else item_type

        tree.insert(
            "",
            "end",
            values=item,
            tags=(tag,)
        )

    update_dashboard()


# ================= VIEW DETAILS =================

def view_details():
    selected = tree.selection()

    if not selected:
        messagebox.showwarning(
            "Select Item",
            "Please select an item first."
        )
        return

    item_id = tree.item(selected[0], "values")[0]

    with connect_db() as db:
        item = db.execute(
            "SELECT * FROM items WHERE id=?",
            (item_id,)
        ).fetchone()

    if item:
        details = f"""
ITEM DETAILS

Item Name: {item[1]}
Category: {item[2]}
Type: {item[3]}
Location: {item[4]}
Date: {item[5]}
Description: {item[6]}
Contact: {item[7]}
Status: {item[8]}
"""
        messagebox.showinfo("Item Details", details)


# ================= MARK RECOVERED =================

def mark_recovered():
    selected = tree.selection()

    if not selected:
        messagebox.showwarning(
            "Select Item",
            "Please select an item first."
        )
        return

    item = tree.item(selected[0], "values")

    if item[5] == "Recovered":
        messagebox.showinfo(
            "Information",
            "This item is already recovered."
        )
        return

    confirm = messagebox.askyesno(
        "Confirm Recovery",
        "Has this item been returned to its owner?"
    )

    if confirm:
        try:
            with connect_db() as db:
                db.execute("""
                    UPDATE items
                    SET status='Recovered'
                    WHERE id=?
                """, (item[0],))

            refresh_data()

            messagebox.showinfo(
                "Success",
                "Item successfully marked as Recovered!"
            )

        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))


# ================= ACTION BUTTONS =================

buttons = tk.Frame(right, bg=WHITE)
buttons.pack(fill="x", padx=15, pady=12)

tk.Button(
    buttons,
    text="VIEW DETAILS",
    command=view_details,
    bg=BLUE,
    fg=WHITE,
    padx=12,
    pady=9,
    relief="flat"
).pack(side="left", padx=5)

tk.Button(
    buttons,
    text="MARK AS RECOVERED",
    command=mark_recovered,
    bg=GREEN,
    fg=WHITE,
    padx=12,
    pady=9,
    relief="flat"
).pack(side="left", padx=5)

# ================= SEARCH EVENTS =================

search_var.trace_add(
    "write",
    lambda *args: refresh_data()
)

filter_box.bind(
    "<<ComboboxSelected>>",
    lambda event: refresh_data()
)

# ================= FOOTER =================

tk.Label(
    root,
    text="CampusFind | Helping Students Recover Lost Belongings",
    bg=BLUE,
    fg=WHITE,
    font=("Arial", 10),
    pady=9
).pack(fill="x", side="bottom")

# ================= RUN =================

refresh_data()
root.mainloop()
