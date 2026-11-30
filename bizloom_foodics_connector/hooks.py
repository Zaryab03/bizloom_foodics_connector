app_name = "bizloom_foodics_connector"
app_title = "Bizloom Foodics Connector"
app_publisher = "Bizloom ERP"
app_description = "A dedicated integration application connecting Foodics POS with ERPNext for restaurant and cafe businesses."
app_email = "info@bizloom.pk"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "bizloom_foodics_connector",
# 		"logo": "/assets/bizloom_foodics_connector/logo.png",
# 		"title": "Bizloom Foodics Connector",
# 		"route": "/bizloom_foodics_connector",
# 		"has_permission": "bizloom_foodics_connector.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/bizloom_foodics_connector/css/bizloom_foodics_connector.css"
# app_include_js = "/assets/bizloom_foodics_connector/js/bizloom_foodics_connector.js"

# include js, css files in header of web template
# web_include_css = "/assets/bizloom_foodics_connector/css/bizloom_foodics_connector.css"
# web_include_js = "/assets/bizloom_foodics_connector/js/bizloom_foodics_connector.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "bizloom_foodics_connector/public/scss/website"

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
# app_include_icons = "bizloom_foodics_connector/public/icons.svg"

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

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "bizloom_foodics_connector.utils.jinja_methods",
# 	"filters": "bizloom_foodics_connector.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "bizloom_foodics_connector.install.before_install"
# after_install = "bizloom_foodics_connector.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "bizloom_foodics_connector.uninstall.before_uninstall"
# after_uninstall = "bizloom_foodics_connector.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "bizloom_foodics_connector.utils.before_app_install"
# after_app_install = "bizloom_foodics_connector.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "bizloom_foodics_connector.utils.before_app_uninstall"
# after_app_uninstall = "bizloom_foodics_connector.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "bizloom_foodics_connector.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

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
# 		"bizloom_foodics_connector.tasks.all"
# 	],
# 	"daily": [
# 		"bizloom_foodics_connector.tasks.daily"
# 	],
# 	"hourly": [
# 		"bizloom_foodics_connector.tasks.hourly"
# 	],
# 	"weekly": [
# 		"bizloom_foodics_connector.tasks.weekly"
# 	],
# 	"monthly": [
# 		"bizloom_foodics_connector.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "bizloom_foodics_connector.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "bizloom_foodics_connector.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "bizloom_foodics_connector.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["bizloom_foodics_connector.utils.before_request"]
# after_request = ["bizloom_foodics_connector.utils.after_request"]

# Job Events
# ----------
# before_job = ["bizloom_foodics_connector.utils.before_job"]
# after_job = ["bizloom_foodics_connector.utils.after_job"]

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
# 	"bizloom_foodics_connector.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []


# Bizloom Foodics Connector configuration
# ---------------------------------------
required_apps = ["frappe", "erpnext"]

after_install = "bizloom_foodics_connector.setup.install.after_install"

# Runs hourly; does nothing unless integration + automatic sync are enabled
# and a verified live adapter exists.
scheduler_events = {
	"hourly": ["bizloom_foodics_connector.tasks.run_scheduled_sync"],
}
