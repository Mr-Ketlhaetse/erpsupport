from frappe import _

def get_data():
    return [
        {
            "module_name": "Erpsupport",
            "color": "blue", 
            "icon": "octicon octicon-issue-opened",
            "type": "module",
            "label": _("Support"),
            "restrict_to_domain": "Support",
            "hidden": 0
        }
    ]