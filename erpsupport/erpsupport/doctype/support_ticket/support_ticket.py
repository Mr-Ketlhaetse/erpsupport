import frappe
from frappe.model.document import Document
from frappe.utils import now, get_fullname, add_days, getdate
from frappe import _
import json

def has_user_role(role):
    """Safely check if current user has a specific role"""
    try:
        return frappe.session.user and frappe.user and frappe.user.has_role(role)
    except (AttributeError, TypeError):
        return False

class SupportTicket(Document):
    def before_insert(self):
        """Set default values when creating a new ticket"""
        self.created_on = now()
        if not self.raised_by:
            self.raised_by = frappe.session.user
        
        # New tickets are always Open
        self.status = "Open"
        
        # Add initial ticket creation update
        self.append('ticket_updates', {
            'update_datetime': now(),
            'updated_by': frappe.session.user,
            'update_type': 'Ticket Created',
            'comments': f'Support ticket created by {get_fullname(frappe.session.user)}'
        })

    def validate(self):
        """Validate the document before saving"""
        self.validate_permissions()
        self.validate_resolution()
        self.validate_status_change()
        self.validate_assignment()

    def validate_permissions(self):
        """Validate user permissions for different actions"""
        # Skip validation if no user context (during background operations)
        if not frappe.session.user or not frappe.user:
            return
            
        # Only ticket owner or support staff can modify tickets
        if not self.is_new():
            if (self.raised_by != frappe.session.user and 
                not (has_user_role("Support Agent") or 
                     has_user_role("Support Manager") or
                     has_user_role("System Manager"))):
                frappe.throw(_("You can only modify your own tickets"))

    def validate_resolution(self):
        """Ensure resolution fields are only filled when appropriate"""
        # Skip validation if no user context (during background operations)
        if not frappe.session.user or not frappe.user:
            return
            
        # Only support staff can add resolutions
        if self.resolution and not (has_user_role("Support Agent") or 
                                  has_user_role("Support Manager") or
                                  has_user_role("System Manager")):
            frappe.throw(_("Only support staff can add ticket resolutions"))
        
        # Resolution section validation
        if self.status not in ["Resolved", "Closed"] and self.resolution:
            frappe.throw(_("Resolution can only be provided when ticket is Resolved or Closed"))
        
        if self.status == "Resolved" and not self.resolution:
            frappe.throw(_("Resolution is required when marking ticket as Resolved"))

    def validate_status_change(self):
        """Validate status changes based on user role and current status"""
        if self.is_new():
            return
            
        old_doc = self.get_doc_before_save()
        if not old_doc:
            return
        
        # Define allowed status transitions
        allowed_transitions = {
            "Open": ["Assigned", "In Progress", "Closed"],
            "Assigned": ["In Progress", "Open", "Closed"],
            "In Progress": ["Pending", "Resolved", "Assigned", "Closed"],
            "Pending": ["In Progress", "Resolved", "Closed"],
            "Resolved": ["Closed", "In Progress"],  # Allow reopening if needed
            "Closed": ["In Progress"]  # Allow reopening closed tickets
        }
        
        # Check if status change is allowed
        if (old_doc.status != self.status and 
            self.status not in allowed_transitions.get(old_doc.status, [])):
            frappe.throw(_(f"Cannot change status from {old_doc.status} to {self.status}"))
        
        # Only support staff can change certain statuses
        restricted_statuses = ["Assigned", "Resolved", "Closed"]
        if (old_doc.status != self.status and 
            self.status in restricted_statuses and
            frappe.session.user and frappe.user and
            not (has_user_role("Support Agent") or 
                 has_user_role("Support Manager") or
                 has_user_role("System Manager"))):
            frappe.throw(_(f"You don't have permission to change status to {self.status}"))

    def validate_assignment(self):
        """Validate ticket assignment"""
        # Only support managers can assign tickets
        if not self.is_new():
            old_doc = self.get_doc_before_save()
            if old_doc:
                assignment_changed = (
                    old_doc.assigned_to_user != self.assigned_to_user or
                    old_doc.assigned_to_group != self.assigned_to_group
                )
                
                if (assignment_changed and 
                    frappe.session.user and frappe.user and
                    not (has_user_role("Support Manager") or
                         has_user_role("System Manager"))):
                    frappe.throw(_("Only Support Managers can assign tickets"))
        
        # Validate assigned user is part of assigned group
        if self.assigned_to_user and self.assigned_to_group:
            group_members = frappe.get_all("Work Group Member",
                filters={"parent": self.assigned_to_group, "user": self.assigned_to_user},
                limit=1)
            
            if not group_members:
                frappe.throw(_(f"User {self.assigned_to_user} is not a member of group {self.assigned_to_group}"))

    def before_save(self):
        """Process changes before saving"""
        self.handle_resolution()
        self.handle_assignment()
        self.track_changes()

    def handle_resolution(self):
        """Handle resolution workflow"""
        if self.status == "Resolved":
            if not self.resolved_on:
                self.resolved_on = now()
            if not self.resolved_by and frappe.session.user:
                self.resolved_by = frappe.session.user
        elif self.status != "Resolved":
            # Clear resolution fields if status changed away from resolved
            if self.get_doc_before_save() and self.get_doc_before_save().status == "Resolved":
                self.resolved_on = None
                self.resolved_by = None

    def handle_assignment(self):
        """Handle assignment workflow"""
        if not self.is_new():
            old_doc = self.get_doc_before_save()
            if old_doc:
                # If ticket was just assigned, change status to Assigned
                if (not old_doc.assigned_to_user and self.assigned_to_user) or \
                   (not old_doc.assigned_to_group and self.assigned_to_group):
                    if self.status == "Open":
                        self.status = "Assigned"

    def track_changes(self):
        """Track changes and add to ticket updates"""
        if self.is_new():
            return

        old_doc = self.get_doc_before_save()
        if not old_doc:
            return

        changes = []
        
        # Track status changes
        if old_doc.status != self.status:
            changes.append({
                'update_type': 'Status Change',
                'comments': f'Status changed from {old_doc.status} to {self.status}'
            })

        # Track assignment changes
        if old_doc.assigned_to_user != self.assigned_to_user:
            old_user = get_fullname(old_doc.assigned_to_user) if old_doc.assigned_to_user else 'Unassigned'
            new_user = get_fullname(self.assigned_to_user) if self.assigned_to_user else 'Unassigned'
            changes.append({
                'update_type': 'Assignment',
                'comments': f'Assigned user changed from {old_user} to {new_user}'
            })

        if old_doc.assigned_to_group != self.assigned_to_group:
            old_group = old_doc.assigned_to_group or 'Unassigned'
            new_group = self.assigned_to_group or 'Unassigned'
            changes.append({
                'update_type': 'Assignment',
                'comments': f'Assigned group changed from {old_group} to {new_group}'
            })

        # Track priority changes
        if old_doc.priority != self.priority:
            changes.append({
                'update_type': 'Priority Change',
                'comments': f'Priority changed from {old_doc.priority} to {self.priority}'
            })

        # Track resolution
        if not old_doc.resolution and self.resolution:
            changes.append({
                'update_type': 'Resolution',
                'comments': 'Ticket resolution added'
            })

        # Add changes to ticket updates
        for change in changes:
            self.append('ticket_updates', {
                'update_datetime': now(),
                'updated_by': frappe.session.user,
                'update_type': change['update_type'],
                'comments': change['comments']
            })

    def on_update(self):
        """Actions to perform after saving"""
        self.send_notifications()

    def send_notifications(self):
        """Send email notifications based on ticket changes"""
        # Check if email is configured before attempting to send notifications
        if not self._is_email_configured():
            frappe.log_error("No outgoing email account configured. Skipping email notifications.", "Email Configuration")
            return
            
        try:
            if self.is_new():
                self.send_new_ticket_notification()
            else:
                old_doc = self.get_doc_before_save()
                if old_doc:
                    # Check for assignment changes
                    if (old_doc.assigned_to_user != self.assigned_to_user or 
                        old_doc.assigned_to_group != self.assigned_to_group):
                        self.send_assignment_notification()
                    
                    # Check for status changes
                    if old_doc.status != self.status:
                        self.send_status_change_notification()
                    
                    # Check for resolution
                    if not old_doc.resolution and self.resolution:
                        self.send_resolution_notification()
        except Exception as e:
            # Log error but don't fail the ticket save operation
            frappe.log_error(f"Error sending notification for ticket {self.name}: {str(e)}", "Email Notification Error")

    def _is_email_configured(self):
        """Check if outgoing email is properly configured"""
        try:
            # Check if there's at least one enabled email account
            email_accounts = frappe.get_all('Email Account', 
                filters={'enable_outgoing': 1, 'disabled': 0}, 
                limit=1)
            return len(email_accounts) > 0
        except Exception:
            return False

    def send_new_ticket_notification(self):
        """Send notification when new ticket is created"""
        try:
            # Get support managers
            support_managers = frappe.get_all('Has Role',
                filters={'role': 'Support Manager', 'parenttype': 'User'},
                fields=['parent as user'])
            
            recipients = []
            for manager in support_managers:
                user_email = frappe.get_value('User', manager.user, 'email')
                if user_email and frappe.get_value('User', manager.user, 'enabled'):
                    recipients.append(user_email)
            
            if recipients:
                frappe.sendmail(
                    recipients=recipients,
                    subject=f'New Support Ticket: {self.title}',
                    message=self.get_notification_message('new_ticket'),
                    header=f'New Support Ticket #{self.name}'
                )
        except Exception as e:
            # Log error but don't fail the ticket operation
            frappe.log_error(f"Error sending new ticket notification: {str(e)}", "Email Notification Error")

    def send_assignment_notification(self):
        """Send notification when ticket is assigned"""
        try:
            recipients = []
            
            # Add assigned user
            if self.assigned_to_user:
                user_email = frappe.get_value('User', self.assigned_to_user, 'email')
                if user_email and frappe.get_value('User', self.assigned_to_user, 'enabled'):
                    recipients.append(user_email)
            
            # Add group members
            if self.assigned_to_group:
                group_members = frappe.get_all('Work Group Member',
                    filters={'parent': self.assigned_to_group},
                    fields=['user'])
                
                for member in group_members:
                    user_email = frappe.get_value('User', member.user, 'email')
                    if user_email and user_email not in recipients and frappe.get_value('User', member.user, 'enabled'):
                        recipients.append(user_email)
            
            # Send notifications
            if recipients:
                frappe.sendmail(
                    recipients=recipients,
                    subject=f'Ticket Assigned: {self.title}',
                    message=self.get_notification_message('assignment'),
                    header=f'Support Ticket Assigned #{self.name}'
                )
                
        except Exception as e:
            # Log error but don't fail the ticket operation
            frappe.log_error(f"Error sending assignment notification: {str(e)}", "Email Notification Error")

    def send_status_change_notification(self):
        """Send notification when ticket status changes"""
        try:
            # Notify the person who raised the ticket
            if self.raised_by:
                user_email = frappe.get_value('User', self.raised_by, 'email')
                if user_email and frappe.get_value('User', self.raised_by, 'enabled'):
                    frappe.sendmail(
                        recipients=[user_email],
                        subject=f'Ticket Status Update: {self.title}',
                        message=self.get_notification_message('status_change'),
                        header=f'Support Ticket Update #{self.name}'
                    )
        except Exception as e:
            # Log error but don't fail the ticket operation
            frappe.log_error(f"Error sending status change notification: {str(e)}", "Email Notification Error")

    def send_resolution_notification(self):
        """Send notification when ticket is resolved"""
        try:
            if self.raised_by:
                user_email = frappe.get_value('User', self.raised_by, 'email')
                if user_email and frappe.get_value('User', self.raised_by, 'enabled'):
                    frappe.sendmail(
                        recipients=[user_email],
                        subject=f'Ticket Resolved: {self.title}',
                        message=self.get_notification_message('resolution'),
                        header=f'Support Ticket Resolved #{self.name}'
                    )
        except Exception as e:
            # Log error but don't fail the ticket operation
            frappe.log_error(f"Error sending resolution notification: {str(e)}", "Email Notification Error")

    def get_notification_message(self, notification_type):
        """Generate notification message based on type"""
        base_message = f"""
        <div style="padding: 20px; font-family: Arial, sans-serif;">
            <h3>Support Ticket #{self.name}</h3>
            <p><strong>Title:</strong> {self.title}</p>
            <p><strong>Priority:</strong> {self.priority}</p>
            <p><strong>Status:</strong> {self.status}</p>
            <p><strong>Raised By:</strong> {get_fullname(self.raised_by)}</p>
        """
        
        if notification_type == 'new_ticket':
            base_message += f"""
            <p><strong>Description:</strong></p>
            <div style="background-color: #f5f5f5; padding: 10px; margin: 10px 0;">
                {self.description}
            </div>
            <p>Please log in to the system to review and assign this ticket.</p>
            """
        
        elif notification_type == 'assignment':
            base_message += f"""
            <p><strong>Assigned To Group:</strong> {self.assigned_to_group or 'Not assigned'}</p>
            <p><strong>Assigned To User:</strong> {get_fullname(self.assigned_to_user) if self.assigned_to_user else 'Not assigned'}</p>
            {f'<p><strong>Assignment Notes:</strong> {self.assignment_notes}</p>' if self.assignment_notes else ''}
            <p>Please log in to the system to view the full ticket details and begin working on it.</p>
            """
        
        elif notification_type == 'status_change':
            base_message += f"""
            <p>Your support ticket status has been updated to: <strong>{self.status}</strong></p>
            <p>You can view the full ticket details and updates by logging into the system.</p>
            """
        
        elif notification_type == 'resolution':
            base_message += f"""
            <p>Your support ticket has been resolved.</p>
            <div style="background-color: #d4edda; padding: 10px; margin: 10px 0; border-left: 4px solid #28a745;">
                <strong>Resolution:</strong><br>
                {self.resolution}
            </div>
            <p><strong>Resolved By:</strong> {get_fullname(self.resolved_by)}</p>
            <p><strong>Resolved On:</strong> {self.resolved_on}</p>
            """
        
        base_message += """
            <p>Best regards,<br>Support Team</p>
        </div>
        """
        
        return base_message

    def add_comment(self, comment, update_type="Comment"):
        """Add a comment to the ticket"""
        self.append('ticket_updates', {
            'update_datetime': now(),
            'updated_by': frappe.session.user,
            'update_type': update_type,
            'comments': comment
        })
        self.save()
        return self

    def resolve_ticket(self, resolution):
        """Resolve the ticket"""
        if not (has_user_role("Support Agent") or 
                has_user_role("Support Manager") or
                has_user_role("System Manager")):
            frappe.throw(_("You don't have permission to resolve tickets"))
        
        self.status = 'Resolved'
        self.resolution = resolution
        self.resolved_on = now()
        self.resolved_by = frappe.session.user
        self.save()
        return self

    def reopen_ticket(self, reason=None):
        """Reopen a resolved or closed ticket"""
        if not (has_user_role("Support Agent") or 
                has_user_role("Support Manager") or
                has_user_role("System Manager")):
            frappe.throw(_("You don't have permission to reopen tickets"))
        
        if self.status not in ["Resolved", "Closed"]:
            frappe.throw(_("Only resolved or closed tickets can be reopened"))
        
        self.status = "In Progress"
        if reason:
            self.add_comment(f"Ticket reopened: {reason}", "Ticket Reopened")
        else:
            self.add_comment("Ticket reopened", "Ticket Reopened")
        
        return self

    def get_time_elapsed(self):
        """Get time elapsed since ticket creation"""
        from frappe.utils import time_diff_in_hours
        if self.created_on:
            return time_diff_in_hours(now(), self.created_on)
        return 0

    def get_resolution_time(self):
        """Get time taken to resolve the ticket"""
        from frappe.utils import time_diff_in_hours
        if self.resolved_on and self.created_on:
            return time_diff_in_hours(self.resolved_on, self.created_on)
        return None

