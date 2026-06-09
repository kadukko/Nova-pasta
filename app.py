import tkinter as tk
from tkinter import messagebox

import customtkinter as ctk

from profile_manager import (
    list_profiles, create_profile, rename_profile, delete_profile,
    set_password, check_password, has_password,
)
from browser import launch_chrome, find_chrome

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


# ------------------------------------------------------------------ Password Dialog
class PasswordDialog(ctk.CTkToplevel):
    """Modal dialog that asks for a password."""

    def __init__(self, parent, title="Senha", prompt="Insere a senha:"):
        super().__init__(parent)
        self.title(title)
        self.geometry("340x170")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self._result: str | None = None

        ctk.CTkLabel(self, text=prompt, font=ctk.CTkFont(size=13)).pack(pady=(20, 8))

        self._entry = ctk.CTkEntry(self, show="*", width=240)
        self._entry.pack(pady=4)
        self._entry.bind("<Return>", lambda e: self._on_ok())
        self._entry.focus_set()

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=(12, 10))
        ctk.CTkButton(btn_frame, text="OK", width=90, command=self._on_ok).pack(side="left", padx=6)
        ctk.CTkButton(btn_frame, text="Cancelar", width=90, fg_color="gray", command=self._on_cancel).pack(side="left", padx=6)

        self.protocol("WM_DELETE_WINDOW", self._on_cancel)

    def _on_ok(self):
        self._result = self._entry.get()
        self.grab_release()
        self.destroy()

    def _on_cancel(self):
        self._result = None
        self.grab_release()
        self.destroy()

    def get_input(self) -> str | None:
        self.wait_window()
        return self._result


