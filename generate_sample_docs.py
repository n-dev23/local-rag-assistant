import os
from fpdf import FPDF

os.makedirs("sample_docs", exist_ok=True)

pages_content = [
    {
        "title": "NexusCorp Employee Handbook - Section 1: Remote Work & Hours",
        "body": (
            "1.1 Hybrid Work Policy\n"
            "All full-time engineering and product staff are eligible for up to 3 days "
            "of remote work per week. Core collaboration hours are 10:00 AM to 3:00 PM CET, "
            "during which employees must remain reachable on Slack.\n\n"
            "1.2 Home Office Equipment Stipend\n"
            "NexusCorp provides a one-time reimbursement of up to $1,200 USD for new hires "
            "to purchase ergonomic chairs, external monitors, or standing desks. Receipts must "
            "be submitted through the internal finance portal within 60 days of the start date."
        ),
    },
    {
        "title": "NexusCorp Employee Handbook - Section 2: IT Security & AI Usage",
        "body": (
            "2.1 Data Classification & Cloud AI\n"
            "Uploading proprietary source code, customer databases, or unreleased financial "
            "reports to public cloud LLM services is strictly prohibited. Developers must use "
            "locally hosted models or approved private enterprise endpoints.\n\n"
            "2.2 Password & Hardware Standards\n"
            "All company laptops must have full-disk encryption enabled (BitLocker or FileVault). "
            "Hardware security keys (YubiKey) are mandatory for accessing production servers "
            "and AWS administrative consoles."
        ),
    },
    {
        "title": "NexusCorp Employee Handbook - Section 3: Time Off & Travel",
        "body": (
            "3.1 Annual Paid Leave\n"
            "Employees receive 28 days of paid annual leave per calendar year, in addition to "
            "national public holidays. Up to 5 unused leave days may be carried over into Q1 "
            "of the following year.\n\n"
            "3.2 Conference & Training Budget\n"
            "Each team member is allocated an annual learning budget of $1,500 USD for technical "
            "conferences, certifications, or specialized workshops approved by their team lead."
        ),
    },
]

pdf = FPDF()
pdf.set_auto_page_break(auto=True, margin=15)

for page in pages_content:
    pdf.add_page()
    pdf.set_font("Helvetica", style="B", size=14)
    pdf.cell(0, 10, text=page["title"], new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_font("Helvetica", size=11)
    pdf.multi_cell(0, 7, text=page["body"])

output_path = os.path.join("sample_docs", "nexuscorp_handbook.pdf")
pdf.output(output_path)
print(f"Sample handbook generated at '{output_path}'.")