# API Methods

@frappe.whitelist()
def assign_ticket(ticket_name, assigned_to_group=None, assigned_to_user=None, notes=None):
    """API method to assign ticket"""
    if not (has_user_role("Support Manager") or has_user_role("System Manager")):
        frappe.throw(_("You don't have permission to assign tickets"))
    
    ticket = frappe.get_doc('Support Ticket', ticket_name)
    
    if assigned_to_group:
        ticket.assigned_to_group = assigned_to_group
    if assigned_to_user:
        ticket.assigned_to_user = assigned_to_user
    if notes:
        ticket.assignment_notes = notes
    
    ticket.save()
    
    return {'status': 'success', 'message': 'Ticket assigned successfully'}

@frappe.whitelist()
def add_ticket_comment(ticket_name, comment):
    """API method to add comment to ticket"""
    ticket = frappe.get_doc('Support Ticket', ticket_name)
    
    # Check permissions
    if (ticket.raised_by != frappe.session.user and 
        not (has_user_role("Support Agent") or 
             has_user_role("Support Manager") or
             has_user_role("System Manager"))):
        frappe.throw(_("You don't have permission to comment on this ticket"))
    
    ticket.add_comment(comment)
    return {'status': 'success', 'message': 'Comment added successfully'}

@frappe.whitelist()
def get_group_members(group_name):
    """Get members of a work group"""
    members = frappe.get_all('Work Group Member',
        filters={'parent': group_name},
        fields=['user', 'role_in_group', 'can_assign_tickets'])
    
    # Get full names
    for member in members:
        member['full_name'] = get_fullname(member['user'])
    
    return members

