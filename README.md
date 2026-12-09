# FICO Management

A Windows desktop app (Python + CustomTkinter) that analyses a personal credit profile **fully offline**.
It parses Romanian Credit Bureau (Biroul de Credit) reports and ANAF income statements (D112 / income
certificates) from PDF, then estimates the FICO-style score breakdown, the debt-to-income ratio under the
National Bank of Romania (BNR) 40% rule, and generates a prioritised improvement plan.

> The UI text is in Romanian. All bundled data is fictional demo data.

## Features

- **PDF parsing** of Credit Bureau and ANAF reports (PyMuPDF + pdfplumber), with auto-detection of the document type
- **FICO dashboard**: 300-850 gauge, official score reasons, and the 5 scoring pillars (payment history,
  utilisation, history length, new credit/inquiries, credit mix)
- **Credit accounts & BNR debt-to-income** calculator, with a manual income override for "what-if" simulations
- **Hard vs. soft inquiries** timeline
- **Income & taxes** view (net/gross, 3- and 6-month averages, employment tenure)
- **Rule-based advisor** with estimated score gains, plus an optional AI-assistant panel whose prompts are
  passed through a local **anonymiser** (masks national ID numbers, tax IDs, IBANs, phone numbers, names, employer)
- **Safe demo mode**: if no report is supplied, fictional sample PDFs are generated and fallback demo data is used
- **Installer GUI** (per-user install, Desktop/Start Menu shortcuts, uninstall entry) and a PyInstaller build script
  with optional Authenticode signing

## Screenshots

_Add screenshots here._

## Requirements

- Windows 10/11 (the installer uses `winreg` and PowerShell; the main app itself is plain Tkinter)
- Python 3.10+
- `pip install -r requirements.txt`

## Run

```bash
pip install -r requirements.txt
python main.py
```

On first start the app generates two small fictional sample reports (`sample_birou_credit.pdf`,
`sample_anaf_d112.pdf`) in the working directory. Use **"Încarcă Alt Raport PDF"** to load your own report.

## Build (optional)

```bash
python build_and_sign.py
```

Produces `dist/FICO_Management.exe` and `dist/Setup_FICO_Management.exe`.
Code signing is skipped unless `FICO_SIGN_CERT_SUBJECT` is set to the subject of a code-signing
certificate in `Cert:\CurrentUser\My` (e.g. `CN=Your Company`). `FICO_COMPANY_NAME` sets the
company name written into the executable metadata. The `.spec` files can also be used directly with PyInstaller.

## Project structure

| File | Purpose |
| --- | --- |
| `main.py` | Entry point (DPI awareness + launch) |
| `app_ui.py` | CustomTkinter UI, anonymiser, AI-assistant panel |
| `parsers.py` | PDF parsing, data models, sample/demo data generation |
| `analyzer.py` | Score pillars, debt-to-income, advice engine |
| `installer_gui.py` | Per-user Windows installer |
| `build_and_sign.py` | PyInstaller build + optional signing |
| `DESIGN.md` | UI design system (colours, typography, components) |

## Disclaimer

This is a portfolio project, not financial advice. FICO is a trademark of Fair Isaac Corporation; this project
is not affiliated with FICO, Biroul de Credit, ANAF or BNR.

## License

All rights reserved. The source is published for portfolio purposes only; no permission is granted to copy, modify or redistribute it.
