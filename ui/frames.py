import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk
from controllers import user_controller as controller

from ui.styles import C, FONT_H1, FONT_H2, FONT_SM, FONT_UI
from ui.dialog import UserDialog


class SidebarFrame(ctk.CTkFrame):
    """Painel lateral esquerdo: branding e estatísticas."""

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color=C["sidebar"], width=220, **kwargs)
        self.grid_propagate(False)
        self._build()

    def _build(self):
        ctk.CTkLabel(self, text="👥", font=("Segoe UI", 36)).pack(pady=(32, 4))
        ctk.CTkLabel(self, text="Gestão de\nUsuários", font=FONT_H1,
                     text_color=C["text"], justify="center").pack(pady=(0, 4))
        ctk.CTkLabel(self, text="CRUD Encriptado", font=FONT_SM,
                     text_color=C["accent"]).pack(pady=(0, 24))
        ctk.CTkFrame(self, height=1, fg_color=C["border"]).pack(
            fill="x", padx=20, pady=8)

        self._lbl_total = self._stat_card("Total", "0", C["accent"])
        self._lbl_ativos = self._stat_card("Ativos", "0", C["success"])
        self._lbl_inativos = self._stat_card("Inativos", "0", C["warning"])

        ctk.CTkFrame(self, height=1, fg_color=C["border"]).pack(
            fill="x", padx=20, pady=(24, 8))
        ctk.CTkLabel(self, text="🔒 Banco encriptado\nSQLCipher · AES-256", font=FONT_SM,
                     text_color=C["text_dim"], justify="center").pack(side="bottom", pady=20)

    def _stat_card(self, label: str, valor: str, cor: str) -> ctk.CTkLabel:
        frame = ctk.CTkFrame(self, fg_color=C["card"], corner_radius=8)
        frame.pack(fill="x", padx=16, pady=4)
        ctk.CTkLabel(frame, text=label, font=FONT_SM, text_color=C["text_dim"]).pack(
            anchor="w", padx=12, pady=(8, 0))
        lbl = ctk.CTkLabel(frame, text=valor, font=(
            "Segoe UI Semibold", 22), text_color=cor)
        lbl.pack(anchor="w", padx=12, pady=(0, 8))
        return lbl

    def atualizar_stats(self):
        dados = controller.contagem()
        self._lbl_total.configure(text=str(dados["total"]))
        self._lbl_ativos.configure(text=str(dados["ativos"]))
        self._lbl_inativos.configure(text=str(dados["inativos"]))


