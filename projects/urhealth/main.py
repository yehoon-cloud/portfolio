import sys
import tkinter as tk
from database import Database
from dashboard import Dashboard
from dashboard_ui import DashboardUI
from login import LoginUI, get_remembered_user, clear_remembered_login
from activities import ActivityManager

def show_page(page_name):
    pass

def show_dashboard(user_id, page=None):
    for widget in root.winfo_children():
        widget.destroy()

    user_dashboard = Dashboard(database, user_id, activity_manager)

    dashboard_ui = DashboardUI(
        root,
        user_dashboard,
        show_page,
        lambda page_name=None: show_dashboard(user_id, page_name),
        on_logout=log_out
    )

    if page is not None:
        page_methods = {
            "progress": dashboard_ui.show_progress_page,
            "habits": dashboard_ui.show_habits_page,
            "resources": dashboard_ui.show_resources_page,
            "profile": dashboard_ui.show_profile_page,
        }
        page_method = page_methods.get(page)
        if page_method is not None:
            root.after_idle(page_method)

    return dashboard_ui

def show_login():
    for widget in root.winfo_children():
        widget.destroy()

    LoginUI(root, database, on_success = show_dashboard)

def log_out():
    clear_remembered_login(database)
    show_login()

database = Database()
activity_manager = ActivityManager(database)
dashboard = Dashboard(database, activity_manager=activity_manager)

root = tk.Tk()
if len(sys.argv) > 1:
    user_id = sys.argv[1]
    show_dashboard(user_id)
else:
    remembered_user_id = get_remembered_user(database)
    if remembered_user_id is not None:
        show_dashboard(remembered_user_id)
    else:
        show_login()
root.mainloop()