@frappe.whitelist()
def get_my_tickets():
    """Get tickets assigned to current user"""
    return frappe.get_all('Support Ticket',
        filters={
            'assigned_to_user': frappe.session.user,
            'status': ['not in', ['Closed']]
        },
        fields=['name', 'title', 'priority', 'status', 'created_on', 'raised_by'],
        order_by='creation desc')

@frappe.whitelist()
def get_ticket_statistics():
    """Get ticket statistics for dashboard based on user permissions"""
    stats = {}
    
    # Get base filters for user permissions
    user_filter = get_user_ticket_filters()
    
    # Total tickets (that user can see)
    stats['total_tickets'] = frappe.db.count("Support Ticket", user_filter)
    
    # Open tickets (that user can see)
    open_filter = user_filter.copy()
    open_filter.update({"status": ["in", ["Open", "Assigned", "In Progress", "Pending"]]})
    stats['open_tickets'] = frappe.db.count("Support Ticket", open_filter)
    
    # My tickets
    if has_user_role("Support Agent") or has_user_role("Support Manager"):
        my_filter = user_filter.copy()
        my_filter.update({
            "assigned_to_user": frappe.session.user, 
            "status": ["!=", "Closed"]
        })
        stats['my_tickets'] = frappe.db.count("Support Ticket", my_filter)
    else:
        my_filter = user_filter.copy()
        my_filter.update({"raised_by": frappe.session.user})
        stats['my_tickets'] = frappe.db.count("Support Ticket", my_filter)
    
    # Resolved today (that user can see)
    resolved_filter = user_filter.copy()
    resolved_filter.update({
        "status": "Resolved",
        "resolved_on": [">=", getdate()]
    })
    stats['resolved_today'] = frappe.db.count("Support Ticket", resolved_filter)
    
    # High priority tickets (that user can see)
    priority_filter = user_filter.copy()
    priority_filter.update({
        "priority": ["in", ["High", "Critical"]],
        "status": ["!=", "Closed"]
    })
    stats['high_priority'] = frappe.db.count("Support Ticket", priority_filter)
    
    return stats

