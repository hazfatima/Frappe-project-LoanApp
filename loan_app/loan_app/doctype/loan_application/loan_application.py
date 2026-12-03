import frappe
from frappe.model.document import Document
from loan_app.utils import make_entry


class LoanApplication(Document):
    def validate(self):
        # runs every time the form is saved
        self.calculate_emi()

    def calculate_emi(self):
        principal = self.loan_amount or 0
        months = self.tenure_months or 0
        monthly_rate = (self.interest_rate or 0) / 12 / 100

        if principal <= 0 or months <= 0:
            frappe.throw("Loan Amount and Tenure must be greater than zero")

        if monthly_rate == 0:
            emi = principal / months
        else:
            # EMI formula: P * r * (1+r)^n / ((1+r)^n - 1)
            growth = (1 + monthly_rate) ** months
            emi = principal * monthly_rate * growth / (growth - 1)

        self.monthly_emi = round(emi, 2)
        self.total_payable = round(emi * months, 2)
        self.total_interest = round(self.total_payable - principal, 2)

    def on_update(self):
        # after save: if Disbursed, write debit/credit entries once
        already_done = frappe.db.exists(
            "Loan Ledger Entry",
            {"loan": self.name, "entry_type": "Disbursement"},
        )
        if self.status == "Disbursed" and not already_done:
            make_entry(
                self.name, "Loan Receivable",
                debit=self.loan_amount,
                entry_type="Disbursement",
                remarks="Bank gave money to customer",
            )
            make_entry(
                self.name, "Cash",
                credit=self.loan_amount,
                entry_type="Disbursement",
                remarks="Cash went out of the bank",
            )