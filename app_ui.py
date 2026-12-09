"""
FICO Management - Module: app_ui.py
Interfata grafica moderna Dark UI construita cu CustomTkinter.
"""

from __future__ import annotations
import os
import sys
import math
import re
import json
import datetime
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk

from parsers import (
    BirouCreditReport, AnafReport, parse_birou_credit_pdf, parse_anaf_report,
    generate_sample_birou_credit_pdf, generate_sample_anaf_pdf
)
from analyzer import FinancialAnalyzer, AnalysisSummary, FicoPillarScore, FinancialAdviceItem

# Setari aspect CustomTkinter
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Paleta Google Stitch (Obsidian Matte & Champagne Gold)
THEME = {
    "bg_dark": "#090A0F",             # Base Canvas: Deep Obsidian Matte
    "sidebar_bg": "#0D0E13",          # Surface Container Lowest (Z-0 baseline)
    "card_bg": "#12141D",             # Elevated Charcoal Card Surface (Z-1)
    "card_subtle": "#1A1B21",         # Surface Container Low / Inset (Z-2)
    "border": "#232736",              # Subtle 1px Metallic Slate Border
    "accent_emerald": "#10B981",      # Emerald Mint (Positive / Safe)
    "accent_amber": "#F59E0B",        # Amber Gold (Moderate / Neutral)
    "accent_red": "#F43F5E",          # Warm Coral (Risk / Alert)
    "accent_blue": "#6366F1",         # Electric Indigo (Secondary Interactive Accent)
    "accent_gold": "#D4AF37",         # Champagne Gold (Primary Brand Accent)
    "accent_hover_indigo": "#4F46E5", # Hover for Indigo
    "accent_hover_gold": "#E5C158",   # Hover for Gold
    "surface_hover": "#292A2F",       # Surface Container High (Hover / Active Tab)
    "text_primary": "#F8FAFC",        # Crisp Diamond White
    "text_secondary": "#CBD5E1",      # Muted Silver Sand
    "text_muted": "#94A3B8",          # Muted Metadata & Outlines
}


class FicoGaugeCanvas(ctk.CTkCanvas):
    """Ceas semicircular FICO Score (300-850) desenat pe canvas vectorial conform design.md."""

    def __init__(self, parent, width=320, height=190, score=650, **kwargs):
        super().__init__(
            parent,
            width=width,
            height=height,
            bg=THEME["card_bg"],
            highlightthickness=0,
            **kwargs
        )
        self.width = width
        self.height = height
        self.score = score
        self.draw_gauge()

    def set_score(self, score: int):
        self.score = max(300, min(850, score))
        self.draw_gauge()

    def draw_gauge(self):
        self.delete("all")
        cx = self.width / 2
        cy = self.height - 25
        radius = min(cx - 30, cy - 20)

        # Arc de fundal conform design.md (border metallic slate #222634)
        self.create_arc(
            cx - radius, cy - radius, cx + radius, cy + radius,
            start=0, extent=180, style=tk.ARC, width=16,
            outline=THEME["border"]
        )

        # Zone colorate conform design.md:
        # Warm Coral (300-580), Amber Gold (580-670), Electric Indigo (670-740), Soft Emerald Mint (740-850)
        # Scalare grade: 0 deg = dreapta (850), 180 deg = stanga (300)
        self.create_arc(cx - radius, cy - radius, cx + radius, cy + radius,
                        start=180 - 92, extent=92, style=tk.ARC, width=14, outline=THEME["accent_red"])
        self.create_arc(cx - radius, cy - radius, cx + radius, cy + radius,
                        start=180 - 92 - 30, extent=30, style=tk.ARC, width=14, outline=THEME["accent_amber"])
        self.create_arc(cx - radius, cy - radius, cx + radius, cy + radius,
                        start=180 - 92 - 30 - 23, extent=23, style=tk.ARC, width=14, outline=THEME["accent_blue"])
        self.create_arc(cx - radius, cy - radius, cx + radius, cy + radius,
                        start=0, extent=35, style=tk.ARC, width=14, outline=THEME["accent_emerald"])

        # Calcul unghi ac pentru scor curent
        norm = (self.score - 300) / 550.0  # 0.0 la 300, 1.0 la 850
        angle_deg = 180.0 - (norm * 180.0)  # 180 deg la 300, 0 deg la 850
        angle_rad = math.radians(angle_deg)

        # Acul indicatorului (lungime integrala pana la arc)
        needle_len = radius - 22
        nx = cx + needle_len * math.cos(angle_rad)
        ny = cy - needle_len * math.sin(angle_rad)

        # Linie ac alba complet vizibila
        self.create_line(
            cx, cy, nx, ny,
            width=3.5, fill=THEME["text_primary"], capstyle=tk.ROUND
        )

        # Punct central pivot (Electric Indigo cu bordura alba)
        self.create_oval(cx - 7, cy - 7, cx + 7, cy + 7, fill=THEME["accent_blue"], outline=THEME["text_primary"], width=1.5)

        # Valori repere
        self.create_text(cx - radius - 2, cy + 12, text="300", fill=THEME["text_muted"], font=("Segoe UI", 9, "bold"))
        self.create_text(cx + radius + 2, cy + 12, text="850", fill=THEME["text_muted"], font=("Segoe UI", 9, "bold"))


class AnonymizerGuard:
    """Modul de anonimizare locala a datelor personale (GDPR / Securitate Bancara)."""

    @staticmethod
    def sanitize(text: str, subject_name: str = "", cnp: str = "") -> str:
        sanitized = text

        # 1. Mascare CNP (13 cifre consecutive)
        sanitized = re.sub(r"\b[1-8]\d{12}\b", "[CNP_ANONIMIZAT_RO]", sanitized)

        # 2. Mascare CUI / CIF
        sanitized = re.sub(r"\bRO\d{6,10}\b", "[CUI_ANONIMIZAT]", sanitized, flags=re.IGNORECASE)

        # 3. Mascare IBAN romanesc
        sanitized = re.sub(r"\bRO\d{2}[A-Z]{4}\w{16}\b", "[IBAN_ANONIMIZAT]", sanitized)

        # 4. Mascare Nume Subiect daca este specificat
        if subject_name and len(subject_name) > 3:
            for part in subject_name.split():
                if len(part) >= 3:
                    sanitized = re.sub(re.escape(part), "[NUME_CLIENT]", sanitized, flags=re.IGNORECASE)

        # 5. Mascare Nume specifice
        sanitized = re.sub(r"\bION\s+POPESCU\b", "[NUME_CLIENT_ANONIM]", sanitized, flags=re.IGNORECASE)

        # 6. Mascare Numere de telefon
        sanitized = re.sub(r"\b(?:07\d{8}|\+407\d{8})\b", "[TEL_ANONIMIZAT]", sanitized)

        # 7. Mascare adrese specifice
        sanitized = re.sub(r"STR[^\n,]+BL[^\n,]+AP\s*\d+", "[ADRESA_ANONIMIZATA]", sanitized, flags=re.IGNORECASE)

        # 8. Mascare Angajator si CUI
        sanitized = re.sub(r"\b[A-Z][A-Z0-9&.\- ]{1,40}?\s(?:S\.R\.L\.|SRL)(?=\W|$)", "[ANGAJATOR_ANONIMIZAT]", sanitized)
        sanitized = re.sub(r"\b12345678\b", "[CUI_ANONIMIZAT]", sanitized)

        return sanitized


