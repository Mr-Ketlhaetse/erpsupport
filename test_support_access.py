#!/usr/bin/env python3

import os
import sys

# Add the Frappe path
sys.path.insert(0, '/home/daniel/frappe-bench/apps/frappe')

import frappe

def test_support_ticket_access():
    """Test script to check Support Ticket access for different users"""
    print("Testing Support Ticket access...")
    
    # Initialize Frappe
    frappe.init('apjakal.com')
    frappe.connect()
    
    try:
        # Check if roles exist
        support_user_exists = frappe.db.exists("Role", "Support User")
        support_agent_exists = frappe.db.exists("Role", "Support Agent") 
        support_manager_exists = frappe.db.exists("Role", "Support Manager")
        
        print(f"Support User role exists: {support_user_exists}")
        print(f"Support Agent role exists: {support_agent_exists}")
        print(f"Support Manager role exists: {support_manager_exists}")
        
        # Check DocType permissions
        support_ticket_perms = frappe.get_doc("DocType", "Support Ticket").permissions
        print(f"\nSupport Ticket permissions:")
        for perm in support_ticket_perms:
            print(f"  Role: {perm.role}, Read: {perm.read}, Write: {perm.write}, Create: {perm.create}")
        
        # Check users
        users = frappe.get_all("User", 
            filters={"enabled": 1, "name": ["not in", ["Guest", "Administrator"]]},
            fields=["name", "email", "full_name"])
        
        print(f"\nActive Users:")
        for user in users:
            print(f"  {user.name} ({user.email}) - {user.full_name}")
            
            # Check user roles
            user_roles = frappe.get_all("Has Role",
                filters={"parent": user.name, "parenttype": "User"},
                fields=["role"])
            roles = [r.role for r in user_roles]
            print(f"    Roles: {', '.join(roles)}")
            
        print("\nTest completed successfully!")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
    
    finally:
        frappe.destroy()

if __name__ == "__main__":
    test_support_ticket_access()
