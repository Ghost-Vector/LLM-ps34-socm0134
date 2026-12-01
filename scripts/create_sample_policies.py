"""
Creates the sample HR policy PDFs used by the Company Policy Assistant.

The company "Nimbus Technologies Pvt. Ltd." is fictional. All numbers are
sample values written for this mini project.

Run:  python scripts/create_sample_policies.py
"""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

OUT_DIR = Path(__file__).resolve().parent.parent / "policies"
COMPANY = "Nimbus Technologies Pvt. Ltd."

styles = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=styles["Title"], fontSize=18, spaceAfter=4)
SUB = ParagraphStyle("SUB", parent=styles["Normal"], fontSize=9,
                     textColor=colors.grey, alignment=1, spaceAfter=12)
H2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=12.5,
                    spaceBefore=10, spaceAfter=4,
                    textColor=colors.HexColor("#1f3b6f"))
BODY = ParagraphStyle("BODY", parent=styles["Normal"], fontSize=10.5,
                      leading=14.5, spaceAfter=5)


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(2 * cm, 1.2 * cm, f"{COMPANY} - {doc.title}")
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Page {doc.page}")
    canvas.restoreState()


def table(rows, widths):
    t = Table(rows, colWidths=widths)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dfe7f3")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9.5),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def build(filename, title, code, sections):
    """sections: list of (heading, [paragraph strings | ('table', rows, widths) | 'PAGEBREAK'])"""
    OUT_DIR.mkdir(exist_ok=True)
    doc = SimpleDocTemplate(str(OUT_DIR / filename), pagesize=A4,
                            leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=2 * cm, bottomMargin=2 * cm,
                            title=title, author=COMPANY)
    story = [Paragraph(title, H1),
             Paragraph(f"{COMPANY} &nbsp;|&nbsp; Policy code: {code} &nbsp;|&nbsp; "
                       f"Effective from 1 April 2026 &nbsp;|&nbsp; Owner: Human Resources", SUB)]
    for heading, items in sections:
        if heading == "PAGEBREAK":
            story.append(PageBreak())
            continue
        story.append(Paragraph(heading, H2))
        for item in items:
            if isinstance(item, tuple) and item[0] == "table":
                story.append(table(item[1], item[2]))
                story.append(Spacer(1, 6))
            else:
                story.append(Paragraph(item, BODY))
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print("created", OUT_DIR / filename)


