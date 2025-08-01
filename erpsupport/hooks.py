app_name = "erpsupport"
app_title = "Erpsupport"
app_publisher = "Apjakal"
app_description = "Custom ERP support module"
app_email = "erpsupport@apjakal.co.bw"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "erpsupport",
# 		"logo": "/assets/erpsupport/logo.png",
# 		"title": "Erpsupport",
# 		"route": "/erpsupport",
# 		"has_permission": "erpsupport.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/erpsupport/css/erpsupport.css"
# app_include_js = "/assets/erpsupport/js/erpsupport.js"

# include js, css files in header of web template
# web_include_css = "/assets/erpsupport/css/erpsupport.css"
# web_include_js = "/assets/erpsupport/js/erpsupport.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "erpsupport/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "erpsupport/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "erpsupport.utils.jinja_methods",
# 	"filters": "erpsupport.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "erpsupport.install.before_install"
after_install = "erpsupport.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "erpsupport.uninstall.before_uninstall"
# after_uninstall = "erpsupport.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "erpsupport.utils.before_app_install"
# after_app_install = "erpsupport.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "erpsupport.utils.before_app_uninstall"
# after_app_uninstall = "erpsupport.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "erpsupport.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

permission_query_conditions = {
    "Support Ticket": "erpsupport.erpsupport.doctype.support_ticket.support_ticket.get_permission_query_conditions",
}

has_permission = {
    "Support Ticket": "erpsupport.erpsupport.doctype.support_ticket.support_ticket.has_permission",
}

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"erpsupport.tasks.all"
# 	],
# 	"daily": [
# 		"erpsupport.tasks.daily"
# 	],
# 	"hourly": [
# 		"erpsupport.tasks.hourly"
# 	],
# 	"weekly": [
# 		"erpsupport.tasks.weekly"
# 	],
# 	"monthly": [
# 		"erpsupport.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "erpsupport.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "erpsupport.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "erpsupport.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["erpsupport.utils.before_request"]
# after_request = ["erpsupport.utils.after_request"]

# Job Events
# ----------
# before_job = ["erpsupport.utils.before_job"]
# after_job = ["erpsupport.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"erpsupport.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Add your app to the apps page
add_to_apps_screen = [
    {
        "name": "erpsupport",
        # "logo": "/assets/erpsupport/images/logo.png",  # Optional: add a logo
        "title": "ERPSupport",
        "route": "/app",  # This will take users to the desk
        # "has_permission": "erpsupport.api.check_app_permission"  # Optional permission check
    }
]

# Email templates
email_templates = [
    {
        "name": "new_ticket_notification",
        "subject": "New Support Ticket: {{ ticket.title }}",
        "path": "templates/emails/new_ticket_notification.html"
    },
    {
        "name": "ticket_assignment_notification", 
        "subject": "Ticket Assigned: {{ ticket.title }}",
        "path": "templates/emails/ticket_assignment_notification.html"
    },
    {
        "name": "ticket_status_notification",
        "subject": "Ticket Status Update: {{ ticket.title }}",
        "path": "templates/emails/ticket_status_notification.html"
    }
]

# Default settings - can be overridden in site config
default_settings = [
    {
        "doctype": "System Settings",
        "fieldname": "enable_support_email_notifications",
        "value": 1
    }
]

# Fixtures
fixtures = [
    {
        "doctype": "Role",
        "filters": [
            ["name", "in", ["Support User", "Support Agent", "Support Manager"]]
        ]
    },
    {
        "doctype": "Custom Role", 
        "filters": [
            ["name", "in", ["Support User", "Support Agent", "Support Manager"]]
        ]
    }
]



