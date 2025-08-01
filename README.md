# ERPSupport

A comprehensive support ticket management system built for Frappe Framework and ERPNext.

## Overview

ERPSupport is a custom Frappe application that provides a robust support ticket management system with role-based access control, work group management, and email notifications. The application is designed to handle customer support workflows efficiently while maintaining strict security and data privacy standards.

## Features

### 🎫 Support Ticket Management
- **Ticket Creation**: Create support tickets with detailed information including title, description, priority, and category
- **Status Tracking**: Track ticket progress through Open, In Progress, Resolved, and Closed statuses
- **Priority Management**: Assign priorities (Low, Medium, High, Critical) to tickets
- **Category Organization**: Organize tickets by categories (Technical, Billing, General, etc.)

### 👥 Role-Based Access Control
- **Support User**: Can create tickets and view only their own tickets
- **Support Agent**: Can view assigned tickets and their own tickets, update ticket status
- **Support Manager**: Full access to all tickets and management functions

### 🏢 Work Group Management
- **Team Organization**: Create work groups to organize support agents
- **Ticket Assignment**: Assign tickets to specific work groups for specialized handling
- **Member Management**: Add and manage work group members with role-based permissions

### 📧 Email Notifications
- **Automatic Notifications**: Send email notifications for new tickets, assignments, and status updates
- **Template System**: Customizable email templates for different notification types
- **Graceful Failure**: Email failures don't break core functionality

### 🔒 Security Features
- **Row-Level Security**: Users can only access tickets they're authorized to see
- **Permission Query Conditions**: Database-level access control
- **Safe User Context Handling**: Robust error handling for background operations
- **Data Privacy**: Strict access controls ensure users only see appropriate data

### 🌐 Web Form Integration
- **Public Ticket Submission**: Web form for customers to submit support tickets
- **Guest Access**: Allow non-registered users to submit tickets
- **Automated Processing**: Tickets automatically assigned to appropriate work groups

## Installation

### Prerequisites
- Frappe Framework v16.0.0 or higher
- ERPNext v16.0.0 or higher (optional but recommended)

### Installation Steps