# --------------------------------------------------------------------------
# 1. Leave Policy
# --------------------------------------------------------------------------
LEAVE = [
    ("1. Purpose and Scope", [
        "This policy explains the types of leave available to employees of Nimbus Technologies, "
        "how leave is earned, and how to apply for it. It applies to all full-time employees in India. "
        "Interns and contract staff follow the leave terms written in their offer letters.",
        "The leave year runs from 1 January to 31 December. All leave must be applied for and approved "
        "through the HRMS portal (hrms.nimbustech.example).",
    ]),
    ("2. Leave Entitlement Summary", [
        ("table", [
            ["Leave type", "Days per year", "Key rule"],
            ["Casual Leave (CL)", "12 days", "Max 3 days at a time; lapses on 31 Dec"],
            ["Sick Leave (SL)", "10 days", "Medical certificate if more than 2 consecutive days"],
            ["Earned Leave (EL)", "18 days", "Accrues 1.5 days per month; carry forward up to 30 days"],
            ["Public Holidays", "10 + 2 optional", "Holiday list published every December"],
            ["Maternity Leave", "26 weeks", "For the first two children"],
            ["Paternity Leave", "10 working days", "Within 3 months of the child's birth"],
            ["Bereavement Leave", "5 days", "Death of an immediate family member"],
            ["Marriage Leave", "5 days", "Once during employment"],
        ], [4.2 * cm, 3.3 * cm, 9.5 * cm]),
    ]),
    ("3. Casual Leave", [
        "Every employee gets 12 days of Casual Leave per calendar year, credited at 1 day per month. "
        "Casual Leave can be taken for a maximum of 3 consecutive days. Unused Casual Leave lapses on "
        "31 December and cannot be carried forward or encashed.",
        "Casual Leave should be applied for at least 1 working day in advance, except in emergencies, "
        "when the employee must inform their reporting manager by 10:00 AM on the same day.",
    ]),
    ("4. Sick Leave", [
        "Employees are entitled to 10 days of Sick Leave per year. If Sick Leave is taken for more than "
        "2 consecutive days, a medical certificate from a registered doctor must be uploaded on HRMS "
        "within 3 days of returning to work. Unused Sick Leave can be carried forward up to a maximum "
        "balance of 20 days but cannot be encashed.",
    ]),
    ("PAGEBREAK", []),
    ("5. Earned Leave (Privilege Leave)", [
        "Earned Leave accrues at 1.5 days for every completed month of service, giving 18 days per year. "
        "Earned Leave must be applied for at least 7 days in advance for leave of 3 days or more.",
        "Unused Earned Leave can be carried forward to the next year up to a maximum balance of 30 days. "
        "Any balance above 30 days lapses on 31 December. At the time of resignation or retirement, up to "
        "15 days of Earned Leave can be encashed at the basic salary rate.",
    ]),
    ("6. Leave During Probation", [
        "Employees on probation (the first 6 months of service) can take only Casual Leave and Sick Leave. "
        "Earned Leave accrues during probation but can be used only after confirmation.",
    ]),
    ("7. Maternity, Paternity and Adoption Leave", [
        "Female employees are entitled to 26 weeks of paid maternity leave for the first two children and "
        "12 weeks for the third child onwards, as per the Maternity Benefit Act. An employee adopting a "
        "child below 3 months of age gets 12 weeks of adoption leave.",
        "Male employees get 10 working days of paid paternity leave, to be taken within 3 months of the "
        "child's birth or adoption. Paternity leave can be split into a maximum of two parts.",
    ]),
    ("8. Bereavement and Marriage Leave", [
        "Employees get 5 days of paid bereavement leave on the death of an immediate family member "
        "(spouse, child, parent, sibling or parent-in-law). Employees also get 5 days of paid marriage leave "
        "once during their employment, to be applied for at least 15 days in advance.",
    ]),
    ("9. Leave Without Pay (LWP)", [
        "If an employee has no leave balance, leave may be granted as Leave Without Pay with the approval of "
        "the reporting manager and HR. LWP of more than 30 days in a year requires approval from the "
        "Head of HR. Absence without approval for 3 or more consecutive days is treated as unauthorised "
        "absence and may lead to disciplinary action.",
    ]),
    ("10. Contact", [
        "For any questions about this policy, contact the HR helpdesk at hr.helpdesk@nimbustech.example "
        "or extension 2210.",
    ]),
]

