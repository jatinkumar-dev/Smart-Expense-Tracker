import csv
import sqlite3
from datetime import datetime
import customtkinter as ctk
from tkinter import messagebox, ttk, filedialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# System Settings for Modern UI
ctk.set_appearance_mode("System")  # Options: "Dark", "Light", "System"
ctk.set_default_color_theme("blue")

DB_NAME = "expense_db.db"

# ---- DATABASE LOGIC (University Level Requirement) ----
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            store TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()


class ExpenseTrackerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Database initialize karein
        init_db()

        # Window Configuration
        self.title("Smart Expense Tracker")
        self.geometry("950x650")
        self.resizable(False, False)

        # UI Layout Design
        self.setup_ui()
        self.load_data_from_db()

    def setup_ui(self):
        # --- TITLE BAR ---
        title_label = ctk.CTkLabel(self, text="📊 Expense Analytics System", font=ctk.CTkFont(size=26, weight="bold"))
        title_label.pack(pady=15)

        # --- MAIN CONTAINER ---
        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # LEFT SIDE: Input Form & Controls
        left_frame = ctk.CTkFrame(main_frame, width=350, corner_radius=15)
        left_frame.pack(side="left", fill="both", expand=False, padx=10, pady=10)
        left_frame.pack_propagate(False)

        form_title = ctk.CTkLabel(left_frame, text="Add New Expense", font=ctk.CTkFont(size=18, weight="bold"))
        form_title.pack(pady=15)

        # Store Name Input
        self.store_entry = ctk.CTkEntry(left_frame, placeholder_text="Store / Item Name", width=250, height=40)
        self.store_entry.pack(pady=10)

        # Amount Input
        self.amount_entry = ctk.CTkEntry(left_frame, placeholder_text="Amount (Rs.)", width=250, height=40)
        self.amount_entry.pack(pady=10)

        # Category Dropdown
        self.category_opt = ctk.CTkOptionMenu(left_frame, values=["Food", "Groceries", "Shopping", "Bills", "Entertainment", "Others"], width=250, height=40)
        self.category_opt.pack(pady=10)
        self.category_opt.set("Select Category")

        # Add Button
        add_btn = ctk.CTkButton(left_frame, text="➕ Add Expense", command=self.add_expense, width=250, height=40, font=ctk.CTkFont(weight="bold"))
        add_btn.pack(pady=15)

        # Separator Line for clean UI
        sep = ctk.CTkFrame(left_frame, height=2, width=250, fg_color="gray")
        sep.pack(pady=10)

        # Advanced Features Section inside Left Panel
        export_btn = ctk.CTkButton(left_frame, text="📥 Export Data to CSV", fg_color="#10b981", hover_color="#059669", command=self.export_to_csv, width=250, height=35)
        export_btn.pack(pady=10)

        delete_btn = ctk.CTkButton(left_frame, text="🗑️ Delete Selected", fg_color="#ef4444", hover_color="#dc2626", command=self.delete_expense, width=250, height=35)
        delete_btn.pack(pady=5)

        # Total Display Box
        self.total_label = ctk.CTkLabel(left_frame, text="Total Spent: Rs. 0.00", font=ctk.CTkFont(size=18, weight="bold"), text_color="#3b82f6")
        self.total_label.pack(side="bottom", pady=20)

        # RIGHT SIDE: Data & Analytics
        right_frame = ctk.CTkFrame(main_frame, corner_radius=15)
        right_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        # Tabs for Table View vs Chart View
        self.tabview = ctk.CTkTabview(right_frame, width=480, height=480)
        self.tabview.pack(padx=10, pady=5, fill="both", expand=True)
        
        self.tab_list = self.tabview.add("History List")
        self.tab_chart = self.tabview.add("Visual Analytics")

        # --- TAB 1: Modern Table (Treeview with custom Scrollbar) ---
        table_frame = ctk.CTkFrame(self.tab_list, fg_color="transparent")
        table_frame.pack(fill="both", expand=True, padx=5, pady=5)

        style = ttk.Style()
        style.theme_use("clam")
        
        # Checking current appearance mode to style the Treeview nicely
        is_dark = ctk.get_appearance_mode() == "Dark"
        bg_color = "#2a2d2e" if is_dark else "#e1e1e1"
        fg_color = "white" if is_dark else "black"

        style.configure("Treeview", background=bg_color, foreground=fg_color, fieldbackground=bg_color, rowheight=30)
        style.map("Treeview", background=[('selected', '#1f538d')])

        self.tree = ttk.Treeview(table_frame, columns=("ID", "Store", "Amount", "Category", "Date"), show='headings')
        self.tree.heading("ID", text="ID")
        self.tree.heading("Store", text="Store/Item")
        self.tree.heading("Amount", text="Amount")
        self.tree.heading("Category", text="Category")
        self.tree.heading("Date", text="Date")
        
        # Hiding ID column slightly but keeping it for backend deletion logic
        self.tree.column("ID", width=40, anchor="center")
        self.tree.column("Store", width=130, anchor="center")
        self.tree.column("Amount", width=90, anchor="center")
        self.tree.column("Category", width=110, anchor="center")
        self.tree.column("Date", width=110, anchor="center")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # --- TAB 2: Chart Area ---
        self.chart_container = ctk.CTkFrame(self.tab_chart, fg_color="transparent")
        self.chart_container.pack(fill="both", expand=True)
        
        self.no_data_lbl = ctk.CTkLabel(self.chart_container, text="No data to display chart yet.", font=ctk.CTkFont(size=14))
        self.no_data_lbl.pack(expand=True)

    # --- CORE FUNCTIONS WITH PERSISTENT STORAGE ---
    
    def load_data_from_db(self):
        # Clear table
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT id, store, amount, category, date FROM expenses ORDER BY id DESC")
        rows = cursor.fetchall()
        conn.close()

        for row in rows:
            self.tree.insert("", "end", values=(row[0], row[1], f"Rs. {row[2]:.2f}", row[3], row[4]))
            
        self.update_totals()
        self.update_chart()

    def add_expense(self):
        store = self.store_entry.get().strip()
        amount_raw = self.amount_entry.get().strip()
        category = self.category_opt.get()
        date_str = datetime.now().strftime("%Y-%m-%d %H:%M")

        if not store or not amount_raw or category == "Select Category":
            messagebox.showwarning("Input Error", "Please fill all fields and select a category!")
            return

        try:
            amount = float(amount_raw)
            if amount <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Value Error", "Please enter a valid positive numeric amount!")
            return

        # SQLite Database Mein Save Karein
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO expenses (store, amount, category, date) VALUES (?, ?, ?, ?)", (store, amount, category, date_str))
        conn.commit()
        conn.close()

        # Inputs Reset Karein
        self.store_entry.delete(0, 'end')
        self.amount_entry.delete(0, 'end')
        self.category_opt.set("Select Category")

        # Reload Everything from DB
        self.load_data_from_db()
        messagebox.showinfo("Success", "Expense successfully saved to secure Database!")

    def delete_expense(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Selection Error", "Please select an expense row from the table to delete!")
            return

        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this transaction permanently?")
        if confirm:
            item_values = self.tree.item(selected_item, "values")
            record_id = item_values[0] # Get ID column value

            # DB se delete karein
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM expenses WHERE id = ?", (record_id,))
            conn.commit()
            conn.close()

            self.load_data_from_db()

    def update_totals(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT SUM(amount) FROM expenses")
        total = cursor.fetchone()[0]
        conn.close()
        
        total = total if total else 0.0
        self.total_label.configure(text=f"Total Spent: Rs. {total:.2f}")

    def update_chart(self):
        for widget in self.chart_container.winfo_children():
            widget.destroy()

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT category, SUM(amount) FROM expenses GROUP BY category")
        data = cursor.fetchall()
        conn.close()

        if not data:
            self.no_data_lbl = ctk.CTkLabel(self.chart_container, text="No data to display chart yet.", font=ctk.CTkFont(size=14))
            self.no_data_lbl.pack(expand=True)
            return

        labels = [row[0] for row in data]
        sizes = [row[1] for row in data]

        # Dynamic Theme-Detection for Chart (UX Masterstroke)
        is_dark = ctk.get_appearance_mode() == "Dark"
        fig_bg = '#242424' if is_dark else '#ebebeb'
        text_color = 'white' if is_dark else 'black'

        fig, ax = plt.subplots(figsize=(4, 3), dpi=100)
        fig.patch.set_facecolor(fig_bg)
        ax.set_facecolor(fig_bg)

        colors = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899']
        
        ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90, 
               textprops={'color': text_color, 'weight': 'bold'}, colors=colors)
        ax.axis('equal')  

        canvas = FigureCanvasTkAgg(fig, master=self.chart_container)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def export_to_csv(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT store, amount, category, date FROM expenses")
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            messagebox.showwarning("No Data", "There is no data available to export!")
            return

        # File Dialog prompt for saving file location
        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")], title="Save Report As")
        
        if file_path:
            with open(file_path, mode="w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(["Store/Item Name", "Amount (Rs.)", "Category", "Date Timestamp"])
                writer.writerows(rows)
            messagebox.showinfo("Export Success", f"Financial report exported successfully to:\n{file_path}")

if __name__ == "__main__":
    app = ExpenseTrackerApp()
    app.mainloop()