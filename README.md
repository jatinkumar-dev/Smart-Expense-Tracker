# Smart-Expense-Tracker
A modern desktop application for tracking personal expenses, visualizing spending habits, and exporting financial reports.

Features
Expense Management
Add new expenses
Store item/store name
Enter expense amount
Categorize expenses
Automatic date and time recording
Database Integration
Uses SQLite database for persistent storage
Automatically creates database and tables
Secure data management
Expense History
View all expenses in a tabular format
Organized transaction records
Automatic data loading on startup
Analytics Dashboard
Pie chart visualization of spending categories
Real-time expense distribution analysis
Dynamic chart updates
Financial Summary
Automatic calculation of total spending
Real-time updates after every transaction
Data Export
Export expense records to CSV format
Generate reports for further analysis
Record Deletion
Delete selected expense records
Confirmation dialog for safety
Modern User Interface
Built using CustomTkinter
Light and Dark mode support
Responsive and professional design
Technologies Used
Technology	Purpose
Python	Core Programming Language
CustomTkinter	Modern GUI Development
SQLite	Database Management
Matplotlib	Data Visualization
CSV Module	Report Exporting
Tkinter	Dialog Boxes and Widgets
Database Structure
Table: expenses
Field	Data Type	Description
id	INTEGER	Primary Key
store	TEXT	Store/Item Name
amount	REAL	Expense Amount
category	TEXT	Expense Category
date	TEXT	Timestamp
Expense Categories
Food
Groceries
Shopping
Bills
Entertainment
Others
System Workflow
User enters expense details.
Data validation is performed.
Expense is stored in SQLite database.
Expense history table is updated.
Total spending is recalculated.
Analytics chart is refreshed.
User can export records to CSV if required.
Installation


Step 1: Clone or Download Project
git clone <repository-link>


Step 2: Install Required Libraries
pip install customtkinter matplotlib


Step 3: Run Application
python app2.py
Project Structure
SmartExpenseTracker/
│
├── app2.py
├── expense_db.db
├── README.md
└── exported_reports/
Learning Outcomes

This project helps students understand:

GUI Development using Python
Database Connectivity
SQLite Operations
Data Validation
Data Visualization
File Export Handling
Object-Oriented Programming
Event-Driven Programming
Future Enhancements
Monthly Expense Reports
Budget Planning Module
Expense Search and Filtering
User Authentication System
PDF Report Generation
Expense Prediction using Machine Learning
Cloud Database Integration
Conclusion

The Smart Expense Tracker provides an efficient solution for managing personal finances. By combining database storage, visual analytics, and a user-friendly interface, the system enables users to monitor spending habits and maintain better financial control. It serves as an excellent academic project for demonstrating Python GUI development, database management, and data visualization concepts.