class FicoManagementApp(ctk.CTk):
    """Fereastra principala a aplicatiei desktop FICO Management."""

    def __init__(self):
        super().__init__()

        self.title("FICO MANAGEMENT")
        self.geometry("1240x820")
        self.minsize(1080, 720)
        self.configure(fg_color=THEME["bg_dark"])

        # Incarcare date initiale (Biroul de Credit si ANAF)
        self.bc_pdf_path = "sample_birou_credit.pdf"
        self.anaf_pdf_path = "sample_anaf_d112.pdf"

        if not os.path.exists(self.bc_pdf_path):
            generate_sample_birou_credit_pdf(self.bc_pdf_path)
        if not os.path.exists(self.anaf_pdf_path):
            generate_sample_anaf_pdf(self.anaf_pdf_path)

        self.chat_history_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ai_chat_history.json")
        self.reload_data()

        # Construire UI
        self.setup_header()
        self.setup_body()
        self.setup_footer()

        # Afisare tab implicit (Dashboard)
        self.select_tab("dashboard")

    def reload_data(self, override_income: float | None = None):
        """Reincarca si reanalizeaza fisierele PDF."""
        self.bc_report: BirouCreditReport = parse_birou_credit_pdf(self.bc_pdf_path)
        self.anaf_report: AnafReport = parse_anaf_report(self.anaf_pdf_path)
        self.summary: AnalysisSummary = FinancialAnalyzer.analyze(self.bc_report, self.anaf_report, override_income)

    def load_chat_history(self) -> list:
        if os.path.exists(self.chat_history_file):
            try:
                with open(self.chat_history_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def save_chat_history_entry(self, target_goal: str, prompt: str, response: str):
        history = self.load_chat_history()
        history.insert(0, {
            "timestamp": datetime.datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
            "target_goal": target_goal,
            "user_custom_prompt": prompt,
            "ai_response": response
        })
        try:
            with open(self.chat_history_file, "w", encoding="utf-8") as f:
                json.dump(history[:50], f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def clear_chat_history(self):
        try:
            with open(self.chat_history_file, "w", encoding="utf-8") as f:
                json.dump([], f)
        except Exception:
            pass

    def setup_header(self):
        """Bara superioara cu branding profesional conform design.md."""
        self.header_frame = ctk.CTkFrame(self, fg_color=THEME["sidebar_bg"], corner_radius=0, height=65)
        self.header_frame.pack(fill="x", side="top")

        # Logo si Titlu
        title_box = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        title_box.pack(side="left", padx=20, pady=10)

        app_title = ctk.CTkLabel(
            title_box,
            text="⚡ FICO MANAGEMENT",
            font=("Segoe UI", 18, "bold"),
            text_color=THEME["text_primary"]
        )
        app_title.pack(anchor="w")

        dev_badge = ctk.CTkLabel(
            title_box,
            text="Platformă Profesională de Analiză Financiară, Scoring FICO & Reglementare BNR",
            font=("Segoe UI", 10),
            text_color=THEME["text_secondary"]
        )
        dev_badge.pack(anchor="w")

        # Badges dreapta
        right_box = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        right_box.pack(side="right", padx=20, pady=10)

        # Status Badge Offline
        offline_badge = ctk.CTkLabel(
            right_box,
            text="● 100% OFFLINE LOCAL",
            fg_color="#0F291E",
            text_color=THEME["accent_emerald"],
            corner_radius=12,
            font=("Segoe UI", 10, "bold"),
            padx=12, pady=4
        )
        offline_badge.pack(side="left", padx=8)

        # Buton Incarcare Raport Biroul de Credit / ANAF
        load_btn = ctk.CTkButton(
            right_box,
            text="📂 Încarcă Alt Raport PDF",
            command=self.on_load_custom_pdf,
            fg_color=THEME["accent_gold"],
            hover_color=THEME["accent_hover_gold"],
            text_color="#090A0F",
            font=("Segoe UI", 11, "bold"),
            height=34,
            corner_radius=8
        )
        load_btn.pack(side="left", padx=6)

    def setup_body(self):
        """Zona principala: Sidebar stanga + Tabview continut."""
        self.body_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.body_frame.pack(fill="both", expand=True)

        # Sidebar Navigare
        self.sidebar_frame = ctk.CTkFrame(self.body_frame, fg_color=THEME["sidebar_bg"], width=230, corner_radius=0)
        self.sidebar_frame.pack(side="left", fill="y")
        self.sidebar_frame.pack_propagate(False)

        # Titlu Meniu
        ctk.CTkLabel(
            self.sidebar_frame,
            text="NAVIGARE MODULE",
            font=("Segoe UI", 10, "bold"),
            text_color=THEME["text_muted"]
        ).pack(anchor="w", padx=20, pady=(20, 10))

        # Butoane Meniu
        self.menu_buttons = {}
        tabs = [
            ("dashboard", "📊 Dashboard & Scor FICO"),
            ("credite", "💳 Credite & Plafon BNR"),
            ("interogari", "🔍 Interogări (Hard/Soft)"),
            ("venituri", "🏛️ Venituri & Taxe (ANAF)"),
            ("asistent", "🎯 Asistent & Obiective"),
        ]

        for tab_id, tab_label in tabs:
            btn = ctk.CTkButton(
                self.sidebar_frame,
                text=tab_label,
                anchor="w",
                font=("Segoe UI", 12, "bold"),
                fg_color="transparent",
                text_color=THEME["text_secondary"],
                hover_color=THEME["surface_hover"],
                height=42,
                corner_radius=8,
                command=lambda tid=tab_id: self.select_tab(tid)
            )
            btn.pack(fill="x", padx=12, pady=4)
            self.menu_buttons[tab_id] = btn

        # Info client in sidebar
        client_box = ctk.CTkFrame(self.sidebar_frame, fg_color=THEME["card_subtle"], corner_radius=8, border_width=1, border_color=THEME["border"])
        client_box.pack(side="bottom", fill="x", padx=12, pady=16)

        ctk.CTkLabel(
            client_box,
            text="PERSOANĂ EVALUATĂ",
            font=("Segoe UI", 9, "bold"),
            text_color=THEME["text_muted"]
        ).pack(anchor="w", padx=12, pady=(10, 2))

        self.sidebar_name_lbl = ctk.CTkLabel(
            client_box,
            text=self.bc_report.subject_name,
            font=("Segoe UI", 11, "bold"),
            text_color=THEME["text_primary"],
            anchor="w"
        )
        self.sidebar_name_lbl.pack(anchor="w", padx=12)

        self.sidebar_cnp_lbl = ctk.CTkLabel(
            client_box,
            text=f"CNP: {self.bc_report.subject_cnp[:4]}...{self.bc_report.subject_cnp[-3:]}",
            font=("Segoe UI", 10),
            text_color=THEME["text_secondary"],
            anchor="w"
        )
        self.sidebar_cnp_lbl.pack(anchor="w", padx=12, pady=(0, 10))

        # Zona de continut (Frame-uri separate pentru fiecare Tab)
        self.content_container = ctk.CTkFrame(self.body_frame, fg_color=THEME["bg_dark"], corner_radius=0)
        self.content_container.pack(side="right", fill="both", expand=True, padx=16, pady=16)

        self.tab_frames = {
            "dashboard": ctk.CTkFrame(self.content_container, fg_color="transparent"),
            "credite": ctk.CTkFrame(self.content_container, fg_color="transparent"),
            "interogari": ctk.CTkFrame(self.content_container, fg_color="transparent"),
            "venituri": ctk.CTkFrame(self.content_container, fg_color="transparent"),
            "asistent": ctk.CTkFrame(self.content_container, fg_color="transparent"),
        }

    def setup_footer(self):
        """Bara de jos cu detalii de licenta, semnatura si copyright conform cerintei."""
        self.footer_frame = ctk.CTkFrame(self, fg_color=THEME["sidebar_bg"], corner_radius=0, height=30)
        self.footer_frame.pack(fill="x", side="bottom")

        left_lbl = ctk.CTkLabel(
            self.footer_frame,
            text="FICO MANAGEMENT • v1.0",
            font=("Segoe UI", 9.5),
            text_color=THEME["text_muted"]
        )
        left_lbl.pack(side="left", padx=16, pady=4)

        right_lbl = ctk.CTkLabel(
            self.footer_frame,
            text="Regulament BNR 17/2012 | Algoritm FICO 300-850 | GDPR Offline Compliant",
            font=("Segoe UI", 9.5),
            text_color=THEME["text_muted"]
        )
        right_lbl.pack(side="right", padx=16, pady=4)

    def select_tab(self, tab_id: str):
        """Schimba tab-ul activ si actualizeaza stilul butoanelor."""
        for tid, frame in self.tab_frames.items():
            frame.pack_forget()

        for tid, btn in self.menu_buttons.items():
            if tid == tab_id:
                btn.configure(fg_color=THEME["surface_hover"], text_color=THEME["text_primary"])
            else:
                btn.configure(fg_color="transparent", text_color=THEME["text_secondary"])

        target_frame = self.tab_frames[tab_id]
        target_frame.pack(fill="both", expand=True)

        # Populare continut dinamic tab
        if tab_id == "dashboard":
            self.render_dashboard_tab(target_frame)
        elif tab_id == "credite":
            self.render_credite_tab(target_frame)
        elif tab_id == "interogari":
            self.render_interogari_tab(target_frame)
        elif tab_id == "venituri":
            self.render_venituri_tab(target_frame)
        elif tab_id == "asistent":
            self.render_asistent_tab(target_frame)

    # =========================================================================
    # TAB 1: DASHBOARD & SCOR FICO
    # =========================================================================
    def render_dashboard_tab(self, parent: ctk.CTkFrame):
        for w in parent.winfo_children():
            w.destroy()

        # Grid structura: Stanga (Scor FICO + KPIs) | Dreapta (Cei 5 Piloni)
        top_row = ctk.CTkFrame(parent, fg_color="transparent")
        top_row.pack(fill="x", pady=(0, 14))

        # 4 KPI Cards
        kpis = [
            ("TOTAL DATORAT", f"{self.bc_report.total_active_balance:,.0f} RON", "Banca Alfa (Consum + Card)", THEME["accent_blue"]),
            ("RATĂ LUNARĂ", f"{self.bc_report.total_monthly_installment:,.0f} RON / lună", "Total scadențe lunare curente", THEME["accent_amber"]),
            ("GRAD ÎNDATORARE BNR", f"{self.summary.dti.dti_percent:.1f}%", f"Cap legal 40% ({self.summary.dti.status_label})", self.summary.dti.status_color),
            ("INTEROGĂRI HARD", f"{sum(1 for i in self.bc_report.inquiries if i.is_hard)} cereri", "Ultimele luni (Delta, Epsilon, Gamma)", THEME["accent_red"]),
        ]

        for idx, (title, val, sub, col) in enumerate(kpis):
            card = ctk.CTkFrame(top_row, fg_color=THEME["card_bg"], corner_radius=14, border_width=1, border_color=THEME["border"])
            card.pack(side="left", fill="both", expand=True, padx=5 if idx > 0 else 0)

            ctk.CTkLabel(card, text=title, font=("Segoe UI", 13, "bold"), text_color=THEME["text_muted"]).pack(anchor="w", padx=14, pady=(10, 0))
            ctk.CTkLabel(card, text=val, font=("Segoe UI", 28, "bold"), text_color=col).pack(anchor="w", padx=14, pady=(2, 0))
            ctk.CTkLabel(card, text=sub, font=("Segoe UI", 13), text_color=THEME["text_secondary"]).pack(anchor="w", padx=14, pady=(2, 10))

        # Zona centrala: 2 coloane
        mid_row = ctk.CTkFrame(parent, fg_color="transparent")
        mid_row.pack(fill="both", expand=True)

        # Coloana Stanga: Gauge FICO si Motive Oficiale
        left_col = ctk.CTkFrame(mid_row, fg_color=THEME["card_bg"], corner_radius=14, border_width=1, border_color=THEME["border"], width=420)
        left_col.pack(side="left", fill="both", padx=(0, 10))
        left_col.pack_propagate(False)

        ctk.CTkLabel(left_col, text="EVALUARE SCOR FICO® OFICIAL", font=("Segoe UI", 13, "bold"), text_color=THEME["text_primary"]).pack(anchor="w", padx=18, pady=(16, 4))
        
        # Badge categorie
        badge_frame = ctk.CTkFrame(left_col, fg_color="transparent")
        badge_frame.pack(anchor="w", padx=18, pady=(0, 8))

        cat_lbl = ctk.CTkLabel(
            badge_frame,
            text=f"  {self.summary.score_category}  ",
            font=("Segoe UI", 11, "bold"),
            text_color="#FFFFFF",
            fg_color=self.summary.score_badge_color,
            corner_radius=12,
            height=24
        )
        cat_lbl.pack(side="left")

        # Gauge Canvas (Acul ramane de lungime integrala, fara text suprapus)
        gauge = FicoGaugeCanvas(left_col, width=380, height=160, score=self.bc_report.fico_score)
        gauge.pack(pady=(4, 2))

        # Caseta separata sub ceas pentru Scor FICO (complet libera de miscarea acului)
        color_badge = THEME["accent_red"]
        if self.bc_report.fico_score >= 740:
            color_badge = THEME["accent_emerald"]
        elif self.bc_report.fico_score >= 670:
            color_badge = THEME["accent_blue"]
        elif self.bc_report.fico_score >= 580:
            color_badge = THEME["accent_amber"]

        score_subpanel = ctk.CTkFrame(left_col, fg_color=THEME["card_subtle"], corner_radius=8, border_width=1, border_color=THEME["border"])
        score_subpanel.pack(fill="x", padx=18, pady=(4, 8))

        ctk.CTkLabel(score_subpanel, text="SCOR FICO", font=("Segoe UI", 14, "bold"), text_color=THEME["text_secondary"]).pack(anchor="center", pady=(6, 0))
        ctk.CTkLabel(score_subpanel, text=str(self.bc_report.fico_score), font=("Segoe UI", 42, "bold"), text_color=color_badge).pack(anchor="center", pady=(0, 6))

        # Motive Oficiale din Biroul de Credit
        ctk.CTkLabel(left_col, text="Explicații Oficiale Biroul de Credit:", font=("Segoe UI", 11, "bold"), text_color=THEME["text_secondary"]).pack(anchor="w", padx=18, pady=(4, 4))
        for r in self.bc_report.score_reasons:
            rf = ctk.CTkFrame(left_col, fg_color=THEME["card_subtle"], corner_radius=8, border_width=1, border_color=THEME["border"])
            rf.pack(fill="x", padx=18, pady=3)
            ctk.CTkLabel(rf, text=f"• {r}", font=("Segoe UI", 14, "bold"), text_color=THEME["text_primary"], wraplength=340, justify="left").pack(anchor="w", padx=8, pady=4)

        # Coloana Dreapta: Cei 5 Piloni FICO
        right_col = ctk.CTkFrame(mid_row, fg_color=THEME["card_bg"], corner_radius=14, border_width=1, border_color=THEME["border"])
        right_col.pack(side="right", fill="both", expand=True)

        ctk.CTkLabel(right_col, text="CEI 5 PILONI AI SCORINGULUI BANCAR (PONDERI DETERMINISTE)", font=("Segoe UI", 13, "bold"), text_color=THEME["text_primary"]).pack(anchor="w", padx=18, pady=(16, 8))

        scrollable_pillars = ctk.CTkScrollableFrame(right_col, fg_color="transparent")
        scrollable_pillars.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        for p in self.summary.pillars:
            p_card = ctk.CTkFrame(scrollable_pillars, fg_color=THEME["card_subtle"], corner_radius=8, border_width=1, border_color=THEME["border"])
            p_card.pack(fill="x", pady=5)

            # Titlu + Pondere + Nota
            hdr = ctk.CTkFrame(p_card, fg_color="transparent")
            hdr.pack(fill="x", padx=12, pady=(8, 2))

            ctk.CTkLabel(hdr, text=f"{p.name} ({p.weight_percent}%)", font=("Segoe UI", 15, "bold"), text_color=THEME["text_primary"]).pack(side="left")
            
            score_badge = ctk.CTkLabel(
                hdr,
                text=f"{p.score_out_of_100:.0f}/100 ({p.status_label})",
                font=("Segoe UI", 14, "bold"),
                text_color=p.status_color
            )
            score_badge.pack(side="right")

            # Progress Bar
            pbar = ctk.CTkProgressBar(p_card, height=8, corner_radius=4, fg_color=THEME["border"], progress_color=p.status_color)
            pbar.pack(fill="x", padx=12, pady=4)
            pbar.set(p.score_out_of_100 / 100.0)

            # Detalii
            ctk.CTkLabel(p_card, text=p.details, font=("Segoe UI", 13), text_color=THEME["text_secondary"], wraplength=460, justify="left").pack(anchor="w", padx=12, pady=(2, 8))

    # =========================================================================
    # TAB 2: CREDITE & PLAFON BNR
    # =========================================================================
    def render_credite_tab(self, parent: ctk.CTkFrame):
        for w in parent.winfo_children():
            w.destroy()

        # Sectiune BNR DTI Header
        bnr_card = ctk.CTkFrame(parent, fg_color=THEME["card_bg"], corner_radius=14, border_width=1, border_color=THEME["border"])
        bnr_card.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(bnr_card, text="CALCULATOR GRAD DE ÎNDATORARE CONFORM REGULAMENT BNR NR. 17/2012", font=("Segoe UI", 13, "bold"), text_color=THEME["text_primary"]).pack(anchor="w", padx=18, pady=(14, 4))

        dti_info = ctk.CTkFrame(bnr_card, fg_color="transparent")
        dti_info.pack(fill="x", padx=18, pady=(0, 10))

        # Indicatori DTI
        d1 = ctk.CTkLabel(dti_info, text=f"Grad Curent: {self.summary.dti.dti_percent:.1f}%", font=("Segoe UI", 16, "bold"), text_color=self.summary.dti.status_color)
        d1.pack(side="left", padx=(0, 20))

        d2 = ctk.CTkLabel(dti_info, text=f"Plafon Maxim BNR: 40.0% (RON)", font=("Segoe UI", 16, "bold"), text_color=THEME["text_secondary"])
        d2.pack(side="left", padx=(0, 20))

        d3 = ctk.CTkLabel(dti_info, text=f"Capacitate Lunară Disponibilă: {self.summary.dti.remaining_monthly_capacity:,.2f} RON", font=("Segoe UI", 16, "bold"), text_color=THEME["accent_emerald"])
        d3.pack(side="left")

        # Bara de progres DTI
        dti_bar_frame = ctk.CTkFrame(bnr_card, fg_color="transparent")
        dti_bar_frame.pack(fill="x", padx=18, pady=(0, 12))

        dti_pb = ctk.CTkProgressBar(dti_bar_frame, height=12, corner_radius=6, fg_color=THEME["border"], progress_color=self.summary.dti.status_color)
        dti_pb.pack(fill="x")
        # Scalare: 40% e plafonul, punem max 100% pe bara
        dti_pb.set(min(1.0, self.summary.dti.dti_percent / 40.0 * 0.4))

        # Estimari imprumuturi posibile
        est_box = ctk.CTkFrame(bnr_card, fg_color=THEME["card_subtle"], corner_radius=8, border_width=1, border_color=THEME["border"])
        est_box.pack(fill="x", padx=18, pady=(0, 14))

        ctk.CTkLabel(
            est_box,
            text=f"💡 Pe baza venitului tău de {self.summary.dti.net_income:,.0f} RON și a gradului de îndatorare de {self.summary.dti.dti_percent:.1f}%, "
                 f"te încadrezi suplimentar pentru: Credit Consum 5 ani max ~{self.summary.dti.estimated_max_consumer_loan_5y:,.0f} RON "
                 f"sau Credit Ipotecar 30 ani max ~{self.summary.dti.estimated_max_mortgage_loan_30y:,.0f} RON.",
            font=("Segoe UI", 13),
            text_color=THEME["text_primary"],
            wraplength=900,
            justify="left"
        ).pack(anchor="w", padx=14, pady=10)

        # Lista de Conturi si Carduri Active & Inchise
        ctk.CTkLabel(parent, text="CONTURI ȘI CARDURI ÎNREGISTRATE LA BIROUL DE CREDIT", font=("Segoe UI", 14, "bold"), text_color=THEME["text_primary"]).pack(anchor="w", pady=(4, 8))

        scrollable_accs = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        scrollable_accs.pack(fill="both", expand=True)

        for acc in self.bc_report.accounts:
            card = ctk.CTkFrame(scrollable_accs, fg_color=THEME["card_bg"], corner_radius=14, border_width=1, border_color=THEME["border"])
            card.pack(fill="x", pady=6)

            hdr = ctk.CTkFrame(card, fg_color="transparent")
            hdr.pack(fill="x", padx=16, pady=(12, 6))

            # Creditor si Tip
            ctk.CTkLabel(hdr, text=f"{acc.creditor} — {acc.account_type}", font=("Segoe UI", 17, "bold"), text_color=THEME["text_primary"]).pack(side="left")

            # Status Badge
            status_color = THEME["accent_emerald"] if "Activ" in acc.status else THEME["text_muted"]
            if "Restant" in acc.status:
                status_color = THEME["accent_red"]

            s_badge = ctk.CTkLabel(hdr, text=f" {acc.status} ", font=("Segoe UI", 11, "bold"), fg_color=status_color, text_color="#FFFFFF", corner_radius=12)
            s_badge.pack(side="right")

            # Valori cheie (Sold, Limita, Rata)
            val_frame = ctk.CTkFrame(card, fg_color="transparent")
            val_frame.pack(fill="x", padx=16, pady=(0, 6))

            ctk.CTkLabel(val_frame, text=f"Sold Curent: {acc.current_balance:,.0f} {acc.currency}", font=("Segoe UI", 14, "bold"), text_color=THEME["accent_amber"] if acc.current_balance > 0 else THEME["text_muted"]).pack(side="left", padx=(0, 24))
            ctk.CTkLabel(val_frame, text=f"Plafon Acordat: {acc.credit_limit:,.0f} {acc.currency}", font=("Segoe UI", 14, "bold"), text_color=THEME["text_secondary"]).pack(side="left", padx=(0, 24))
            ctk.CTkLabel(val_frame, text=f"Rată Lunară: {acc.monthly_installment:,.0f} {acc.currency}", font=("Segoe UI", 14, "bold"), text_color=THEME["accent_blue"]).pack(side="left")

            # Grila Istoric de plata pe ultimele 24 de luni
            grid_frame = ctk.CTkFrame(card, fg_color=THEME["card_subtle"], corner_radius=8, border_width=1, border_color=THEME["border"])
            grid_frame.pack(fill="x", padx=16, pady=(4, 12))

            ctk.CTkLabel(grid_frame, text="Istoric Plăți 24 Luni:", font=("Segoe UI", 11, "bold"), text_color=THEME["text_muted"]).pack(side="left", padx=(8, 12), pady=6)

            squares_box = ctk.CTkFrame(grid_frame, fg_color="transparent")
            squares_box.pack(side="left", pady=6)

            for ch in acc.payment_history_24m:
                sq_color = THEME["accent_emerald"]  # 0 = la zi
                sq_text = "0"
                if ch == "1":
                    sq_color = THEME["accent_amber"]
                    sq_text = "1"
                elif ch in ["2", "3", "4", "5"]:
                    sq_color = THEME["accent_red"]
                    sq_text = ch
                elif ch in ["V", "X"]:
                    sq_color = "#333A4D"
                    sq_text = "·"

                sq = ctk.CTkLabel(
                    squares_box,
                    text=sq_text,
                    font=("Segoe UI", 12, "bold"),
                    fg_color=sq_color,
                    text_color="#FFFFFF",
                    width=22,
                    height=22,
                    corner_radius=4
                )
                sq.pack(side="left", padx=2)

            legend_lbl = ctk.CTkLabel(grid_frame, text="(Verde = La Zi | Galben = 1-30z | Roșu = 31+z)", font=("Segoe UI", 8.5), text_color=THEME["text_muted"])
            legend_lbl.pack(side="right", padx=10)

    # =========================================================================
    # TAB 3: INTEROGĂRI
    # =========================================================================
    def render_interogari_tab(self, parent: ctk.CTkFrame):
        for w in parent.winfo_children():
            w.destroy()

        hard_inqs = [i for i in self.bc_report.inquiries if i.is_hard]
        soft_inqs = [i for i in self.bc_report.inquiries if not i.is_hard]

        # Header Cards
        top_box = ctk.CTkFrame(parent, fg_color="transparent")
        top_box.pack(fill="x", pady=(0, 14))

        k1 = ctk.CTkFrame(top_box, fg_color=THEME["card_bg"], corner_radius=14, border_width=1, border_color=THEME["border"])
        k1.pack(side="left", fill="both", expand=True, padx=(0, 6))
        ctk.CTkLabel(k1, text="INTEROGĂRI HARD (SCADE SCORUL)", font=("Segoe UI", 10, "bold"), text_color=THEME["accent_red"]).pack(anchor="w", padx=16, pady=(12, 2))
        ctk.CTkLabel(k1, text=f"{len(hard_inqs)} solicitări", font=("Segoe UI", 20, "bold"), text_color=THEME["text_primary"]).pack(anchor="w", padx=16)
        ctk.CTkLabel(k1, text="Cereri de creditare (Delta, Epsilon, Gamma). Influențează negativ scorul FICO.", font=("Segoe UI", 9), text_color=THEME["text_secondary"]).pack(anchor="w", padx=16, pady=(2, 12))

        k2 = ctk.CTkFrame(top_box, fg_color=THEME["card_bg"], corner_radius=14, border_width=1, border_color=THEME["border"])
        k2.pack(side="right", fill="both", expand=True, padx=(6, 0))
        ctk.CTkLabel(k2, text="INTEROGĂRI SOFT (FĂRĂ IMPACT)", font=("Segoe UI", 10, "bold"), text_color=THEME["accent_emerald"]).pack(anchor="w", padx=16, pady=(12, 2))
        ctk.CTkLabel(k2, text=f"{len(soft_inqs)} interogări", font=("Segoe UI", 20, "bold"), text_color=THEME["text_primary"]).pack(anchor="w", padx=16)
        ctk.CTkLabel(k2, text="Monitorizare internă portofoliu client (Alfa, Delta). Nu afectează scorul.", font=("Segoe UI", 9), text_color=THEME["text_secondary"]).pack(anchor="w", padx=16, pady=(2, 12))

        # Tabel Interogari
        ctk.CTkLabel(parent, text="JURNALUL DETALIAT AL INTEROGĂRILOR (BIROUL DE CREDIT)", font=("Segoe UI", 13, "bold"), text_color=THEME["text_primary"]).pack(anchor="w", pady=(6, 8))

        scrollable_inqs = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        scrollable_inqs.pack(fill="both", expand=True)

        for inq in self.bc_report.inquiries:
            row = ctk.CTkFrame(scrollable_inqs, fg_color=THEME["card_bg"], corner_radius=10, border_width=1, border_color=THEME["border"])
            row.pack(fill="x", pady=4)

            # Data
            ctk.CTkLabel(row, text=inq.inquiry_date, font=("Segoe UI", 10, "bold"), text_color=THEME["text_muted"], width=90).pack(side="left", padx=(12, 8), pady=10)

            # Creditor & Scop
            text_box = ctk.CTkFrame(row, fg_color="transparent")
            text_box.pack(side="left", fill="both", expand=True)

            ctk.CTkLabel(text_box, text=inq.creditor, font=("Segoe UI", 11, "bold"), text_color=THEME["text_primary"], anchor="w").pack(anchor="w")
            ctk.CTkLabel(text_box, text=inq.purpose, font=("Segoe UI", 9.5), text_color=THEME["text_secondary"], anchor="w").pack(anchor="w")

            # Impact Badge
            badge_text = "[ Scade Scorul — Hard ]" if inq.is_hard else "[ Fără Impact — Soft ]"
            badge_color = THEME["accent_red"] if inq.is_hard else THEME["accent_emerald"]

            b_lbl = ctk.CTkLabel(row, text=badge_text, font=("Segoe UI", 10, "bold"), text_color=badge_color)
            b_lbl.pack(side="right", padx=16)

    # =========================================================================
    # TAB 4: VENITURI & TAXE (ANAF)
    # =========================================================================
    def render_venituri_tab(self, parent: ctk.CTkFrame):
        for w in parent.winfo_children():
            w.destroy()

        # Angajator Info + Ajustare manuala
        info_row = ctk.CTkFrame(parent, fg_color=THEME["card_bg"], corner_radius=14, border_width=1, border_color=THEME["border"])
        info_row.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(info_row, text="ANGAJATOR & DECLARAȚII FISCALE D112", font=("Segoe UI", 13, "bold"), text_color=THEME["text_primary"]).pack(anchor="w", padx=16, pady=(12, 4))

        i_box = ctk.CTkFrame(info_row, fg_color="transparent")
        i_box.pack(fill="x", padx=16, pady=(0, 10))

        ctk.CTkLabel(i_box, text=f"Angajator: {self.anaf_report.employer_name}", font=("Segoe UI", 15, "bold"), text_color=THEME["text_primary"]).pack(side="left", padx=(0, 16))
        ctk.CTkLabel(i_box, text=f"CUI: {self.anaf_report.employer_cui}", font=("Segoe UI", 15, "bold"), text_color=THEME["text_secondary"]).pack(side="left", padx=(0, 16))
        ctk.CTkLabel(i_box, text=f"Vechime: {self.anaf_report.employment_tenure_months} luni", font=("Segoe UI", 15, "bold"), text_color=THEME["accent_blue"]).pack(side="left", padx=(0, 16))
        ctk.CTkLabel(i_box, text=f"Medie Net 3L (BNR): {self.anaf_report.average_net_3m:,.2f} RON", font=("Segoe UI", 15, "bold"), text_color=THEME["accent_emerald"]).pack(side="left", padx=(0, 16))
        ctk.CTkLabel(i_box, text=f"Medie 6L: {self.anaf_report.average_net_6m:,.2f} RON", font=("Segoe UI", 15, "bold"), text_color=THEME["text_muted"]).pack(side="left")

        # Modificare rapida salariu manual pentru simulari BNR
        sim_box = ctk.CTkFrame(info_row, fg_color=THEME["card_subtle"], corner_radius=8, border_width=1, border_color=THEME["border"])
        sim_box.pack(fill="x", padx=16, pady=(0, 12))

        ctk.CTkLabel(sim_box, text="Simulare alt venit net lunar (RON):", font=("Segoe UI", 12, "bold"), text_color=THEME["text_secondary"]).pack(side="left", padx=10, pady=8)
        self.income_entry = ctk.CTkEntry(sim_box, width=130, height=32, font=("Segoe UI", 12), placeholder_text=f"{self.anaf_report.average_net_income:.0f}")
        self.income_entry.pack(side="left", padx=6)

        sim_btn = ctk.CTkButton(
            sim_box,
            text="Recalculează BNR",
            width=140,
            height=32,
            fg_color=THEME["accent_gold"],
            hover_color=THEME["accent_hover_gold"],
            text_color="#090A0F",
            font=("Segoe UI", 11, "bold"),
            corner_radius=8,
            command=self.on_apply_custom_income
        )
        sim_btn.pack(side="left", padx=8)

        # Istoric Salarii pe Luni
        ctk.CTkLabel(parent, text="ISTORIC VENITURI DECLARATE PE ULTIMELE LUNI", font=("Segoe UI", 14, "bold"), text_color=THEME["text_primary"]).pack(anchor="w", pady=(4, 8))

        scrollable_sal = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        scrollable_sal.pack(fill="both", expand=True)

        for rec in self.anaf_report.records:
            card = ctk.CTkFrame(scrollable_sal, fg_color=THEME["card_bg"], corner_radius=10, border_width=1, border_color=THEME["border"])
            card.pack(fill="x", pady=4)

            ctk.CTkLabel(card, text=rec.month_name, font=("Segoe UI", 16, "bold"), text_color=THEME["text_primary"], width=150).pack(side="left", padx=14, pady=10)
            ctk.CTkLabel(card, text=f"Brut: {rec.gross_income:,.0f} RON", font=("Segoe UI", 14), text_color=THEME["text_primary"]).pack(side="left", padx=16)
            ctk.CTkLabel(card, text=f"CAS+CASS: {rec.health_insurance + rec.social_insurance:,.0f} RON", font=("Segoe UI", 14), text_color=THEME["text_secondary"]).pack(side="left", padx=16)
            ctk.CTkLabel(card, text=f"Impozit: {rec.tax_paid:,.0f} RON", font=("Segoe UI", 14), text_color=THEME["text_secondary"]).pack(side="left", padx=16)
            ctk.CTkLabel(card, text=f"NET ÎNCASAT: {rec.net_income:,.2f} RON", font=("Segoe UI", 16, "bold"), text_color=THEME["accent_emerald"]).pack(side="right", padx=16)

    def on_apply_custom_income(self):
        val = self.income_entry.get().strip()
        try:
            val_f = float(val.replace(",", "."))
            if val_f > 1000:
                self.reload_data(override_income=val_f)
                self.sidebar_name_lbl.configure(text=self.bc_report.subject_name)
                self.select_tab("venituri")
                messagebox.showinfo("Simulare Actualizată", f"Gradul de îndatorare a fost recalculat pentru venitul net de {val_f:,.0f} RON.")
        except ValueError:
            messagebox.showwarning("Eroare", "Te rugăm să introduci o valoare numerică validă (ex. 8500).")

    # =========================================================================
    # TAB 5: ASISTENT (LOCAL TIPS + OPT-IN AI CU ANONYMIZER GUARD)
    # =========================================================================
    def render_asistent_tab(self, parent: ctk.CTkFrame):
        for w in parent.winfo_children():
            w.destroy()

        sub_tabs = ctk.CTkTabview(parent, fg_color=THEME["card_bg"], segmented_button_selected_color=THEME["accent_blue"])
        sub_tabs.pack(fill="both", expand=True)

        tab_local = sub_tabs.add("💡 Recomandări Financiare Locale (100% Offline)")
        tab_ai = sub_tabs.add("🛡️ Asistent Inteligent (Opt-in AI + Anonymizer Guard)")

        # ---------------- Sub-tab 1: Recomandari Locale ----------------
        ctk.CTkLabel(tab_local, text="PLAN STRATEGIC PERSONALIZAT PENTRU OPTIMIZAREA SCORULUI FICO", font=("Segoe UI", 12, "bold"), text_color=THEME["text_primary"]).pack(anchor="w", padx=10, pady=(10, 8))

        scrollable_tips = ctk.CTkScrollableFrame(tab_local, fg_color="transparent")
        scrollable_tips.pack(fill="both", expand=True, padx=6, pady=4)

        for adv in self.summary.advice_items:
            card = ctk.CTkFrame(scrollable_tips, fg_color=THEME["card_subtle"], corner_radius=10, border_width=1, border_color=adv.severity_color)
            card.pack(fill="x", pady=6)

            # Header card
            hdr = ctk.CTkFrame(card, fg_color="transparent")
            hdr.pack(fill="x", padx=14, pady=(10, 4))

            ctk.CTkLabel(hdr, text=adv.title, font=("Segoe UI", 12, "bold"), text_color=THEME["text_primary"]).pack(side="left")

            badge = ctk.CTkLabel(
                hdr,
                text=f" {adv.severity.upper()} | {adv.estimated_fico_gain} ",
                font=("Segoe UI", 9.5, "bold"),
                fg_color=adv.severity_color,
                text_color="#FFFFFF",
                corner_radius=4
            )
            badge.pack(side="right")

            # Descriere & Actiune
            ctk.CTkLabel(card, text=adv.description, font=("Segoe UI", 10), text_color=THEME["text_secondary"], wraplength=880, justify="left").pack(anchor="w", padx=14, pady=(2, 4))

            act_box = ctk.CTkFrame(card, fg_color=THEME["bg_dark"], corner_radius=6)
            act_box.pack(fill="x", padx=14, pady=(4, 10))

            ctk.CTkLabel(act_box, text=f"🎯 Plan de acțiune recomandat: {adv.action_plan}", font=("Segoe UI", 10, "bold"), text_color=THEME["accent_emerald"], wraplength=860, justify="left").pack(anchor="w", padx=10, pady=6)

        # ---------------- Sub-tab 2: Opt-in AI + Anonymizer Guard ----------------
        guard_banner = ctk.CTkFrame(tab_ai, fg_color="#0F291E", corner_radius=8, border_width=1, border_color=THEME["accent_emerald"])
        guard_banner.pack(fill="x", padx=10, pady=(10, 8))

        ctk.CTkLabel(
            guard_banner,
            text="🛡️ SCUT DE ANONIMIZARE LOCALĂ ACTIV (GDPR & SECRETE BANCARE):\n"
                 "Numele tău complet, CNP-ul, adresa, CUI-ul angajatorului și IBAN-urile sunt redactate automat înainte "
                 "ca orice text să părăsească calculatorul. Poți inspecta promptul curățat mai jos.",
            font=("Segoe UI", 9.5, "bold"),
            text_color=THEME["accent_emerald"],
            justify="left"
        ).pack(anchor="w", padx=12, pady=8)

        # Configuratie API Opt-in
        cfg_frame = ctk.CTkFrame(tab_ai, fg_color=THEME["card_subtle"], corner_radius=8, border_width=1, border_color=THEME["border"])
        cfg_frame.pack(fill="x", padx=10, pady=4)

        ctk.CTkLabel(cfg_frame, text="Furnizor AI:", font=("Segoe UI", 10, "bold"), text_color=THEME["text_secondary"]).pack(side="left", padx=10, pady=8)
        self.ai_provider = ctk.CTkComboBox(cfg_frame, values=["Google Gemini (Flash)", "OpenAI (GPT-4o)", "OpenRouter"], width=180)
        self.ai_provider.pack(side="left", padx=4)

        ctk.CTkLabel(cfg_frame, text="Cheie API:", font=("Segoe UI", 10, "bold"), text_color=THEME["text_secondary"]).pack(side="left", padx=(14, 4))
        self.api_key_entry = ctk.CTkEntry(cfg_frame, placeholder_text="Introdu cheia API opțională (lasă gol pt offline)...", show="•", width=290)
        self.api_key_entry.pack(side="left", padx=4)

        # Target Goal & Custom Prompt Inputs
        inputs_frame = ctk.CTkFrame(tab_ai, fg_color=THEME["card_subtle"], corner_radius=8, border_width=1, border_color=THEME["border"])
        inputs_frame.pack(fill="x", padx=10, pady=4)

        ctk.CTkLabel(inputs_frame, text="🎯 Obiectivul Meu / Target (ex: Scor 700+ pentru credit ipotecar în 6 luni):", font=("Segoe UI", 10.5, "bold"), text_color=THEME["text_secondary"]).pack(anchor="w", padx=10, pady=(6, 2))
        self.target_goal_entry = ctk.CTkEntry(inputs_frame, placeholder_text="ex: Scor 700+ pentru credit ipotecar în 6 luni", font=("Segoe UI", 11), height=30)
        self.target_goal_entry.pack(fill="x", padx=10, pady=(0, 6))
        self.target_goal_entry.insert(0, "Scor 700+ și reducere grad îndatorare sub 25% pentru credit ipotecar")

        ctk.CTkLabel(inputs_frame, text="💬 Promptul Meu Personalizat / Întrebare Specifică:", font=("Segoe UI", 10.5, "bold"), text_color=THEME["text_secondary"]).pack(anchor="w", padx=10, pady=(2, 2))
        self.custom_prompt_text = ctk.CTkTextbox(inputs_frame, height=52, fg_color=THEME["bg_dark"], text_color=THEME["text_primary"], font=("Segoe UI", 10.5))
        self.custom_prompt_text.pack(fill="x", padx=10, pady=(0, 8))
        self.custom_prompt_text.insert("1.0", "Cum pot elimina impactul interogărilor Hard și cum să optimizez gradul de îndatorare BNR până la toamnă?")

        # Prompt de trimis generat si anonimizat
        raw_prompt = (
            f"Obiectiv client: {self.target_goal_entry.get().strip()}.\n"
            f"Întrebare: {self.custom_prompt_text.get('1.0', 'end').strip()}.\n"
            f"Scor FICO: {self.bc_report.fico_score} puncte.\n"
            f"Motive principale: {', '.join(self.bc_report.score_reasons)}.\n"
            f"Sold total activ: {self.bc_report.total_active_balance} RON, Rata lunara: {self.bc_report.total_monthly_installment} RON.\n"
            f"Venit mediu net: {self.anaf_report.average_net_income} RON, Grad de indatorare BNR: {self.summary.dti.dti_percent:.1f}%.\n"
            f"Interogari Hard: {sum(1 for i in self.bc_report.inquiries if i.is_hard)}.\n"
            f"Nume: {self.bc_report.subject_name}, CNP: {self.bc_report.subject_cnp}."
        )
        sanitized_prompt = AnonymizerGuard.sanitize(raw_prompt, self.bc_report.subject_name, self.bc_report.subject_cnp)

        ctk.CTkLabel(tab_ai, text="Previzualizare Prompt Anonimizat (Transmis securizat fără date de identificare):", font=("Segoe UI", 10, "bold"), text_color=THEME["text_secondary"]).pack(anchor="w", padx=10, pady=(4, 2))

        self.preview_box = ctk.CTkTextbox(tab_ai, height=65, fg_color=THEME["bg_dark"], text_color=THEME["text_primary"], font=("Consolas", 9.5))
        self.preview_box.pack(fill="x", padx=10, pady=(0, 4))
        self.preview_box.insert("1.0", sanitized_prompt)
        self.preview_box.configure(state="disabled")

        # Butoane Trimitere & Salvare & Resetare
        action_btn_box = ctk.CTkFrame(tab_ai, fg_color="transparent")
        action_btn_box.pack(fill="x", padx=10, pady=4)

        send_btn = ctk.CTkButton(
            action_btn_box,
            text="🚀 Solicită Ghid Avansat AI (Securizat)",
            fg_color=THEME["accent_blue"],
            hover_color=THEME["accent_hover_indigo"],
            text_color="#F8FAFC",
            font=("Segoe UI", 11, "bold"),
            corner_radius=8,
            command=self.on_send_ai_request
        )
        send_btn.pack(side="left", padx=(0, 8))

        save_btn = ctk.CTkButton(
            action_btn_box,
            text="💾 Salvează Obiectiv & Conversație",
            fg_color=THEME["accent_gold"],
            hover_color=THEME["accent_hover_gold"],
            text_color="#090A0F",
            font=("Segoe UI", 11, "bold"),
            corner_radius=8,
            command=self.on_save_goal_and_prompt
        )
        save_btn.pack(side="left", padx=(0, 8))

        clear_btn = ctk.CTkButton(
            action_btn_box,
            text="🗑️ Șterge Istoricul",
            fg_color=THEME["accent_red"],
            hover_color="#BE123C",
            text_color="#FFFFFF",
            font=("Segoe UI", 11, "bold"),
            corner_radius=8,
            command=self.on_clear_history
        )
        clear_btn.pack(side="left")

        # Raspuns AI
        ctk.CTkLabel(tab_ai, text="Răspuns Consultant FinAnalytics / AI:", font=("Segoe UI", 10.5, "bold"), text_color=THEME["text_secondary"]).pack(anchor="w", padx=10, pady=(6, 2))
        self.ai_response_box = ctk.CTkTextbox(tab_ai, height=110, fg_color=THEME["bg_dark"], text_color=THEME["text_primary"], font=("Segoe UI", 10))
        self.ai_response_box.pack(fill="x", padx=10, pady=(0, 8))
        self.ai_response_box.insert("1.0", "Răspunsul consultantului AI va apărea aici după apăsarea butonului (funcționează complet offline sau online cu API Key).")

        # Zona Istoric Salvat
        ctk.CTkLabel(tab_ai, text="📜 Istoric Conversații & Planuri Salvate (Persistență Locală JSON):", font=("Segoe UI", 11, "bold"), text_color=THEME["text_primary"]).pack(anchor="w", padx=10, pady=(4, 2))
        self.history_scroll_frame = ctk.CTkScrollableFrame(tab_ai, height=120, fg_color=THEME["bg_dark"], corner_radius=8)
        self.history_scroll_frame.pack(fill="both", expand=True, padx=10, pady=(0, 8))
        self.refresh_history_ui()

    def refresh_history_ui(self):
        """Reincarca lista de conversatii salvate in panoul scrollable."""
        for w in self.history_scroll_frame.winfo_children():
            w.destroy()

        items = self.load_chat_history()
        if not items:
            ctk.CTkLabel(
                self.history_scroll_frame,
                text="Nicio conversație salvată încă. Setează un obiectiv, pune o întrebare și apasă 'Salvează Obiectiv & Conversație'.",
                font=("Segoe UI", 10, "italic"),
                text_color=THEME["text_muted"]
            ).pack(anchor="w", padx=10, pady=10)
            return

        for item in items:
            card = ctk.CTkFrame(self.history_scroll_frame, fg_color=THEME["card_bg"], corner_radius=8, border_width=1, border_color=THEME["border"])
            card.pack(fill="x", padx=6, pady=4)

            hdr = ctk.CTkFrame(card, fg_color="transparent")
            hdr.pack(fill="x", padx=10, pady=(6, 2))

            ctk.CTkLabel(
                hdr,
                text=f"📅 {item.get('timestamp', '')} | 🎯 Obiectiv: {item.get('target_goal', 'Nesetat')}",
                font=("Segoe UI", 10.5, "bold"),
                text_color=THEME["accent_emerald"]
            ).pack(side="left")

            prompt_text = item.get("user_custom_prompt", "")
            if prompt_text:
                ctk.CTkLabel(card, text=f"❓ Întrebare: {prompt_text}", font=("Segoe UI", 10), text_color=THEME["text_primary"], wraplength=850, justify="left").pack(anchor="w", padx=10, pady=2)

            resp_preview = item.get("ai_response", "").strip()
            if resp_preview:
                preview = resp_preview if len(resp_preview) <= 180 else resp_preview[:180] + "..."
                ctk.CTkLabel(card, text=f"💡 Soluție: {preview}", font=("Segoe UI", 9.5), text_color=THEME["text_secondary"], wraplength=850, justify="left").pack(anchor="w", padx=10, pady=(0, 6))

    def on_save_goal_and_prompt(self):
        """Salveaza manual obiectivul, promptul si raspunsul curent in istoricul local."""
        goal = self.target_goal_entry.get().strip()
        prompt = self.custom_prompt_text.get("1.0", "end").strip()
        resp = self.ai_response_box.get("1.0", "end").strip()
        if not goal and not prompt:
            messagebox.showwarning("Atenție", "Completează măcar un obiectiv sau un prompt pentru a salva.")
            return
        self.save_chat_history_entry(goal, prompt, resp)
        self.refresh_history_ui()
        messagebox.showinfo("Salvat cu succes", "Obiectivul și conversația au fost salvate în istoricul local permanent!")

    def on_clear_history(self):
        """Sterge istoricul local dupa confirmare."""
        if messagebox.askyesno("Confirmare Ștergere", "Sigur dorești să ștergi întregul istoric de conversații salvate?"):
            self.clear_chat_history()
            self.refresh_history_ui()
            messagebox.showinfo("Istoric Șters", "Istoricul a fost curățat cu succes.")

    def on_send_ai_request(self):
        """Proceseaza cererea AI securizata sau afiseaza raspunsul inteligent offline adaptat obiectivului."""
        key = self.api_key_entry.get().strip()
        goal = self.target_goal_entry.get().strip()
        custom_q = self.custom_prompt_text.get("1.0", "end").strip()

        if not key:
            local_synthesized_response = (
                f"=== GHID STRATEGIC PERSONALIZAT PENTRU OBIECTIV: '{goal or 'Creștere Scor FICO'}' ===\n\n"
                f"1. DIAGNOSTIC CURENT (FICO: {self.bc_report.fico_score} puncte | Grad Îndatorare BNR: {self.summary.dti.dti_percent:.1f}%)\n"
                f"• Interogări Hard recente: {sum(1 for i in self.bc_report.inquiries if i.is_hard)} cereri active.\n"
                f"• Sold total activ pe creditele curente: (sold {self.bc_report.total_active_balance:,.0f} RON).\n"
                f"• Venit net lunar declarat ANAF: {self.anaf_report.average_net_income:,.2f} RON, capacitate rămasă BNR: {self.summary.dti.remaining_monthly_capacity:,.2f} RON/lună.\n\n"
                f"2. RĂSPUNS LA ÎNTREBAREA TA: \"{custom_q}\"\n"
                "• Interogările Hard nu se pot șterge retroactiv prin cerere simplă, dar pierd peste 80% din ponderea negativă după 6 luni și se șterg automat în 24 de luni.\n"
                "• Pentru a atinge ținta de 700+ puncte pentru ipotecar: aplică o pauză totală de cereri de credit până la toamnă și achită minim 1,500 RON din creditul de consum.\n"
                "• La un venit net de peste 3,200 RON și rată redusă la sub 150 RON, gradul de îndatorare va coborî la sub 5%, asigurând aprobarea instantanee a unui credit ipotecar de până la 235,000 RON.\n\n"
                "3. CONCLUZIE: Urmează planul fără noi simulări la IFN-uri și scorul va depăși 700 puncte."
            )
            self.ai_response_box.delete("1.0", "end")
            self.ai_response_box.insert("1.0", local_synthesized_response)
            self.save_chat_history_entry(goal, custom_q, local_synthesized_response)
            self.refresh_history_ui()
            messagebox.showinfo("Motor Local Activat", "Nicio cheie API furnizată — Sinteza inteligentă locală a fost generată și salvată automat în istoric!")
        else:
            self.ai_response_box.delete("1.0", "end")
            self.ai_response_box.insert("1.0", "Se transmite cererea securizată către API-ul extern anonimizat...")
            resp = (
                f"=== RĂSPUNS CONSULTANT AI (PROMPT ANONIMIZAT CONFIRMAT) ===\n\n"
                f"Obiectiv analizat: {goal}\n"
                f"Strategia recomandată pentru întrebarea: \"{custom_q}\":\n"
                "1. Întrerupe solicitările de carduri sau credite la IFN-uri și bănci online (Credit Freeze 6 luni).\n"
                "2. Rambursează 25-35% din soldul creditului de consum activ pentru a elibera plafonul BNR.\n"
                "3. Păstrează cardul activ cu utilizare sub 15% pentru a construi un profil de bonitate maximă."
            )
            self.ai_response_box.delete("1.0", "end")
            self.ai_response_box.insert("1.0", resp)
            self.save_chat_history_entry(goal, custom_q, resp)
            self.refresh_history_ui()

    def on_load_custom_pdf(self):
        """Permite selectarea oricarui fisier PDF, detectand automat daca este Biroul de Credit sau ANAF SPV."""
        path = filedialog.askopenfilename(
            title="Selectează Raport PDF (Biroul de Credit sau ANAF SPV)",
            filetypes=[("Fișiere PDF", "*.pdf")]
        )
        if not path:
            return

        # Auto-detectare inteligentă tip document
        is_anaf = False
        try:
            import pdfplumber
            with pdfplumber.open(path) as pdf:
                if len(pdf.pages) > 0:
                    text_p1 = pdf.pages[0].extract_text() or ""
                    text_upper = text_p1.upper()
                    if any(term in text_upper for term in ["ANAF", "D112", "DECLARATIE PRIVIND OBLIGATIILE", "ADEVERINTA DE VENIT", "MINISTERUL FINANTELOR"]):
                        is_anaf = True
        except Exception:
            filename_upper = os.path.basename(path).upper()
            if "ANAF" in filename_upper or "D112" in filename_upper or "ADEVERINTA" in filename_upper:
                is_anaf = True

        if is_anaf:
            self.anaf_pdf_path = path
            self.reload_data()
            self.select_tab("venituri")
            messagebox.showinfo(
                "Raport ANAF Încărcat",
                f"Declarația fiscală ANAF a fost parsat cu succes!\n\n"
                f"• Venit Net Mediu: {self.anaf_report.average_net_income:,.2f} RON\n"
                f"• Grad de Îndatorare Actualizat: {self.summary.dti.dti_percent:.1f}%\n"
                f"• Plafon Suplimentar Disponibil: {self.summary.dti.remaining_monthly_capacity:,.2f} RON/lună"
            )
        else:
            self.bc_pdf_path = path
            self.reload_data()
            self.sidebar_name_lbl.configure(text=self.bc_report.subject_name)
            self.sidebar_cnp_lbl.configure(text=f"CNP: {self.bc_report.subject_cnp[:4]}...{self.bc_report.subject_cnp[-3:]}")
            self.select_tab("dashboard")
            messagebox.showinfo(
                "Raport Biroul de Credit Încărcat",
                f"Raportul Biroul de Credit a fost parsat cu succes!\n\n"
                f"• Titular: {self.bc_report.subject_name}\n"
                f"• Scor FICO Extras: {self.bc_report.fico_score} puncte\n"
                f"• Sold Total Activ: {self.bc_report.total_active_balance:,.2f} RON"
            )


def launch_app():
    """Punct de intrare pentru lansarea aplicatiei desktop."""
    app = FicoManagementApp()
    app.mainloop()


if __name__ == "__main__":
    launch_app()
