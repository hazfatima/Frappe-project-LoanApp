import frappe
from frappe.utils import today
def make_entry(loan, account, debit=0, credit=0, entry_type="", remarks=""):
    """Create one row in Loan Ledger Entry (one side of a debit/credit pair)."""
    frappe.get_doc({
        "doctype": "Loan Ledger Entry",
        "posting_date": today(),
        "loan": loan,
        "account": account,
        "debit": debit,
        "credit": credit,
        "entry_type": entry_type,
        "remarks": remarks,
    }).insert(ignore_permissions=True)