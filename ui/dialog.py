import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from controllers import user_controller as controller
from models.entities import User

from ui.styles import C, CARGOS, FONT_UI, FONT_H2, FONT_SM


class UserDialog(ctk.CTkToplevel):
    """Modal para criar ou editar um usuário."""

    def __init__(self, master, usuario: User | None = None, on_save=None):
        super().__init__(master)
        self._usuario = usuario
        self._on_save = on_save
        self._modo = "editar" if usuario else "criar"

        titulo = "✏️  Editar Usuário" if self._modo == "editar" else "➕  Novo Usuário"
        self.title(titulo)
        self.centralizar_janela()
        self.geometry("460x420")
        self.resizable(False, False)
        self.grab_set()
        self.focus()

        self._build_ui()
        if usuario:
            self._preencher(usuario)

    def _build_ui(self):
        pad = {"padx": 30, "pady": 6}

        ctk.CTkLabel(self, text=self.title(), font=FONT_H2,
                     text_color=C["accent"]).pack(pady=(24, 8))
        ctk.CTkFrame(self, height=1, fg_color=C["border"]).pack(
            fill="x", **pad)

        # Campos
        ctk.CTkLabel(self, text="Nome completo", font=FONT_SM,
                     text_color=C["text_dim"], anchor="w").pack(fill="x", **pad)
        self._e_nome = ctk.CTkEntry(
            self, placeholder_text="Ex.: Ana Paula Silva", font=FONT_UI, height=36, border_color=C["border"])
        self._e_nome.pack(fill="x", padx=30, pady=(0, 4))

        ctk.CTkLabel(self, text="E-mail", font=FONT_SM,
                     text_color=C["text_dim"], anchor="w").pack(fill="x", **pad)
        self._e_email = ctk.CTkEntry(
            self, placeholder_text="Ex.: ana@empresa.com", font=FONT_UI, height=36, border_color=C["border"])
        self._e_email.pack(fill="x", padx=30, pady=(0, 4))

        ctk.CTkLabel(self, text="Cargo", font=FONT_SM,
                     text_color=C["text_dim"], anchor="w").pack(fill="x", **pad)
        self._cb_cargo = ctk.CTkComboBox(self, values=CARGOS, font=FONT_UI, height=36,
                                         border_color=C["border"], button_color=C["accent"], state="readonly")
        self._cb_cargo.set(CARGOS[0])
        self._cb_cargo.pack(fill="x", padx=30, pady=(0, 4))

        status_frame = ctk.CTkFrame(self, fg_color="transparent")
        status_frame.pack(fill="x", padx=30, pady=(8, 4))
        ctk.CTkLabel(status_frame, text="Usuário ativo",
                     font=FONT_UI, text_color=C["text"]).pack(side="left")
        self._sw_ativo = ctk.CTkSwitch(status_frame, text="", onvalue=True,
                                       offvalue=False, progress_color=C["success"], button_color=C["accent"])
        self._sw_ativo.select()
        self._sw_ativo.pack(side="right")

        ctk.CTkFrame(self, height=1, fg_color=C["border"]).pack(
            fill="x", padx=30, pady=12)

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=(0, 20))

        ctk.CTkButton(btn_frame, text="Cancelar", width=120,
                      fg_color=C["card"], hover_color=C["border"], font=FONT_UI, command=self.destroy).pack(side="left")
        ctk.CTkButton(btn_frame, text="💾  Salvar", width=160,
                      fg_color=C["accent"], hover_color="#3b82f6", font=FONT_UI, command=self._salvar).pack(side="right")

    def _preencher(self, u: User):
        self._e_nome.insert(0, u.nome)
        self._e_email.insert(0, u.email)
        self._cb_cargo.set(u.cargo if u.cargo in CARGOS else CARGOS[-1])
        if not u.ativo:
            self._sw_ativo.deselect()

    def _salvar(self):
        nome = self._e_nome.get().strip()
        email = self._e_email.get().strip()
        cargo = self._cb_cargo.get()
        ativo = bool(self._sw_ativo.get())

        if not nome:
            messagebox.showwarning("Campo obrigatório",
                                   "Informe o nome.", parent=self)
            return
        if not email or "@" not in email:
            messagebox.showwarning(
                "E-mail inválido", "Informe um e-mail válido.", parent=self)
            return

        try:
            if self._modo == "criar":
                controller.criar(nome, email, cargo, ativo)
            else:
                controller.atualizar(
                    self._usuario.id, nome, email, cargo, ativo)
        except Exception as exc:
            if "UNIQUE" in str(exc) or "IntegrityError" in type(exc).__name__:
                messagebox.showerror(
                    "E-mail duplicado", "Este e-mail já está cadastrado.", parent=self)
            else:
                messagebox.showerror("Erro", str(exc), parent=self)
            return

        if self._on_save:
            self._on_save()
        self.destroy()

    def centralizar_janela(self):
        self.update_idletasks()
        w = self.winfo_width()
        h = self.winfo_height()
        ws = self.winfo_screenwidth()
        hs = self.winfo_screenheight()
        x = (ws // 2) - (w // 2)
        y = (hs // 2) - (h // 2)
        self.geometry(f"{w}x{h}+{x}+{y}")