# --------------------------------------------------------------------------
# 2. Travel Policy
# --------------------------------------------------------------------------
TRAVEL = [
    ("1. Purpose and Scope", [
        "This policy covers official domestic and international business travel by employees of Nimbus "
        "Technologies. It defines travel approvals, the class of travel, hotel limits, daily allowance and "
        "how travel expenses are settled. Travel for training, client visits and conferences is covered.",
    ]),
    ("2. Travel Approval", [
        "All domestic travel must be approved by the reporting manager on the Travel Request form in HRMS "
        "before booking. International travel needs approval from the Department Head and the Chief "
        "Financial Officer (CFO) at least 21 days before the travel date.",
        "Flights must be booked through the company Travel Desk (traveldesk@nimbustech.example) at least "
        "10 days in advance. Bookings made later than this need a written reason from the manager.",
    ]),
    ("3. Class of Travel by Employee Band", [
        ("table", [
            ["Band", "Air travel", "Train travel", "Hotel (Tier-1 city)"],
            ["Band A (Associates)", "Economy (if journey > 500 km)", "3rd AC", "Up to Rs 4,500/night"],
            ["Band B (Senior Associates)", "Economy", "2nd AC", "Up to Rs 6,000/night"],
            ["Band C (Managers)", "Economy", "1st AC", "Up to Rs 8,000/night"],
            ["Band D (Directors)", "Business class", "1st AC", "Up to Rs 12,000/night"],
        ], [4.2 * cm, 4.6 * cm, 2.6 * cm, 5.6 * cm]),
        "Tier-1 cities are Mumbai, Delhi NCR, Bengaluru, Chennai, Hyderabad, Kolkata and Pune. Hotel limits "
        "for Tier-2 cities are 70% and for Tier-3 cities are 50% of the Tier-1 limit.",
    ]),
    ("PAGEBREAK", []),
    ("4. Daily Allowance (Per Diem)", [
        "A daily allowance is paid to cover meals and small expenses during travel. Bills are not required "
        "for the daily allowance.",
        ("table", [
            ["Type of travel", "Daily allowance"],
            ["Domestic - Tier-1 city", "Rs 1,200 per day"],
            ["Domestic - Tier-2 / Tier-3 city", "Rs 800 per day"],
            ["International travel", "USD 60 per day"],
            ["Day trip (return same day)", "50% of the daily allowance"],
        ], [8 * cm, 9 * cm]),
    ]),
    ("5. Local Conveyance", [
        "For local travel during business trips or client visits, employees may use app-based cabs or "
        "auto-rickshaws. Mileage for using a personal vehicle is reimbursed at Rs 12 per km for a car and "
        "Rs 6 per km for a two-wheeler. Airport transfers by cab are fully reimbursed with receipts.",
    ]),
    ("6. Travel Advance", [
        "Employees may request a travel advance of up to 75% of the estimated trip cost through HRMS. "
        "The advance must be settled by submitting the travel expense report within 10 days of returning "
        "from the trip. Unsettled advances are recovered from the next month's salary.",
    ]),
    ("7. International Travel", [
        "The company pays for the visa fee, travel insurance and a forex card for approved international "
        "trips. Employees must carry the company travel insurance certificate at all times. Any extension of "
        "the trip for personal reasons must be approved in advance and the extra cost is paid by the employee.",
    ]),
    ("8. Cancellations and Non-reimbursable Items", [
        "Cancellation charges are paid by the company only if the trip is cancelled for business reasons. "
        "Upgrades, extra baggage for personal items, mini-bar charges, laundry for trips shorter than "
        "4 nights and traffic fines are not reimbursed.",
    ]),
    ("9. Contact", [
        "For travel bookings contact the Travel Desk at traveldesk@nimbustech.example or extension 2305.",
    ]),
]

