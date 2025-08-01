import frappe
from frappe.model.document import Document

class WorkGroup(Document):
    def validate(self):
        self.validate_members()

    def validate_members(self):
        """Validate group members"""
        seen_users = set()
        for member in self.members:
            if member.user in seen_users:
                frappe.throw(f"User {member.user} is already added to this group")
            seen_users.add(member.user)

    def get_active_members(self):
        """Get list of active members"""
        return [member.user for member in self.members if self.is_active]

@frappe.whitelist()
def get_user_groups(user=None):
    """Get groups that a user belongs to"""
    if not user:
        user = frappe.session.user
    
    groups = frappe.db.sql("""
        SELECT wg.name, wg.group_name, wgm.role_in_group, wgm.can_assign_tickets
        FROM `tabWork Group` wg
        JOIN `tabWork Group Member` wgm ON wg.name = wgm.parent
        WHERE wgm.user = %s AND wg.is_active = 1
    """, user, as_dict=True)
    
    return groups