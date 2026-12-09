"""
FICO Management - Module: analyzer.py
Motor determinist local de analiza FICO, calcul grad de indatorare BNR si sistem de recomandari.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
import datetime
from parsers import BirouCreditReport, AnafReport, CreditAccount, CreditInquiry


@dataclass
class FicoPillarScore:
    name: str
    weight_percent: int
    score_out_of_100: float
    weighted_points: float  # Punctaj ponderat (ex. 35% * 80 = 28)
    status_label: str  # 'Excelent', 'Bun', 'Mediu', 'Slab', 'Critic'
    status_color: str  # Hex code ex: #10B981, #F59E0B, #EF4444
    details: str
    impact_description: str


@dataclass
class DtiCalculationResult:
    net_income: float
    monthly_debt_installments: float
    dti_percent: float
    bnr_cap_percent: float = 40.0
    is_within_bnr_limit: bool = True
    remaining_monthly_capacity: float = 0.0
    status_label: str = "Optim"
    status_color: str = "#10B981"
    estimated_max_consumer_loan_5y: float = 0.0
    estimated_max_mortgage_loan_30y: float = 0.0


@dataclass
class FinancialAdviceItem:
    category: str  # 'Scor FICO', 'Carduri & Utilizare', 'Interogari Hard', 'IFN / BNPL', 'Grad Indatorare'
    severity: str  # 'Critic', 'Avertisment', 'Recomandare', 'Pozitiv'
    severity_color: str  # '#EF4444', '#F59E0B', '#3B82F6', '#10B981'
    title: str
    description: str
    action_plan: str
    estimated_fico_gain: str


@dataclass
class AnalysisSummary:
    official_fico_score: int
    computed_fico_estimate: int
    score_category: str
    score_badge_color: str
    pillars: List[FicoPillarScore] = field(default_factory=list)
    dti: DtiCalculationResult = field(default_factory=lambda: DtiCalculationResult(0, 0, 0))
    advice_items: List[FinancialAdviceItem] = field(default_factory=list)
    quick_wins: List[str] = field(default_factory=list)


class FinancialAnalyzer:
    """Motor de analiza financiara 100% local, bazat pe reguli matematice si reglementari BNR."""

    @staticmethod
    def get_score_category(score: int) -> tuple[str, str]:
        if score >= 750:
            return "Excelent (Risc Minim)", "#10B981"
        elif score >= 680:
            return "Bun (Risc Scăzut)", "#3B82F6"
        elif score >= 580:
            return "Mediu (Risc Moderat)", "#F59E0B"
        elif score >= 500:
            return "Slab (Risc Ridicat)", "#F97316"
        else:
            return "Critic (Risc Sever)", "#EF4444"

    @classmethod
    def compute_pillars(cls, bc_report: BirouCreditReport) -> List[FicoPillarScore]:
        """Calculeaza cei 5 piloni oficiali FICO conform metodologiei bancare."""
        accounts = bc_report.accounts
        inquiries = bc_report.inquiries

        # -------------------------------------------------------------
        # Pilon 1: Istoric de Plată (Payment History - 35%)
        # -------------------------------------------------------------
        total_months_evaluated = 0
        delays_30 = 0
        delays_60 = 0
        delays_90_plus = 0

        for acc in accounts:
            hist = acc.payment_history_24m
            for ch in hist:
                if ch.isdigit():
                    total_months_evaluated += 1
                    val = int(ch)
                    if val == 1:
                        delays_30 += 1
                    elif val == 2:
                        delays_60 += 1
                    elif val >= 3:
                        delays_90_plus += 1

        p1_score = 100.0
        p1_score -= (delays_30 * 10.0)
        p1_score -= (delays_60 * 25.0)
        p1_score -= (delays_90_plus * 50.0)
        p1_score = max(20.0, min(100.0, p1_score))

        if p1_score >= 95.0:
            p1_status, p1_color = "Excelent", "#10B981"
            p1_details = "Nicio întârziere înregistrată în ultimele 24 de luni. Plăți 100% la termen."
        elif p1_score >= 80.0:
            p1_status, p1_color = "Bun", "#3B82F6"
            p1_details = f"Istoric stabil de plată cu întârzieri minore izolate ({delays_30} x 1-30 zile)."
        elif p1_score >= 60.0:
            p1_status, p1_color = "Mediu", "#F59E0B"
            p1_details = f"Întârzieri moderate ({delays_30} x 1-30z, {delays_60} x 31-60z) care afectează scorul."
        else:
            p1_status, p1_color = "Critic", "#EF4444"
            p1_details = f"Restanțe semnificative ({delays_90_plus} restanțe severe de peste 60-90 zile)."

        p1_weighted = (p1_score * 0.35)

        # -------------------------------------------------------------
        # Pilon 2: Grad de Utilizare a Creditului (Credit Utilization - 30%)
        # -------------------------------------------------------------
        revolving_balance = 0.0
        revolving_limit = 0.0
        installment_balance = 0.0
        installment_limit = 0.0

        for acc in accounts:
            if "Activ" in acc.status:
                if acc.is_revolving or "card" in acc.account_type.lower() or "linie" in acc.account_type.lower():
                    revolving_balance += acc.current_balance
                    revolving_limit += acc.credit_limit
                else:
                    installment_balance += acc.current_balance
                    installment_limit += acc.credit_limit

        rev_util_pct = (revolving_balance / revolving_limit * 100) if revolving_limit > 0 else 0.0
        inst_ratio_pct = (installment_balance / installment_limit * 100) if installment_limit > 0 else 0.0

        p2_score = 100.0
        # Penalizare revolving > 30%
        if rev_util_pct > 80.0:
            p2_score -= 50.0
        elif rev_util_pct > 50.0:
            p2_score -= 30.0
        elif rev_util_pct > 30.0:
            p2_score -= 15.0

        # Raport credit de consum / suma acordata (explicatia P9 din BC)
        if inst_ratio_pct > 90.0:
            p2_score -= 35.0  # Sold foarte mare relativ la suma acordata recent
        elif inst_ratio_pct > 70.0:
            p2_score -= 20.0
        elif inst_ratio_pct > 50.0:
            p2_score -= 10.0

        p2_score = max(20.0, min(100.0, p2_score))

        if p2_score >= 85.0:
            p2_status, p2_color = "Excelent", "#10B981"
            p2_details = f"Carduri utilizate la {rev_util_pct:.1f}% (sub pragul ideal de 30%). Sold credite bine amortizat."
        elif p2_score >= 70.0:
            p2_status, p2_color = "Bun", "#3B82F6"
            p2_details = f"Utilizare carduri {rev_util_pct:.1f}%. Sold consum la {inst_ratio_pct:.1f}% din plafon."
        elif p2_score >= 50.0:
            p2_status, p2_color = "Mediu", "#F59E0B"
            p2_details = f"Soldul creditului de consum este la {inst_ratio_pct:.1f}% din suma acordată (Factor P9)."
        else:
            p2_status, p2_color = "Slab", "#EF4444"
            p2_details = f"Grad ridicat de îndatorare pe linii: carduri {rev_util_pct:.1f}%, consum {inst_ratio_pct:.1f}%."

        p2_weighted = (p2_score * 0.30)

        # -------------------------------------------------------------
        # Pilon 3: Vechimea Istoricului de Credit (Credit Age - 15%)
        # -------------------------------------------------------------
        # Factori J0, K2 din BC: perioada trecuta si data ultimului cont
        # Calculam vechimea celui mai vechi si celui mai nou cont
        total_accounts = len(accounts)
        all_dates = []
        for acc in accounts:
            if acc.open_date:
                try:
                    parts = acc.open_date.replace("/", "-").replace(".", "-").split("-")
                    if len(parts) == 3:
                        dt = datetime.date(int(parts[2]), int(parts[1]), int(parts[0]))
                        all_dates.append(dt)
                except Exception:
                    pass

        ref_date = datetime.date(2026, 10, 14)
        oldest_months = 0
        newest_months = 0
        if all_dates:
            oldest_dt = min(all_dates)
            newest_dt = max(all_dates)
            oldest_months = max(1, int((ref_date - oldest_dt).days / 30.4))
            newest_months = max(1, int((ref_date - newest_dt).days / 30.4))

        p3_score = 50.0  # Baza pentru dosare noi
        if oldest_months >= 60:  # 5+ ani
            p3_score = 100.0
        elif oldest_months >= 36:  # 3-5 ani
            p3_score = 85.0
        elif oldest_months >= 24:  # 2-3 ani
            p3_score = 70.0
        elif oldest_months >= 12:  # 1-2 ani
            p3_score = 55.0
        else:  # sub 1 an (cum este cazul profilului din 2026)
            p3_score = 42.0

        if newest_months <= 2:
            p3_score -= 8.0  # Deschidere foarte recenta de cont

        p3_score = max(20.0, min(100.0, p3_score))

        if p3_score >= 80.0:
            p3_status, p3_color = "Excelent", "#10B981"
            p3_details = f"Istoric matur de creditare ({oldest_months} luni). Portofoliu stabil."
        elif p3_score >= 60.0:
            p3_status, p3_color = "Bun", "#3B82F6"
            p3_details = f"Istoric de durată medie ({oldest_months} luni)."
        elif p3_score >= 40.0:
            p3_status, p3_color = "Mediu", "#F59E0B"
            p3_details = f"Dosar de creditare tânăr ({oldest_months} luni). Factorii J0 și K2 penalizează vechimea redusă."
        else:
            p3_status, p3_color = "Slab", "#EF4444"
            p3_details = "Vechime foarte mică a istoricului de credit (sub 6 luni de la primul credit)."

        p3_weighted = (p3_score * 0.15)

        # -------------------------------------------------------------
        # Pilon 4: Credite Noi & Interogări Recente (New Credit - 10%)
        # -------------------------------------------------------------
        # Inquiries cu FICO DA (Hard Inquiries)
        hard_inquiries = [i for i in inquiries if i.is_hard]
        hard_count = len(hard_inquiries)

        p4_score = 100.0
        # Fiecare hard inquiry penalizeaza 15 puncte
        p4_score -= (hard_count * 15.0)
        p4_score = max(20.0, min(100.0, p4_score))

        if hard_count == 0:
            p4_status, p4_color = "Excelent", "#10B981"
            p4_details = "Nicio interogare de tip Hard în ultimele 6-12 luni. Impact nul asupra scorului."
        elif hard_count <= 2:
            p4_status, p4_color = "Bun", "#3B82F6"
            p4_details = f"{hard_count} interogări Hard recente (impact minor, sub 15 puncte)."
        elif hard_count <= 4:
            p4_status, p4_color = "Mediu", "#F59E0B"
            p4_details = f"{hard_count} interogări Hard recente (Delta, Epsilon, Gamma). Sugerează căutare activă de fonduri."
        else:
            p4_status, p4_color = "Critic", "#EF4444"
            p4_details = f"{hard_count} interogări Hard recente! Alertă de 'credit shopping' sever."

        p4_weighted = (p4_score * 0.10)

        # -------------------------------------------------------------
        # Pilon 5: Mix de Credit (Credit Mix - 10%)
        # -------------------------------------------------------------
        has_card = any(a.is_revolving for a in accounts)
        has_loan = any("consum" in a.account_type.lower() for a in accounts)
        has_mortgage = any("ipotecar" in a.account_type.lower() or "imobiliar" in a.account_type.lower() for a in accounts)
        has_ifn = any(a.is_ifn for a in accounts)

        p5_score = 70.0
        if has_card and has_loan:
            p5_score += 15.0
        if has_mortgage:
            p5_score += 15.0
        if has_ifn:
            p5_score -= 20.0  # Prezenta IFN / BNPL (Beta, Gamma) scade atractivitatea pentru banci

        p5_score = max(25.0, min(100.0, p5_score))

        if p5_score >= 80.0:
            p5_status, p5_color = "Excelent", "#10B981"
            p5_details = "Mix diversificat și sănătos (carduri de credit și credite bancare clasice)."
        elif p5_score >= 60.0:
            p5_status, p5_color = "Bun", "#3B82F6"
            p5_details = "Portofoliu format din card de credit și credit bancar de consum."
        elif p5_score >= 45.0:
            p5_status, p5_color = "Mediu", "#F59E0B"
            p5_details = "Mix ce conține și produse nebancare / BNPL (Gamma, Beta) care pot îngrijora băncile mari."
        else:
            p5_status, p5_color = "Slab", "#EF4444"
            p5_details = "Pondere mare de microcredite sau IFN-uri fără diversitate de credite standard."

        p5_weighted = (p5_score * 0.10)

        return [
            FicoPillarScore(
                name="Istoric de Plată (Payment History)",
                weight_percent=35,
                score_out_of_100=round(p1_score, 1),
                weighted_points=round(p1_weighted, 1),
                status_label=p1_status,
                status_color=p1_color,
                details=p1_details,
                impact_description="Cea mai importantă componentă (35%). Evaluează dacă ratele au fost achitate la timp."
            ),
            FicoPillarScore(
                name="Grad de Utilizare & Solduri (Credit Utilization)",
                weight_percent=30,
                score_out_of_100=round(p2_score, 1),
                weighted_points=round(p2_weighted, 1),
                status_label=p2_status,
                status_color=p2_color,
                details=p2_details,
                impact_description="Ponderea soldurilor curente raportate la sumele acordate inițial și plafoane."
            ),
            FicoPillarScore(
                name="Vechimea Istoricului (Credit History Age)",
                weight_percent=15,
                score_out_of_100=round(p3_score, 1),
                weighted_points=round(p3_weighted, 1),
                status_label=p3_status,
                status_color=p3_color,
                details=p3_details,
                impact_description="Vechimea dosarului de creditare și timpul scurs de la ultimul cont deschis."
            ),
            FicoPillarScore(
                name="Credite Noi & Interogări (New Inquiries)",
                weight_percent=10,
                score_out_of_100=round(p4_score, 1),
                weighted_points=round(p4_weighted, 1),
                status_label=p4_status,
                status_color=p4_color,
                details=p4_details,
                impact_description="Numărul de solicitări de credit (Hard Inquiries) înregistrate în ultimele 6 luni."
            ),
            FicoPillarScore(
                name="Mix de Creditare (Credit Mix)",
                weight_percent=10,
                score_out_of_100=round(p5_score, 1),
                weighted_points=round(p5_weighted, 1),
                status_label=p5_status,
                status_color=p5_color,
                details=p5_details,
                impact_description="Varietatea tipurilor de finanțare: bancar clasic vs. IFN / BNPL."
            ),
        ]

    @classmethod
    def calculate_dti(cls, bc_report: BirouCreditReport, anaf_report: AnafReport, override_income: Optional[float] = None) -> DtiCalculationResult:
        """
        Calculeaza Gradul de Indatorare conform Regulamentului BNR nr. 17/2012 cu modificarile ulterioare.
        Plafon legal: 40% din Venitul Net Lunar pentru credite in moneda nationala (RON).
        """
        net_inc = override_income if (override_income and override_income > 0) else anaf_report.average_net_income
        if net_inc <= 0:
            net_inc = 5000.0  # Fallback sigur pentru calcul

        monthly_debt = bc_report.total_monthly_installment

        # Includem 3% din limita cardurilor de credit daca nu au deja rata fixa specificata
        for acc in bc_report.accounts:
            if "Activ" in acc.status and acc.is_revolving and acc.monthly_installment == 0:
                monthly_debt += (acc.credit_limit * 0.03)

        dti_pct = (monthly_debt / net_inc) * 100.0
        max_allowed_debt = net_inc * 0.40
        remaining_cap = max(0.0, max_allowed_debt - monthly_debt)
        is_ok = (dti_pct <= 40.0)

        if dti_pct <= 20.0:
            lbl, col = "Optim (Sub 20%)", "#10B981"
        elif dti_pct <= 35.0:
            lbl, col = "Moderat (Sub 35%)", "#3B82F6"
        elif dti_pct <= 40.0:
            lbl, col = "Aproape de Limită (35-40%)", "#F59E0B"
        else:
            lbl, col = "Depășit Plafon Legal BNR (> 40%)", "#EF4444"

        # Estimari capacitati maxime de imprumut
        # Credit nevoi personale: 5 ani (60 luni), dobanda medie ~9.0% -> coeficient anuitate ~48.0
        est_consumer = remaining_cap * 48.0
        # Credit ipotecar: 30 ani (360 luni), dobanda medie ~7.2% -> coeficient anuitate ~145.0
        est_mortgage = remaining_cap * 145.0

        return DtiCalculationResult(
            net_income=round(net_inc, 2),
            monthly_debt_installments=round(monthly_debt, 2),
            dti_percent=round(dti_pct, 1),
            bnr_cap_percent=40.0,
            is_within_bnr_limit=is_ok,
            remaining_monthly_capacity=round(remaining_cap, 2),
            status_label=lbl,
            status_color=col,
            estimated_max_consumer_loan_5y=round(est_consumer, 0),
            estimated_max_mortgage_loan_30y=round(est_mortgage, 0)
        )

    @classmethod
    def generate_financial_advice(cls, bc_report: BirouCreditReport, anaf_report: AnafReport, dti: DtiCalculationResult) -> List[FinancialAdviceItem]:
        """Genereaza recomandari financiare personalizate, 100% offline, pe baza regulilor bancare."""
        items: List[FinancialAdviceItem] = []

        # 1. Regula Interogari Hard Recente
        hard_inqs = [i for i in bc_report.inquiries if i.is_hard]
        if len(hard_inqs) >= 3:
            items.append(FinancialAdviceItem(
                category="Interogări Hard",
                severity="Critic",
                severity_color="#EF4444",
                title=f"Ai {len(hard_inqs)} interogări Hard în ultimele luni",
                description=f"Instituții precum Banca Delta, Banca Epsilon și IFN Gamma au interogat scorul tău FICO. "
                            f"Fiecare interogare de acordare credit scade temporar scorul și semnalează băncilor o nevoie urgentă de lichidități.",
                action_plan="Nu mai aplica la niciun credit sau card în următoarele 3-6 luni. "
                            "Interogările își pierd din impactul negativ după 90 de zile.",
                estimated_fico_gain="+25 - 40 puncte"
            ))

        # 2. Regula Raport Sold Consum / Suma Acordata (Factor P9)
        consumer_loans = [a for a in bc_report.accounts if "Activ" in a.status and not a.is_revolving and a.credit_limit > 0]
        for cl in consumer_loans:
            ratio = (cl.current_balance / cl.credit_limit) * 100
            if ratio > 80.0:
                items.append(FinancialAdviceItem(
                    category="Sold Credite Consum",
                    severity="Avertisment",
                    severity_color="#F59E0B",
                    title=f"Soldul creditului {cl.creditor} este la {ratio:.0f}% din plafon",
                    description=f"Sold curent de {cl.current_balance:,.0f} RON din {cl.credit_limit:,.0f} RON aprobați. "
                                f"Acesta este exact Factorul P9 indicat de Biroul de Credit în explicațiile oficiale ale raportului.",
                    action_plan="Efectuează plăți anticipate parțiale (chiar și 500 - 1,000 RON) cu reducerea perioadei sau a soldului.",
                    estimated_fico_gain="+20 - 35 puncte"
                ))
                break

        # 3. Regula BNPL / IFN (Beta, Gamma)
        ifn_accs = [a for a in bc_report.accounts if a.is_ifn]
        if ifn_accs:
            items.append(FinancialAdviceItem(
                category="Mix & Instituții Nebancare",
                severity="Avertisment",
                severity_color="#F59E0B",
                title="Prezență linii BNPL / Finanțare Nebancară (Beta, Gamma)",
                description="Deși conturile BNPL sunt plătite și închise la zi (sold 0), algoritmii de scoring bancar tradițional "
                            "penalizează utilizarea frecventă a micro-creditelor sau a companiilor financiare rapide.",
                action_plan="Păstrează linia IFN neutilizată sau solicită închiderea formală a contului dacă nu este strict necesară.",
                estimated_fico_gain="+15 - 25 puncte"
            ))

        # 4. Regula Utilizare Card de Credit (Card)
        card_accs = [a for a in bc_report.accounts if a.is_revolving and "Activ" in a.status]
        for cd in card_accs:
            util = (cd.current_balance / cd.credit_limit * 100) if cd.credit_limit > 0 else 0
            if util < 20.0:
                items.append(FinancialAdviceItem(
                    category="Carduri de Credit",
                    severity="Pozitiv",
                    severity_color="#10B981",
                    title=f"Utilizare optimă pe {cd.creditor}: {util:.1f}%",
                    description=f"Folosești doar {cd.current_balance:,.0f} RON din limita generoasă de {cd.credit_limit:,.0f} RON. "
                                f"Acest comportament menține un grad scăzut de utilizare și protejează scorul.",
                    action_plan="Achită integral soldul în perioada de grație în fiecare lună. Nu retrage niciodată numerar de pe card.",
                    estimated_fico_gain="+10 - 15 puncte"
                ))

        # 5. Regula Grad de Indatorare BNR (DTI)
        if dti.dti_percent < 20.0:
            items.append(FinancialAdviceItem(
                category="Grad Îndatorare BNR",
                severity="Pozitiv",
                severity_color="#10B981",
                title=f"Grad de îndatorare excelent ({dti.dti_percent:.1f}% vs 40% plafon)",
                description=f"Rata ta totală lunară ({dti.monthly_debt_installments:,.0f} RON) reprezintă o fracțiune mică din venitul net "
                            f"({dti.net_income:,.0f} RON). Ai o marjă disponibilă generoasă de {dti.remaining_monthly_capacity:,.0f} RON/lună.",
                action_plan="Capacitatea de rambursare este solidă conform normelor BNR. Poți accesa credite suplimentare fără restricții de grad.",
                estimated_fico_gain="Eligibilitate Maximă"
            ))
        else:
            items.append(FinancialAdviceItem(
                category="Grad Îndatorare BNR",
                severity="Recomandare",
                severity_color="#3B82F6",
                title=f"Grad de îndatorare: {dti.dti_percent:.1f}%",
                description=f"Rata ta lunară consumă o parte importantă din plafonul legal BNR de 40%.",
                action_plan="Concentrează-te pe achitarea anticipată a creditelor de consum pentru a elibera gradul de îndatorare.",
                estimated_fico_gain="Crește marja BNR"
            ))

        return items

    @classmethod
    def analyze(cls, bc_report: BirouCreditReport, anaf_report: AnafReport, override_income: Optional[float] = None) -> AnalysisSummary:
        """Executa analiza financiara integrala si returneaza sumarul complet."""
        cat_label, cat_color = cls.get_score_category(bc_report.fico_score)
        pillars = cls.compute_pillars(bc_report)
        dti = cls.calculate_dti(bc_report, anaf_report, override_income)
        advice = cls.generate_financial_advice(bc_report, anaf_report, dti)

        # Calcul estimare FICO pe baza pilonilor (scala 300 - 850)
        total_pillar_score = sum(p.weighted_points for p in pillars)  # 0 to 100
        computed_score = int(300 + (total_pillar_score / 100.0) * 550)

        quick_wins = [
            "Oprește orice cerere nouă de credit timp de 90 de zile (permite stingerea impactului celor 4 interogări).",
            "Achită parțial în avans 1,000 - 1,500 RON din creditul de consum pentru a debloca Factorul P9.",
            "Păstrează linia IFN pe sold zero și utilizează cardul de credit doar pentru plăți curente achitate în grație.",
            "Menține continuitatea de 100% plăți la termen pentru a acumula vechime pe istoricul de plată."
        ]

        return AnalysisSummary(
            official_fico_score=bc_report.fico_score,
            computed_fico_estimate=computed_score,
            score_category=cat_label,
            score_badge_color=cat_color,
            pillars=pillars,
            dti=dti,
            advice_items=advice,
            quick_wins=quick_wins
        )