def get_user_ticket_filters():
    """Get filters for tickets that current user can access"""
    user = frappe.session.user
    
    # System Manager and Support Manager can see all tickets
    if has_user_role("System Manager") or has_user_role("Support Manager"):
        return {}
    
    # Support Agent can see tickets assigned to them or their groups
    if has_user_role("Support Agent"):
        # Get user's work groups
        user_groups = frappe.get_all('Work Group Member',
            filters={'user': user},
            fields=['parent'])
        
        group_names = [group.parent for group in user_groups]
        
        # Build the filter using OR conditions
        ticket_names = set()
        
        # Get tickets assigned to user
        assigned_tickets = frappe.get_all('Support Ticket',
            filters={'assigned_to_user': user},
            fields=['name'])
        ticket_names.update([t.name for t in assigned_tickets])
        
        # Get tickets assigned to user's groups
        if group_names:
            group_tickets = frappe.get_all('Support Ticket',
                filters={'assigned_to_group': ['in', group_names]},
                fields=['name'])
            ticket_names.update([t.name for t in group_tickets])
        
        # Get tickets raised by user
        raised_tickets = frappe.get_all('Support Ticket',
            filters={'raised_by': user},
            fields=['name'])
        ticket_names.update([t.name for t in raised_tickets])
        
        if ticket_names:
            return {"name": ["in", list(ticket_names)]}
        else:
            return {"name": "impossible_ticket_name_12345"}
    
    # Support User can only see their own tickets
    if has_user_role("Support User"):
        return {"raised_by": user}
    
    # Default: no access (return impossible filter)
    return {"name": "impossible_ticket_name_12345"}
    
    return stats

