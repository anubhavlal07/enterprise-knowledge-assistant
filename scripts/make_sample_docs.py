"""Generate the bundled sample documents in ``sample_docs/``.

These small synthetic PDFs let the system (and the evaluation harness) run
out-of-the-box and mirror the examples in the assignment. Regenerate with:

    pip install reportlab        # only needed to regenerate
    python -m scripts.make_sample_docs

The generated PDFs are committed, so reportlab is NOT a runtime dependency.
"""
from __future__ import annotations

from pathlib import Path

from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

OUT = Path(__file__).resolve().parent.parent / "sample_docs"
_STYLES = getSampleStyleSheet()
_H, _B = _STYLES["Heading1"], _STYLES["BodyText"]


def _build(filename: str, pages: list[tuple[str, list[str]]]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    story: list = []
    for i, (title, paras) in enumerate(pages):
        story.append(Paragraph(title, _H))
        story.append(Spacer(1, 12))
        for p in paras:
            story.append(Paragraph(p, _B))
            story.append(Spacer(1, 8))
        if i < len(pages) - 1:
            story.append(PageBreak())
    SimpleDocTemplate(str(OUT / filename), pagesize=LETTER).build(story)
    print(f"wrote {filename} ({len(pages)} pages)")


def main() -> None:
    _build("HR_Policy.pdf", [
        ("HR Policy — Overview", [
            "This document describes the human resources policies for all employees.",
            "It covers working hours, code of conduct, and general expectations.",
        ]),
        ("Working Hours and Remote Work", [
            "Standard working hours are 9:00 AM to 6:00 PM, Monday to Friday.",
            "Employees may work remotely up to two days per week with manager approval.",
        ]),
        ("Leave Policy", [
            "Employees are eligible for 24 paid leaves annually.",
            "Unused leaves may be carried over up to a maximum of 10 days into the next year.",
            "Sick leave of up to 12 days per year is provided separately from paid leave.",
            "Maternity leave is 26 weeks and paternity leave is 4 weeks.",
        ]),
    ])

    _build("Customer_Policy.pdf", [
        ("Customer Policy — Introduction", [
            "This policy governs customer purchases, refunds, and support.",
        ]),
        ("Refund Policy", [
            "Refunds are allowed within 30 days of purchase.",
            "To request a refund, customers must contact support with their order ID.",
            "Refunds are processed to the original payment method within 7 business days.",
        ]),
        ("Support and Warranty", [
            "Standard support is available Monday to Friday, 9 AM to 5 PM.",
            "All hardware products carry a one-year limited warranty.",
        ]),
    ])

    _build('HR_Policy_2023_Archived.pdf', [('Archived HR Policy 2023 - Status', ['This 2023 edition of the Veltrane Instruments (a fictional company) HR policy is archived and superseded by the current HR Policy.', 'It is kept for audit reference only and must not be used for current leave or remote work decisions.']), ('Archived 2023 Leave Entitlements', ['Under the 2023 edition, employees were eligible for 18 paid leaves annually.', 'Unused leaves could be carried over up to a maximum of 5 days.', 'Maternity leave was 20 weeks and paternity leave was 2 weeks.']), ('Archived 2023 Working Arrangements', ['Under the 2023 edition, standard working hours were 9:30 AM to 6:30 PM.', 'Remote work was limited to one day per week with director approval.'])])
    _build('Germany_Addendum.pdf', [('Germany Addendum - Scope', ['This addendum applies only to employees of the Berlin office of Veltrane Instruments (a fictional company).', 'Where it differs from the global HR Policy, the addendum takes precedence for Berlin employees.']), ('Berlin Time Off', ['Berlin employees receive 30 days of paid annual leave.', 'A medical certificate is required from the fourth consecutive day of sickness absence.']), ('Berlin Remote Work and Probation', ['Berlin employees may work from home up to three days per week by written agreement with their team lead.', 'The probation period for new Berlin hires is six months.'])])
    _build('Contractor_Handbook.pdf', [('Contractor Handbook - Engagement', ['Independent contractors engaged by Veltrane Instruments (a fictional company) are not employees.', 'Either side may end an engagement with 14 calendar days of written notice.']), ('Contractor Billing', ['Contractors submit invoices monthly, no later than the fifth business day of the following month.', 'Approved invoices are paid on net 45 day terms.']), ('Contractor Access and Conduct', ['Contractors may work from any location within their contracted country.', 'Contractor system accounts expire automatically every 90 days unless the sponsoring manager renews them.'])])
    _build('Travel_Expense_Policy.pdf', [('Travel Booking', ['Veltrane Instruments (a fictional company) employees book trips through the travel desk at least 14 days before departure.', 'Economy class is required for flights shorter than six hours; premium economy is permitted for longer flights.']), ('Meals and Lodging', ['The meal allowance is 60 US dollars per day for domestic travel and 85 US dollars per day for international travel.', 'Hotel costs are capped at 180 US dollars per night unless a director approves a higher rate.']), ('Expense Claims', ['Expense claims must be submitted within 30 days of the trip ending, with itemised receipts for any amount above 25 US dollars.', 'Approved claims are reimbursed with the next monthly payroll.'])])
    _build('IT_Security_Policy.pdf', [('Accounts and Passwords', ['Passwords at Veltrane Instruments (a fictional company) must be at least 14 characters long.', 'Multi-factor authentication is mandatory for email, VPN and source control.', 'Accounts lock for 30 minutes after five failed sign-in attempts.']), ('Devices and Remote Access', ['Company laptops must use full disk encryption and lock the screen after 10 minutes of inactivity.', 'Personal devices may access email only if enrolled in device management.']), ('Incident Reporting', ['Suspected security incidents, including lost devices, must be reported to the security desk within one hour of discovery.', 'Do not power off a device that is suspected of being compromised.'])])
    _build('Data_Retention_Policy.pdf', [('Retention of Business Records', ['Veltrane Instruments (a fictional company) keeps financial records and invoices for seven years.', 'Signed customer contracts are kept for six years after the contract ends.']), ('Retention of Personal Data', ['Unsuccessful job applications are deleted after 12 months.', 'Customer support tickets are deleted 24 months after closure.', 'Closed customer account data is erased within 90 days of a verified deletion request.']), ('Retention of System Logs', ['Security audit logs are retained for 18 months.', 'Application debug logs are retained for 30 days.'])])
    _build('Employee_Benefits.pdf', [('Health Cover', ['Veltrane Instruments (a fictional company) provides medical insurance to employees from their first day.', 'Dependants may be added, with the company paying 70 percent of the dependant premium.']), ('Learning and Wellbeing', ['Each employee has an annual learning budget of 1,200 US dollars for courses, books and conferences.', 'A wellness allowance of 40 US dollars per month may be used for gym or fitness memberships.']), ('Family Support', ['Adoptive parents receive 16 weeks of paid adoption leave.', 'Employees returning from maternity leave may work reduced hours at full pay for the first four weeks.'])])
    _build('Software_Subscription_Terms.pdf', [('Subscription Plans', ['These terms cover cloud software subscriptions sold by Veltrane Instruments (a fictional company). Hardware purchases are covered by the Customer Policy.', 'Subscriptions renew automatically unless cancelled at least 30 days before the renewal date.']), ('Subscription Refunds', ['Annual subscriptions may be refunded in full within 14 days of the initial purchase.', 'Monthly subscriptions are not refundable.', 'Approved subscription refunds are returned within 10 business days.']), ('Service Availability', ['The hosted service targets 99.9 percent monthly uptime.', 'If uptime falls below the target, affected customers receive a service credit of 10 percent of the monthly fee.'])])
    _build('Enterprise_Support_SLA.pdf', [('Enterprise Support Coverage', ['Customers on the Enterprise tier of Veltrane Instruments (a fictional company) receive support 24 hours a day, seven days a week.', 'Each Enterprise customer is assigned a named technical account manager.']), ('Enterprise Response Targets', ['Priority 1 outages receive a first response within one hour.', 'Priority 2 issues receive a first response within four business hours.', 'Priority 3 requests receive a first response within two business days.'])])
    _build('Extended_Care_Plan.pdf', [('Extended Care Plan', ['The Extended Care Plan is an optional purchase that lengthens hardware coverage from Veltrane Instruments (a fictional company) to three years in total.', 'It must be bought within 60 days of the hardware purchase.']), ('Extended Care Exclusions', ['The plan does not cover accidental damage, liquid damage or consumable parts such as batteries.', 'Claims require the original proof of purchase and the device serial number.'])])


if __name__ == "__main__":
    main()
