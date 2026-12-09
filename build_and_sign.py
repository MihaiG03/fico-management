"""
FICO Management - Module: build_and_sign.py
Script automatizat de compilare in doua executabile Windows (PyInstaller):
1. dist/FICO_Management.exe       (Aplicatia Principala)
2. dist/Setup_FICO_Management.exe (Programul de Instalare GUI)

Semnarea digitala Authenticode este OPTIONALA. Se activeaza doar daca
variabila de mediu FICO_SIGN_CERT_SUBJECT este setata la subiectul unui
certificat Code Signing existent in Cert:\\CurrentUser\\My, de exemplu:

    set FICO_SIGN_CERT_SUBJECT=CN=Your Company
    python build_and_sign.py
"""

from __future__ import annotations
import os
import sys
import subprocess

COMPANY_NAME = os.environ.get("FICO_COMPANY_NAME", "Your Company")
SIGN_CERT_SUBJECT = os.environ.get("FICO_SIGN_CERT_SUBJECT", "").strip()

VERSION_INFO_TEMPLATE = """# UTF-8
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=(1, 0, 0, 0),
    prodvers=(1, 0, 0, 0),
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
    ),
  kids=[
    StringFileInfo(
      [
      StringTable(
        '040904B0',
        [StringStruct('CompanyName', '{company}'),
        StringStruct('FileDescription', '{description}'),
        StringStruct('FileVersion', '1.0.0.0'),
        StringStruct('InternalName', '{internal_name}'),
        StringStruct('LegalCopyright', '© {company}'),
        StringStruct('OriginalFilename', '{filename}'),
        StringStruct('ProductName', 'FICO Management'),
        StringStruct('ProductVersion', '1.0.0.0')])
      ]),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])
  ]
)
"""


def create_version_files():
    """Genereaza fisierele de versiune PE pentru ambele executabile."""
    print("[1/4] Generare version_info pentru FICO Management...")

    v_main = VERSION_INFO_TEMPLATE.format(
        company=COMPANY_NAME,
        description="FICO Management - Aplicatie principala",
        internal_name="FICO_Management",
        filename="FICO_Management.exe"
    )
    with open("version_info_main.txt", "w", encoding="utf-8") as f:
        f.write(v_main)

    v_setup = VERSION_INFO_TEMPLATE.format(
        company=COMPANY_NAME,
        description="Instalare FICO Management",
        internal_name="Setup_FICO_Management",
        filename="Setup_FICO_Management.exe"
    )
    with open("version_info_setup.txt", "w", encoding="utf-8") as f:
        f.write(v_setup)


def kill_running_instances():
    """Opreste procesele anterioare pentru a preveni WinError 5 de fisier blocat."""
    subprocess.run(
        ["powershell", "-NoProfile", "-Command",
         "Stop-Process -Name 'FICO_Management', 'Setup_FICO_Management' -Force -ErrorAction SilentlyContinue"],
        capture_output=True
    )


def compile_main_app():
    """Compileaza dist/FICO_Management.exe cu PyInstaller."""
    kill_running_instances()
    print("[2/4] Compilare dist/FICO_Management.exe...")
    os.makedirs("dist", exist_ok=True)

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",
        "--onefile",
        "--windowed",
        "--log-level", "ERROR",
        "--name", "FICO_Management",
        "--version-file", "version_info_main.txt",
        "--collect-all", "customtkinter",
        "main.py"
    ]
    subprocess.run(cmd, check=True)


def compile_installer():
    """Compileaza dist/Setup_FICO_Management.exe."""
    print("[3/4] Compilare dist/Setup_FICO_Management.exe...")

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",
        "--onefile",
        "--windowed",
        "--log-level", "ERROR",
        "--name", "Setup_FICO_Management",
        "--version-file", "version_info_setup.txt",
        "--collect-all", "customtkinter",
        "--add-data", "dist/FICO_Management.exe;.",
        "installer_gui.py"
    ]
    subprocess.run(cmd, check=True)


def sign_executables():
    """Semnare Authenticode optionala, cu un certificat existent (nu se creeaza/exporta niciun certificat)."""
    if not SIGN_CERT_SUBJECT:
        print("[4/4] Semnare omisa (FICO_SIGN_CERT_SUBJECT nu este setat).")
        return

    print(f"[4/4] Semnare digitala cu certificatul '{SIGN_CERT_SUBJECT}'...")
    subject = SIGN_CERT_SUBJECT.replace("'", "''")
    ps_script = f"""
    $ErrorActionPreference = "Stop"
    $cert = Get-ChildItem -Path Cert:\\CurrentUser\\My -CodeSigningCert |
        Where-Object {{ $_.Subject -eq '{subject}' }} | Select-Object -First 1
    if (-not $cert) {{ throw "Certificatul Code Signing '{subject}' nu a fost gasit in Cert:\\CurrentUser\\My." }}
    foreach ($exe in @("dist\\FICO_Management.exe", "dist\\Setup_FICO_Management.exe")) {{
        if (Test-Path $exe) {{
            Set-AuthenticodeSignature -FilePath $exe -Certificate $cert -HashAlgorithm SHA256 | Out-Null
        }}
    }}
    Get-AuthenticodeSignature dist\\*.exe | Select-Object Path, Status | Format-Table -AutoSize
    """
    res = subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], capture_output=True, text=True)
    print(res.stdout)
    if res.stderr:
        print("[PowerShell Warning]:", res.stderr.strip())


def main():
    print("==========================================================")
    print("  BUILD FICO MANAGEMENT")
    print("==========================================================")
    create_version_files()
    compile_main_app()
    compile_installer()
    sign_executables()
    print("==========================================================")
    print("  BUILD FINALIZAT")
    print("  1. dist/FICO_Management.exe")
    print("  2. dist/Setup_FICO_Management.exe")
    print("==========================================================")


if __name__ == "__main__":
    main()