# ------------------------------------------------------------------ Main App
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Chrome Multi Profiles")
        self.geometry("520x560")
        self.resizable(False, False)

        self._procs: dict = {}

        self._build_ui()
        self._refresh_list()

    # ------------------------------------------------------------------ UI
    def _build_ui(self):
        header = ctk.CTkLabel(self, text="Chrome Multi Profiles", font=ctk.CTkFont(size=22, weight="bold"))
        header.pack(pady=(18, 4))

        sub = ctk.CTkLabel(self, text="Gere perfis com sessoes independentes", font=ctk.CTkFont(size=13), text_color="gray")
        sub.pack(pady=(0, 12))

        # --- Create section ---
        create_frame = ctk.CTkFrame(self)
        create_frame.pack(padx=20, pady=(0, 10), fill="x")

        ctk.CTkLabel(create_frame, text="Nome:", font=ctk.CTkFont(size=13)).grid(row=0, column=0, padx=(12, 4), pady=(10, 4), sticky="w")
        self._entry_name = ctk.CTkEntry(create_frame, placeholder_text="Nome do perfil", width=200)
        self._entry_name.grid(row=0, column=1, padx=4, pady=(10, 4), sticky="w")

        ctk.CTkLabel(create_frame, text="Senha:", font=ctk.CTkFont(size=13)).grid(row=1, column=0, padx=(12, 4), pady=(4, 10), sticky="w")
        self._entry_password = ctk.CTkEntry(create_frame, placeholder_text="Opcional", width=200, show="*")
        self._entry_password.grid(row=1, column=1, padx=4, pady=(4, 10), sticky="w")

        self._entry_name.bind("<Return>", lambda e: self._entry_password.focus_set())
        self._entry_password.bind("<Return>", lambda e: self._on_create())

        ctk.CTkButton(create_frame, text="Criar", width=80, command=self._on_create).grid(row=0, column=2, rowspan=2, padx=(8, 12), pady=10)

        create_frame.columnconfigure(1, weight=1)

        # --- Profile list ---
        list_label = ctk.CTkLabel(self, text="Perfis", font=ctk.CTkFont(size=14, weight="bold"), anchor="w")
        list_label.pack(padx=24, pady=(6, 2), anchor="w")

        self._scroll = ctk.CTkScrollableFrame(self, height=280)
        self._scroll.pack(padx=20, pady=(0, 10), fill="both", expand=True)

        # --- Bottom buttons ---
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(padx=20, pady=(0, 16), fill="x")

        ctk.CTkButton(btn_frame, text="Abrir Selecionado", width=150, fg_color="#25D366", hover_color="#1da851", command=self._on_open).pack(side="left", padx=4)
        ctk.CTkButton(btn_frame, text="Renomear", width=100, command=self._on_rename).pack(side="left", padx=4)
        ctk.CTkButton(btn_frame, text="Apagar", width=90, fg_color="#d9534f", hover_color="#c9302c", command=self._on_delete).pack(side="right", padx=4)

    # ------------------------------------------------------------------ List
    def _refresh_list(self):
        for widget in self._scroll.winfo_children():
            widget.destroy()

        self._radio_var = ctk.StringVar(value="")
        profiles = list_profiles()

        if not profiles:
            ctk.CTkLabel(self._scroll, text="Nenhum perfil criado.", text_color="gray").pack(pady=20)
            return

        for p in profiles:
            row = ctk.CTkFrame(self._scroll)
            row.pack(fill="x", padx=4, pady=3)

            rb = ctk.CTkRadioButton(row, text="", variable=self._radio_var, value=p["id"], width=20)
            rb.pack(side="left", padx=(8, 4), pady=8)

            name_lbl = ctk.CTkLabel(row, text=p["name"], font=ctk.CTkFont(size=14))
            name_lbl.pack(side="left", padx=4, pady=8)

            port_lbl = ctk.CTkLabel(row, text=f"porta {p['port']}", font=ctk.CTkFont(size=11), text_color="gray")
            port_lbl.pack(side="right", padx=(4, 12), pady=8)

            if p.get("password_hash"):
                lock_lbl = ctk.CTkLabel(row, text="[senha]", font=ctk.CTkFont(size=11), text_color="#f0ad4e")
                lock_lbl.pack(side="right", padx=4, pady=8)

            if self._is_running(p["id"]):
                status = ctk.CTkLabel(row, text="ATIVO", font=ctk.CTkFont(size=11, weight="bold"), text_color="#25D366")
                status.pack(side="right", padx=4, pady=8)

    def _selected_id(self) -> str | None:
        val = self._radio_var.get()
        return val if val else None

    def _is_running(self, profile_id: str) -> bool:
        proc = self._procs.get(profile_id)
        if proc is None:
            return False
        if proc.poll() is not None:
            del self._procs[profile_id]
            return False
        return True

    def _ask_password(self, profile_id: str) -> bool:
        """If profile has a password, prompt user. Returns True if access granted."""
        if not has_password(profile_id):
            return True
        dlg = PasswordDialog(self, prompt="Este perfil esta protegido. Insere a senha:")
        pwd = dlg.get_input()
        if pwd is None:
            return False
        if not check_password(profile_id, pwd):
            messagebox.showerror("Erro", "Senha incorreta.")
            return False
        return True

    # ------------------------------------------------------------------ Actions
    def _on_create(self):
        name = self._entry_name.get().strip()
        if not name:
            messagebox.showwarning("Aviso", "Insere um nome para o perfil.")
            return
        password = self._entry_password.get()
        try:
            profile = create_profile(name)
        except ValueError as e:
            messagebox.showerror("Erro", str(e))
            return

        if password:
            set_password(profile["id"], password)

        self._entry_name.delete(0, "end")
        self._entry_password.delete(0, "end")
        self._refresh_list()

    def _on_open(self):
        pid = self._selected_id()
        if not pid:
            messagebox.showwarning("Aviso", "Seleciona um perfil primeiro.")
            return
        if self._is_running(pid):
            messagebox.showinfo("Info", "Este perfil ja esta aberto.")
            return
        if not self._ask_password(pid):
            return
        try:
            find_chrome()
        except FileNotFoundError as e:
            messagebox.showerror("Erro", str(e))
            return
        proc = launch_chrome(pid)
        self._procs[pid] = proc
        self._refresh_list()

    def _on_rename(self):
        pid = self._selected_id()
        if not pid:
            messagebox.showwarning("Aviso", "Seleciona um perfil primeiro.")
            return
        if not self._ask_password(pid):
            return
        dialog = ctk.CTkInputDialog(text="Novo nome:", title="Renomear Perfil")
        new_name = dialog.get_input()
        if not new_name or not new_name.strip():
            return
        try:
            rename_profile(pid, new_name.strip())
        except ValueError as e:
            messagebox.showerror("Erro", str(e))
            return
        self._refresh_list()

    def _on_delete(self):
        pid = self._selected_id()
        if not pid:
            messagebox.showwarning("Aviso", "Seleciona um perfil primeiro.")
            return
        if self._is_running(pid):
            messagebox.showwarning("Aviso", "Fecha o browser deste perfil antes de apagar.")
            return
        if not self._ask_password(pid):
            return
        confirm = messagebox.askyesno("Confirmar", "Apagar este perfil e todos os seus dados?")
        if not confirm:
            return
        try:
            delete_profile(pid)
        except ValueError as e:
            messagebox.showerror("Erro", str(e))
            return
        self._refresh_list()


if __name__ == "__main__":
    app = App()
    app.mainloop()