@frappe.whitelist()
def close_ticket(ticket_name, closure_notes=None):
    """Close a resolved ticket"""
    if not (has_user_role("Support Agent") or 
            has_user_role("Support Manager") or
            has_user_role("System Manager")):
        frappe.throw(_("You don't have permission to close tickets"))
    
    ticket = frappe.get_doc('Support Ticket', ticket_name)
    
    if ticket.status != "Resolved":
        frappe.throw(_("Only resolved tickets can be closed"))
    
    ticket.status = "Closed"
    if closure_notes:
        ticket.add_comment(closure_notes, "Ticket Closed")
    
    ticket.save()
    return {'status': 'success', 'message': 'Ticket closed successfully'}

# Permission Query Methods
def get_permission_query_conditions(user):
    """Return query conditions for Support Ticket based on user role"""
    if not user:
        user = frappe.session.user
    
    # System Manager and Support Manager can see all tickets
    if has_user_role("System Manager") or has_user_role("Support Manager"):
        return ""
    
    # Support Agent can see tickets assigned to them or their groups
    if has_user_role("Support Agent"):
        # Get user's work groups
        user_groups = frappe.get_all('Work Group Member',
            filters={'user': user},
            fields=['parent'])
        
        group_names = [f"'{group.parent}'" for group in user_groups]
        group_condition = f"assigned_to_group in ({','.join(group_names)})" if group_names else "1=0"
        
        return f"""(
            assigned_to_user = '{user}' OR 
            {group_condition} OR 
            raised_by = '{user}'
        )"""
    
    # Support User can only see their own tickets
    if has_user_role("Support User"):
        return f"raised_by = '{user}'"
    
    # Default: no access for other roles
    return "1=0"

def has_permission(doc, user):
    """Check if user has permission to access specific Support Ticket"""
    if not user:
        user = frappe.session.user
    
    # System Manager and Support Manager have full access
    if has_user_role("System Manager") or has_user_role("Support Manager"):
        return True
    
    # Support Agent can access tickets assigned to them or their groups
    if has_user_role("Support Agent"):
        # Check if assigned to user
        if doc.assigned_to_user == user:
            return True
        
        # Check if assigned to user's group
        if doc.assigned_to_group:
            user_groups = frappe.get_all('Work Group Member',
                filters={'user': user, 'parent': doc.assigned_to_group},
                limit=1)
            if user_groups:
                return True
        
        # Check if user raised the ticket
        if doc.raised_by == user:
            return True
        
        return False
    
    # Support User can only access their own tickets
    if has_user_role("Support User"):
        return doc.raised_by == user
    
    # Default: no access
    return False