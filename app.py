import customtkinter as ctk
from ui.frames import SidebarFrame, ContentFrame
from controllers import user_controller as controller
from ui.styles import C


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Gestão de Usuários")
        self.geometry("980x620")
        self.minsize(860, 540)
        self.configure(fg_color=C["main"])

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        controller.init_db()

        self._sidebar = SidebarFrame(self)
        self._sidebar.grid(row=0, column=0, sticky="nsew")

        self._content = ContentFrame(self, sidebar=self._sidebar)
        self._content.grid(row=0, column=1, sticky="nsew")