You can install this app using the [bench](https://github.com/frappe/bench) CLI:

```bash
# Get the app
cd $PATH_TO_YOUR_BENCH
bench get-app $URL_OF_THIS_REPO --branch develop

# Install on your site
bench --site your-site.local install-app erpsupport

# Run migrations
bench --site your-site.local migrate

# Clear cache
bench clear-cache
```

## Configuration

### Initial Setup

1. **Create User Roles**: The app automatically creates the following roles:
   - Support User
   - Support Agent
   - Support Manager

2. **Assign Roles to Users**: Go to User management and assign appropriate roles

3. **Create Work Groups**: Set up work groups for organizing your support team

4. **Configure Email Settings**: Set up SMTP settings for email notifications

### Email Configuration

The app includes email templates for:
- New ticket notifications
- Ticket assignment notifications
- Ticket status updates

Email notifications can be enabled/disabled in System Settings.

## Usage

### For Support Users (Customers)

1. **Creating a Ticket**:
   - Navigate to Support Ticket in the desk
   - Click "New" to create a ticket
   - Fill in title, description, priority, and category
   - Save the ticket

2. **Tracking Tickets**:
   - View your tickets in the Support Ticket list
   - Check status and updates
   - Add comments through Ticket Updates

### For Support Agents

1. **Managing Assigned Tickets**:
   - View tickets assigned to your work group
   - Update ticket status as you work on them
   - Add internal notes and customer communications

2. **Ticket Updates**:
   - Add updates to track progress
   - Change ticket status
   - Communicate with customers

### For Support Managers

1. **Team Management**:
   - Create and manage work groups
   - Assign agents to work groups
   - Monitor team performance

2. **Ticket Oversight**:
   - View all tickets across the organization
   - Reassign tickets between groups
   - Generate reports and analytics

## Security Model

### Permission Matrix

| Role | Create Tickets | View Own Tickets | View Assigned Tickets | View All Tickets | Manage Work Groups |
|------|----------------|------------------|----------------------|------------------|-------------------|
| Support User | ✅ | ✅ | ❌ | ❌ | ❌ |
| Support Agent | ✅ | ✅ | ✅ | ❌ | ❌ |
| Support Manager | ✅ | ✅ | ✅ | ✅ | ✅ |

### Data Privacy Features

- **Row-Level Security**: Database queries automatically filter results based on user permissions
- **Owner-Based Access**: Support Users can only see tickets they created
- **Work Group Filtering**: Support Agents see only tickets assigned to their work groups
- **Safe Context Handling**: System operations don't fail when user context is unavailable

## Technical Details

### Architecture

- **Framework**: Built on Frappe Framework v16.0.0-dev
- **Language**: Python 3.12+ with JavaScript for client-side functionality
- **Database**: Compatible with MariaDB/MySQL and PostgreSQL
- **Security**: Implements Frappe's permission system with custom enhancements

### Key Components

1. **DocTypes**:
   - Support Ticket (main entity)
   - Ticket Update (change tracking)
   - Work Group (team organization)
   - Work Group Member (team membership)

2. **Controllers**:
   - Validation logic
   - Permission enforcement
   - Email notification handling
   - Business rule implementation

3. **Web Forms**:
   - Public ticket submission
   - Guest user support
   - Automated routing

### Database Schema

```
Support Ticket
├── Basic Info (title, description, status, priority)
├── Assignment (work_group, assigned_to)
├── Tracking (raised_by, created_date, resolution_date)
└── Updates (child table: Ticket Update)

Work Group
├── Group Info (name, description)
└── Members (child table: Work Group Member)
```

## Development

### Recent Improvements

- ✅ Fixed AttributeError in user role validation
- ✅ Implemented comprehensive row-level security
- ✅ Added graceful email failure handling
- ✅ Updated ticket update types validation
- ✅ Successfully migrated all database changes

### Code Quality Features

- **Error Handling**: Comprehensive try-catch blocks for all user operations
- **Logging**: Detailed logging for debugging and monitoring
- **Validation**: Strict data validation on all inputs
- **Testing**: Unit tests for critical functionality

### Performance Considerations

- **Database Indexing**: Proper indexes on frequently queried fields
- **Query Optimization**: Efficient permission query conditions
- **Caching**: Utilizes Frappe's caching mechanisms
- **Background Processing**: Email sending handled asynchronously

## API Reference

### Permission Functions

```python
# Check if user has specific role
has_user_role(role_name)

# Get permission query conditions for list views
get_permission_query_conditions(user=None)

# Check document-level permissions
has_permission(doc, user=None, permission_type="read")
```

### Email Functions

```python
# Send notification emails with error handling
send_email_notification(template, context, recipients)
```

## Troubleshooting

### Common Issues

1. **Permission Denied Errors**:
   - Verify user roles are assigned correctly
   - Check work group memberships
   - Ensure migration has been run

2. **Email Notification Failures**:
   - Check SMTP configuration
   - Verify email templates exist
   - Check system logs for detailed errors

3. **Migration Issues**:
   - Run `bench migrate` with verbose output
   - Check for database conflicts
   - Clear cache after migration

### Support

For technical support or bug reports, please:
1. Check the application logs in ERPNext
2. Verify your Frappe/ERPNext versions are compatible
3. Contact the development team with detailed error information

## Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/erpsupport
pre-commit install
```

Pre-commit is configured to use the following tools for checking and formatting your code:

- ruff
- eslint
- prettier
- pyupgrade

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes with proper testing
4. Submit a pull request with detailed description

### CI

This app can use GitHub Actions for CI. The following workflows are configured:

- CI: Installs this app and runs unit tests on every push to `develop` branch.
- Linters: Runs [Frappe Semgrep Rules](https://github.com/frappe/semgrep-rules) and [pip-audit](https://pypi.org/project/pip-audit/) on every pull request.

## Version History

### v0.0.1 (Current)
- Initial release with core functionality
- Role-based access control implementation
- Email notification system
- Work group management
- Comprehensive security features
- Web form integration

## License

MIT License - see license.txt file for details

---

**ERPSupport** - Streamlining customer support with enterprise-grade security and workflow management.
