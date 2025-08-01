import frappe
from frappe import _

def after_install():
    """Create necessary roles and permissions after app installation"""
    create_support_roles()
    set_user_permissions()
    frappe.db.commit()

def create_support_roles():
    """Create support-related roles"""
    roles = [
        {
            "role_name": "Support User",
            "desk_access": 1,
            "description": "Can create and view own support tickets"
        },
        {
            "role_name": "Support Agent", 
            "desk_access": 1,
            "description": "Can handle assigned support tickets"
        },
        {
            "role_name": "Support Manager",
            "desk_access": 1, 
            "description": "Can manage all support tickets and assignments"
        }
    ]
    
    for role_data in roles:
        if not frappe.db.exists("Role", role_data["role_name"]):
            role_doc = frappe.get_doc({
                "doctype": "Role",
                "role_name": role_data["role_name"],
                "desk_access": role_data["desk_access"],
                "description": role_data["description"]
            })
            role_doc.insert(ignore_permissions=True)
            print(f"Created role: {role_data['role_name']}")
        else:
            print(f"Role already exists: {role_data['role_name']}")

def set_user_permissions():
    """Set default permissions for users"""
    # Add any default user role assignments here if needed
    pass

def create_default_work_group():
    """Create a default work group for testing"""
    if not frappe.db.exists("Work Group", "General Support"):
        work_group = frappe.get_doc({
            "doctype": "Work Group",
            "group_name": "General Support",
            "description": "Default work group for general support tickets"
        })
        work_group.insert(ignore_permissions=True)
        print("Created default work group: General Support")
