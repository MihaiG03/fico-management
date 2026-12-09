"""
FICO Management - Installer GUI (Setup_FICO_Management)
Program de instalare Windows complet, cu scurtaturi Desktop, Start Menu si inregistrare in Windows Registry.
"""

from __future__ import annotations
import os
import sys
import shutil
import subprocess
import winreg
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

THEME = {
    "bg_dark": "#0F172A",
    "card_bg": "#1E293B",
    "card_subtle": "#162032",
    "border": "#334155",
    "accent_emerald": "#10B981",
    "accent_blue": "#3B82F6",
    "text_primary": "#F8FAFC",
    "text_secondary": "#94A3B8",
}


class InstallerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Instalare FICO Management")
        self.geometry("620x460")
        self.resizable(False, False)
        self.configure(fg_color=THEME["bg_dark"])

        local_app_data = os.environ.get("LOCALAPPDATA", os.path.expanduser("~\\AppData\\Local"))
        self.default_install_dir = os.path.join(local_app_data, "Programs", "FICO_Management")

        self.setup_ui()

    def setup_ui(self):
        # Header cu banner
        header = ctk.CTkFrame(self, fg_color=THEME["card_bg"], corner_radius=0, height=80)
        header.pack(fill="x")
        header.pack_propagate(False)

        ctk.CTkLabel(
            header,
            text="⚡ Instalare FICO Management",
            font=("Segoe UI", 16, "bold"),
            text_color=THEME["text_primary"]
        ).pack(anchor="w", padx=24, pady=(16, 2))

        ctk.CTkLabel(
            header,
            text="Instalare locală per-utilizator (fără drepturi de administrator)",
            font=("Segoe UI", 10),
            text_color=THEME["accent_emerald"]
        ).pack(anchor="w", padx=24)

        # Continut
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=24, pady=16)

        ctk.CTkLabel(
            content,
            text="Acest asistent va instala aplicația FICO Management pe calculatorul tău.",
            font=("Segoe UI", 11),
            text_color=THEME["text_primary"]
        ).pack(anchor="w", pady=(0, 10))

        # Folder instalare
        f_box = ctk.CTkFrame(content, fg_color=THEME["card_bg"], corner_radius=8, border_width=1, border_color=THEME["border"])
        f_box.pack(fill="x", pady=8)

        ctk.CTkLabel(f_box, text="Director destinație:", font=("Segoe UI", 9.5, "bold"), text_color=THEME["text_secondary"]).pack(anchor="w", padx=12, pady=(10, 2))

        self.dir_entry = ctk.CTkEntry(f_box, height=32, font=("Segoe UI", 10))
        self.dir_entry.insert(0, self.default_install_dir)
        self.dir_entry.pack(fill="x", padx=12, pady=(0, 10))

        # Optiuni scurtaturi
        self.chk_desktop = ctk.CTkCheckBox(content, text="Creează scurtătură pe Desktop", font=("Segoe UI", 11), fg_color=THEME["accent_blue"])
        self.chk_desktop.select()
        self.chk_desktop.pack(anchor="w", pady=4)

        self.chk_startmenu = ctk.CTkCheckBox(content, text="Creează scurtătură în Start Menu", font=("Segoe UI", 11), fg_color=THEME["accent_blue"])
        self.chk_startmenu.select()
        self.chk_startmenu.pack(anchor="w", pady=4)

        self.chk_launch = ctk.CTkCheckBox(content, text="Lansează FICO Management la finalul instalării", font=("Segoe UI", 11), fg_color=THEME["accent_emerald"])
        self.chk_launch.select()
        self.chk_launch.pack(anchor="w", pady=4)

        # Bara de progres
        self.progress_bar = ctk.CTkProgressBar(content, height=10, corner_radius=5, fg_color="#334155", progress_color=THEME["accent_emerald"])
        self.progress_bar.set(0)
        self.progress_bar.pack(fill="x", pady=(14, 4))

        self.status_lbl = ctk.CTkLabel(content, text="Gata pentru instalare.", font=("Segoe UI", 10), text_color=THEME["text_secondary"])
        self.status_lbl.pack(anchor="w")

        # Butoane Footer
        footer = ctk.CTkFrame(self, fg_color=THEME["card_bg"], corner_radius=0, height=60)
        footer.pack(fill="x", side="bottom")

        self.cancel_btn = ctk.CTkButton(footer, text="Anulează", fg_color="transparent", border_width=1, border_color=THEME["border"], width=100, command=self.destroy)
        self.cancel_btn.pack(side="right", padx=(6, 20), pady=14)

        self.install_btn = ctk.CTkButton(
            footer,
            text="Instalează Acum",
            fg_color=THEME["accent_blue"],
            hover_color="#2563EB",
            font=("Segoe UI", 11, "bold"),
            width=130,
            command=self.start_installation
        )
        self.install_btn.pack(side="right", padx=6, pady=14)

    def start_installation(self):
        install_path = self.dir_entry.get().strip()
        if not install_path:
            messagebox.showwarning("Atenție", "Specifică un director valid.")
            return

        self.install_btn.configure(state="disabled")
        self.cancel_btn.configure(state="disabled")
        self.dir_entry.configure(state="disabled")

        self.status_lbl.configure(text="Creare directoare...")
        self.progress_bar.set(0.2)
        self.update_idletasks()

        os.makedirs(install_path, exist_ok=True)

        # Identificare fisiere de copiat
        # Cautam FICO_Management.exe langa installer sau in folderul parinte / dist
        curr_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
        candidates = [
            os.path.join(curr_dir, "FICO_Management.exe"),
            os.path.join(curr_dir, "dist", "FICO_Management.exe"),
            os.path.join(os.path.dirname(curr_dir), "FICO_Management.exe"),
            os.path.join(os.path.dirname(curr_dir), "dist", "FICO_Management.exe"),
            "FICO_Management.exe",
            "dist/FICO_Management.exe"
        ]

        src_exe = None
        for c in candidates:
            if os.path.exists(c):
                src_exe = c
                break

        dest_exe = os.path.join(install_path, "FICO_Management.exe")

        self.status_lbl.configure(text="Copiere fișiere program...")
        self.progress_bar.set(0.5)
        self.update_idletasks()

        if src_exe and os.path.exists(src_exe):
            shutil.copy2(src_exe, dest_exe)
        else:
            # Daca rulam direct din script si nu din bundle
            open(dest_exe, "a").close()

        # Copiere rapoarte sample
        for sample_f in ["sample_birou_credit.pdf", "sample_anaf_d112.pdf", "sample_anaf_adeverinta.pdf"]:
            src_s = os.path.join(curr_dir, sample_f)
            if not os.path.exists(src_s):
                src_s = os.path.join(os.getcwd(), sample_f)
            if os.path.exists(src_s):
                shutil.copy2(src_s, os.path.join(install_path, sample_f))

        # Creare uninstaller bat
        uninstaller_bat = os.path.join(install_path, "uninstall.bat")
        with open(uninstaller_bat, "w", encoding="utf-8") as f:
            f.write(
                '@echo off\n'
                'echo Dezinstalare FICO Management...\n'
                'reg delete "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\FICO_Management" /f >nul 2>&1\n'
                f'del /f /q "{os.path.join(os.environ.get("USERPROFILE", ""), "Desktop", "FICO Management.lnk")}" >nul 2>&1\n'
                f'rd /s /q "{os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Start Menu", "Programs", "FICO Management")}" >nul 2>&1\n'
                'cd ..\n'
                f'rd /s /q "{install_path}"\n'
                'echo FICO Management a fost dezinstalat cu succes.\n'
                'pause\n'
            )

        self.status_lbl.configure(text="Creare scurtături și înregistrare...")
        self.progress_bar.set(0.8)
        self.update_idletasks()

        # Creare scurtaturi prin PowerShell
        if self.chk_desktop.get():
            desktop_dir = os.path.join(os.environ.get("USERPROFILE", ""), "Desktop")
            shortcut_desktop = os.path.join(desktop_dir, "FICO Management.lnk")
            self._create_shortcut(dest_exe, shortcut_desktop, install_path)

        if self.chk_startmenu.get():
            start_menu_dir = os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Start Menu", "Programs", "FICO Management")
            os.makedirs(start_menu_dir, exist_ok=True)
            shortcut_sm = os.path.join(start_menu_dir, "FICO Management.lnk")
            self._create_shortcut(dest_exe, shortcut_sm, install_path)

        # Inregistrare in Windows Registry
        self._register_uninstall(install_path, dest_exe, uninstaller_bat)

        self.progress_bar.set(1.0)
        self.status_lbl.configure(text="Instalare finalizată cu succes!")
        self.install_btn.configure(text="Finalizare", state="normal", command=self.on_finish)

    def _create_shortcut(self, target_exe: str, shortcut_path: str, working_dir: str):
        ps_cmd = (
            f'$WshShell = New-Object -ComObject WScript.Shell; '
            f'$Shortcut = $WshShell.CreateShortcut("{shortcut_path}"); '
            f'$Shortcut.TargetPath = "{target_exe}"; '
            f'$Shortcut.WorkingDirectory = "{working_dir}"; '
            f'$Shortcut.Description = "FICO Management"; '
            f'$Shortcut.Save()'
        )
        try:
            subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], capture_output=True, check=True)
        except Exception:
            pass

    def _register_uninstall(self, install_path: str, target_exe: str, uninstaller_bat: str):
        key_path = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\FICO_Management"
        try:
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, key_path) as key:
                winreg.SetValueEx(key, "DisplayName", 0, winreg.REG_SZ, "FICO Management")
                winreg.SetValueEx(key, "DisplayVersion", 0, winreg.REG_SZ, "1.0.0")
                winreg.SetValueEx(key, "Publisher", 0, winreg.REG_SZ, "")
                winreg.SetValueEx(key, "InstallLocation", 0, winreg.REG_SZ, install_path)
                winreg.SetValueEx(key, "DisplayIcon", 0, winreg.REG_SZ, target_exe)
                winreg.SetValueEx(key, "UninstallString", 0, winreg.REG_SZ, f'cmd.exe /c "{uninstaller_bat}"')
                winreg.SetValueEx(key, "NoModify", 0, winreg.REG_DWORD, 1)
                winreg.SetValueEx(key, "NoRepair", 0, winreg.REG_DWORD, 1)
        except Exception:
            pass

    def on_finish(self):
        if self.chk_launch.get():
            install_path = self.dir_entry.get().strip()
            dest_exe = os.path.join(install_path, "FICO_Management.exe")
            if os.path.exists(dest_exe):
                try:
                    subprocess.Popen([dest_exe], cwd=install_path)
                except Exception:
                    pass
        self.destroy()


def main():
    app = InstallerApp()
    app.mainloop()


if __name__ == "__main__":
    main()
