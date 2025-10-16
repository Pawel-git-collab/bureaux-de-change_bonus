from tkinter import Tk
from model.database_manager import DatabaseManager
from controller.main_controller import MainController
from view.main_view import MainView

import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    root = Tk()
    db = DatabaseManager()
    controller = MainController(root, db)
    view = MainView(root, controller)
    controller.set_view(view)
    root.mainloop()
