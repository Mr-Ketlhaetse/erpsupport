import frappe
from frappe import _

def get_context(context):
	"""Set context for the web form"""
	# Ensure user is logged in for proper raised_by assignment
	if frappe.session.user == "Guest":
		frappe.local.flags.redirect_location = "/login"
		raise frappe.Redirect

def has_web_form_permission(doc, ptype, user, verbose=False):
	"""Check permissions for web form submission"""
	# Allow all logged-in users to submit tickets
	if user and user != "Guest":
		return True
	return False

def on_payment_authorized(payment_status):
	"""Handle any post-submission logic if needed"""
	pass