class ContentFrame(ctk.CTkFrame):
    """Área principal: barra de busca, tabela de usuários e botões de ação."""

    _COLS = ("id", "nome", "email", "cargo", "status", "criado_em")
    _HEADS = ("#", "Nome", "E-mail", "Cargo", "Status", "Cadastro")
    _WIDTHS = (40, 180, 220, 130, 80, 130)

    def __init__(self, master, sidebar: SidebarFrame, **kwargs):
        super().__init__(master, fg_color=C["main"], **kwargs)
        self._sidebar = sidebar
        self._usuario_selecionado: dict | None = None
        self._build()
        self.carregar()

    def _build(self):
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        topo = ctk.CTkFrame(self, fg_color="transparent")
        topo.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 8))
        topo.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(topo, text="Usuários cadastrados", font=FONT_H2,
                     text_color=C["text"]).grid(row=0, column=0, sticky="w")

        busca_frame = ctk.CTkFrame(topo, fg_color="transparent")
        busca_frame.grid(row=1, column=0, sticky="ew", pady=(8, 0))
        busca_frame.grid_columnconfigure(0, weight=1)

        self._e_busca = ctk.CTkEntry(
            busca_frame, placeholder_text="🔍  Buscar por nome ou e-mail...", font=FONT_UI, height=38, border_color=C["border"])
        self._e_busca.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self._e_busca.bind("<KeyRelease>", lambda _: self.carregar())

        ctk.CTkButton(busca_frame, text="➕  Novo Usuário", width=150,
                      fg_color=C["accent"], hover_color="#3b82f6", font=FONT_UI, height=38, command=self._abrir_criar).grid(row=0, column=1)

        tabela_frame = ctk.CTkFrame(
            self, fg_color=C["card"], corner_radius=10, border_width=1, border_color=C["border"])
        tabela_frame.grid(row=1, column=0, sticky="nsew", padx=24, pady=(4, 8))
        tabela_frame.grid_rowconfigure(0, weight=1)
        tabela_frame.grid_columnconfigure(0, weight=1)

        self._aplicar_estilo_treeview()

        self._tree = ttk.Treeview(tabela_frame, columns=self._COLS,
                                  show="headings", style="Custom.Treeview", selectmode="browse")
        for col, head, w in zip(self._COLS, self._HEADS, self._WIDTHS):
            self._tree.heading(col, text=head)
            anchor = "center" if col in ("id", "status") else "w"
            self._tree.column(col, width=w, anchor=anchor,
                              stretch=(col == "email"))

        self._tree.grid(row=0, column=0, sticky="nsew")
        self._tree.bind("<<TreeviewSelect>>", self._ao_selecionar)
        self._tree.bind("<Double-1>", lambda _: self._abrir_editar())

        scroll = ttk.Scrollbar(
            tabela_frame, orient="vertical", command=self._tree.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self._tree.configure(yscrollcommand=scroll.set)

        acoes = ctk.CTkFrame(self, fg_color="transparent")
        acoes.grid(row=2, column=0, sticky="ew", padx=24, pady=(0, 16))

        self._lbl_status = ctk.CTkLabel(
            acoes, text="Nenhum usuário selecionado", font=FONT_SM, text_color=C["text_dim"])
        self._lbl_status.pack(side="left")

        self._btn_del = ctk.CTkButton(acoes, text="🗑  Excluir", width=120,
                                      fg_color=C["danger"], hover_color="#c0392b", font=FONT_UI, state="disabled", command=self._confirmar_delete)
        self._btn_del.pack(side="right", padx=(8, 0))

        self._btn_edit = ctk.CTkButton(acoes, text="✏️  Editar", width=120, fg_color=C["card"], hover_color=C[
                                       "border"], border_width=1, border_color=C["border"], font=FONT_UI, state="disabled", command=self._abrir_editar)
        self._btn_edit.pack(side="right")

    def _aplicar_estilo_treeview(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Custom.Treeview", background=C["row_even"], foreground=C["text"], rowheight=34,
                        fieldbackground=C["row_even"], bordercolor=C["border"], borderwidth=0, font=FONT_UI)
        style.configure("Custom.Treeview.Heading", background=C["card"], foreground=C["text_dim"], relief="flat", font=(
            "Segoe UI Semibold", 10))
        style.map("Custom.Treeview", background=[
                  ("selected", C["row_sel"])], foreground=[("selected", C["accent"])])
        style.map("Custom.Treeview.Heading",
                  background=[("active", C["border"])])

    def carregar(self):
        busca = self._e_busca.get()
        usuarios = controller.listar(busca)

        for item in self._tree.get_children():
            self._tree.delete(item)

        for i, u in enumerate(usuarios):
            status = "✅ Ativo" if u.ativo else "⛔ Inativo"
            tag = "par" if i % 2 == 0 else "impar"
            self._tree.insert("", "end", iid=str(u.id), values=(
                u.id, u.nome, u.email, u.cargo, status, u.criado_em), tags=(tag,))

        self._tree.tag_configure("par", background=C["row_even"])
        self._tree.tag_configure("impar", background=C["row_odd"])
        self._desselecionar()
        self._sidebar.atualizar_stats()

    def _ao_selecionar(self, _event=None):
        selecionados = self._tree.selection()
        if not selecionados:
            self._desselecionar()
            return

        id_selecionado = int(selecionados[0])
        valores = self._tree.item(selecionados[0], "values")
        nome = valores[1]

        self._usuario_selecionado = {"id": id_selecionado}
        self._lbl_status.configure(
            text=f"Selecionado: {nome} (ID {id_selecionado})", text_color=C["accent"])
        self._btn_edit.configure(state="normal")
        self._btn_del.configure(state="normal")

    def _desselecionar(self):
        self._usuario_selecionado = None
        self._lbl_status.configure(
            text="Nenhum usuário selecionado", text_color=C["text_dim"])
        self._btn_edit.configure(state="disabled")
        self._btn_del.configure(state="disabled")

    def _abrir_criar(self):
        UserDialog(self, on_save=self.carregar)

    def _abrir_editar(self):
        if not self._usuario_selecionado:
            return
        usuarios = controller.listar()
        uid = self._usuario_selecionado["id"]
        usuario = next((u for u in usuarios if u.id == uid), None)
        if usuario:
            UserDialog(self, usuario=usuario, on_save=self.carregar)

    def _confirmar_delete(self):
        if not self._usuario_selecionado:
            return
        uid = self._usuario_selecionado["id"]
        nome = self._tree.item(str(uid), "values")[1]
        confirma = messagebox.askyesno(
            "Confirmar exclusão", f"Tem certeza que deseja excluir '{nome}'?\n\nEsta ação não pode ser desfeita.", icon="warning")
        if confirma:
            controller.deletar(uid)
            self.carregar()