# --------------------------------------------------------------------------
# 3. Reimbursement Policy
# --------------------------------------------------------------------------
REIMB = [
    ("1. Purpose and Scope", [
        "This policy explains which business expenses are reimbursed by Nimbus Technologies, the limits for "
        "each type of expense, and how to file a claim. It applies to all full-time employees.",
    ]),
    ("2. How to Submit a Claim", [
        "Claims must be submitted on the Expense Portal within 30 days of the expense date, with scanned "
        "copies of the original bills. Claims submitted after 30 days are not accepted, except with written "
        "approval from the Finance Controller.",
        "Claims approved by the reporting manager on or before the 20th of a month are paid with that "
        "month's salary. Claims approved after the 20th are paid in the next payroll cycle.",
        "If an original bill is lost, the employee may submit a self-declaration form for amounts up to "
        "Rs 500 per claim, for a maximum of 3 such claims per quarter.",
    ]),
    ("3. Reimbursement Limits", [
        ("table", [
            ["Expense type", "Limit", "Conditions"],
            ["Mobile and internet", "Rs 1,500 per month", "Bill in employee's name"],
            ["Late-night meal", "Rs 400 per day", "Working at office after 9:00 PM"],
            ["Late-night cab", "Actual fare", "Leaving office after 10:00 PM"],
            ["OPD medical expenses", "Rs 15,000 per year", "Doctor's prescription and bills"],
            ["Certification / courses", "Rs 50,000 per year", "Manager pre-approval; 1-year service bond"],
            ["Books and online learning", "Rs 5,000 per year", "Related to the employee's role"],
            ["Client entertainment", "As approved", "Pre-approval if above Rs 5,000"],
        ], [4.5 * cm, 4 * cm, 8.5 * cm]),
    ]),
    ("PAGEBREAK", []),
    ("4. Learning and Certification", [
        "The company reimburses the fee for job-related certifications and courses up to Rs 50,000 per year. "
        "The course must be approved by the manager before enrolment. The employee must pass the "
        "certification exam and submit the certificate. An employee who leaves within 1 year of the "
        "reimbursement must repay the full amount.",
    ]),
    ("5. Medical Reimbursement", [
        "Outpatient (OPD) medical expenses for the employee, spouse and children are reimbursed up to "
        "Rs 15,000 per financial year. Hospitalisation is covered separately under the Group Health Insurance "
        "policy with a cover of Rs 5,00,000 per family.",
    ]),
    ("6. Relocation Expenses", [
        "Employees transferred to another city by the company, or new joiners relocating on the company's "
        "request, get relocation support of up to Rs 75,000. This covers transport of household goods, travel "
        "for the family and up to 7 days of hotel stay in the new city.",
    ]),
    ("7. Client Entertainment", [
        "Expenses for meals or events with clients must be pre-approved by the Department Head if the amount "
        "is above Rs 5,000. The claim must mention the client's name and the business purpose.",
    ]),
    ("8. Items Not Reimbursed", [
        "The following are never reimbursed: alcohol, tobacco, personal entertainment, traffic or parking "
        "fines, gifts to colleagues, spa and gym charges, and late payment charges on personal bills.",
    ]),
    ("9. Contact", [
        "For claim status, contact the Finance team at finance.claims@nimbustech.example or extension 2402.",
    ]),
]

# --------------------------------------------------------------------------
# 4. Work From Home Policy
# --------------------------------------------------------------------------
WFH = [
    ("1. Purpose", [
        "Nimbus Technologies follows a hybrid working model. This policy explains who can work from home "
        "(WFH), how many days are allowed, the support the company provides and the rules employees must "
        "follow while working remotely.",
    ]),
    ("2. Eligibility and Number of Days", [
        "Confirmed employees can work from home up to 2 days per week, on days agreed with their reporting "
        "manager. Employees on probation must work from the office for the first 3 months. Additional WFH days "
        "for medical or family reasons can be approved by the Department Head for up to 4 weeks at a time.",
    ]),
    ("3. Working Hours", [
        "Core working hours are 11:00 AM to 4:00 PM IST. Employees must be available on Microsoft Teams and "
        "on phone during core hours and must record attendance on HRMS by 10:30 AM on WFH days.",
    ]),
    ("4. Equipment and Allowance", [
        "The company provides a laptop, headset and keyboard. Each employee also receives a one-time home "
        "office allowance of Rs 10,000 for a chair, desk or monitor, which can be claimed within 6 months of "
        "joining. Internet charges are covered under the Rs 1,500 monthly mobile and internet limit in the "
        "Reimbursement Policy.",
    ]),
    ("5. Information Security", [
        "Employees must connect through the company VPN, lock their screen when away and must not use public "
        "Wi-Fi for client work. Company data must never be stored on personal devices. Security incidents "
        "must be reported to it.security@nimbustech.example within 2 hours.",
    ]),
    ("6. Contact", [
        "For WFH approvals contact your reporting manager. For policy questions contact "
        "hr.helpdesk@nimbustech.example.",
    ]),
]

if __name__ == "__main__":
    build("Leave_Policy.pdf", "Leave Policy", "HR-LV-01", LEAVE)
    build("Travel_Policy.pdf", "Business Travel Policy", "HR-TR-02", TRAVEL)
    build("Reimbursement_Policy.pdf", "Expense Reimbursement Policy", "FIN-RB-03", REIMB)
    build("Work_From_Home_Policy.pdf", "Work From Home Policy", "HR-WFH-04", WFH)
