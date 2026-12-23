app_name = "kunal_enterprises"
app_title = "Kunal Enterprises"
app_logo_url = "/assets/kunal_enterprises/images/kunal_enterprises_logo.svg"
app_publisher = "Kunal Enterprises"
app_description = "Kunal Enterprise Tally-connected order system"
app_email = "admin@kunal-enterprises.local"
app_license = "mit"

KUNAL_ROLES = ["Owner", "Admin", "Branch Manager", "Branch Employee", "Godown Allocator", "Order Coordinator", "Sales Portal User"]

fixtures = [
	{
		"dt": "Property Setter",
		"filters": [["doc_type", "=", "WhatsApp Account"], ["field_name", "in", ["token", "webhook_verify_token"]], ["property", "=", "permlevel"]],
	},
	{
		"dt": "Custom Field",
		"filters": [["dt", "in", ["WhatsApp Message", "WhatsApp Account"]], ["fieldname", "like", "intake_%"]],
	},
	{
		"dt": "Role",
		"filters": [["role_name", "in", KUNAL_ROLES]],
	},
	{
		"dt": "Role Profile",
		"filters": [["name", "in", KUNAL_ROLES]],
	},
	{
		"dt": "Custom DocPerm",
		"filters": [
			["parent", "in", ["User", "Role", "Role Profile", "Mobile OTP", "WhatsApp Message", "WhatsApp Account", "WhatsApp Settings"]],
			["role", "in", ["Owner", "Admin", "Administrator", "Order Coordinator", "System Manager"]],
		],
	},
	{
		"dt": "Workspace",
		"filters": [["name", "in", ["Operation", "Admin"]]],
	}
]

ORDER_INTAKE_AI_JOB = "kunal_enterprises.integrations.order_intake_ai.tick"

scheduler_events = {
	"daily_long": ["kunal_enterprises.cron.sync_history.cleanup_sync_history", "kunal_enterprises.integrations.order_intake_ai_log_retention.cleanup"],
	"cron": {
		"* * * * *": ["kunal_enterprises.integrations.order_intake_queue.tick", ORDER_INTAKE_AI_JOB,
			"kunal_enterprises.integrations.sales_order_whatsapp.tick"],
		"*/5 * * * *": [
			"kunal_enterprises.integrations.tally_postgres.enqueue_import_all",
		],
		"17 2 * * *": [
			"kunal_enterprises.integrations.tally_postgres.enqueue_full_reconciliation",
		],
		"47 2 * * *": [
			"kunal_enterprises.integrations.tally_postgres.enqueue_full_reconciliation",
		],
	}
}

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
add_to_apps_screen = [
	{
		"name": "kunal_enterprises",
		"logo": "/assets/kunal_enterprises/images/kunal_enterprises_logo.svg",
		"title": "Kunal Enterprises",
		"route": "/app/operation",
		"has_permission": "kunal_enterprises.api.permission.has_app_permission"
	}
]

website_context = {
	"favicon": "/assets/kunal_enterprises/images/kunal_enterprises_favicon.png"
}

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/kunal_enterprises/css/kunal_enterprises.css"
# app_include_js = "/assets/kunal_enterprises/js/kunal_enterprises.js"
app_include_js = ["/assets/kunal_enterprises/js/export_policy.js", "/assets/kunal_enterprises/js/sales_portal.js"]
# Unlike before_request, auth_hooks sees the authenticated API-token user.
auth_hooks = ["kunal_enterprises.permission_guards.exports.guard_request", "kunal_enterprises.permission_guards.sales_portal.guard_list_shares", "kunal_enterprises.permission_guards.sales_portal.guard_side_effect_request"]
after_request = ["kunal_enterprises.permission_guards.exports.guard_response"]

# include js, css files in header of web template
# web_include_css = "/assets/kunal_enterprises/css/kunal_enterprises.css"
# web_include_js = "/assets/kunal_enterprises/js/kunal_enterprises.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "kunal_enterprises/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
doctype_js = {
	"User": "public/js/user.js",
	"WhatsApp Message": "public/js/order_intake_message.js",
	"WhatsApp Account": "public/js/whatsapp_account_permissions.js",
	"Order Intake Request": "public/js/sales_portal_intake.js",
}
# doctype_js = {"doctype" : "public/js/doctype.js"}
doctype_list_js = {"WhatsApp Message": "public/js/order_intake_message_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "kunal_enterprises/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

boot_session = [
	"kunal_enterprises.desk_navigation.limit_workspaces",
	"kunal_enterprises.permission_guards.exports.boot_session",
]

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "kunal_enterprises.utils.jinja_methods",
# 	"filters": "kunal_enterprises.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "kunal_enterprises.install.before_install"
after_install = ["kunal_enterprises.integrations.order_intake_schema.setup", "kunal_enterprises.permission_guards.sales_portal.setup"]
before_migrate = "kunal_enterprises.integrations.order_intake_schema.verify_ai_job_import"
after_migrate = [
	"kunal_enterprises.integrations.order_intake_schema.verify_ai_job_registration",
	"kunal_enterprises.integrations.order_intake_schema.setup",
	"kunal_enterprises.permission_guards.sales_portal.setup",
]
# Fresh installs import role fixtures after after_install; install grants only then.
after_sync = "kunal_enterprises.permission_guards.sales_portal.setup"

# Uninstallation
# ------------

# before_uninstall = "kunal_enterprises.uninstall.before_uninstall"
# after_uninstall = "kunal_enterprises.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "kunal_enterprises.utils.before_app_install"
# after_app_install = "kunal_enterprises.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "kunal_enterprises.utils.before_app_uninstall"
# after_app_uninstall = "kunal_enterprises.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "kunal_enterprises.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

permission_query_conditions = {
	"*": "kunal_enterprises.permission_guards.sales_portal.other_business_query",
	"Order": "kunal_enterprises.permission_guards.sales_portal.orders_query",
	"Order Intake Request": "kunal_enterprises.permission_guards.sales_portal.intake_query",
	"Quick Order Request": "kunal_enterprises.permission_guards.sales_portal.quick_orders_query",
	"Customer": "kunal_enterprises.permission_guards.sales_portal.customer_query",
	"Sales Employee": "kunal_enterprises.permission_guards.sales_portal.employee_query",
	"WhatsApp Message": "kunal_enterprises.permission_guards.sales_portal.messages_query",
	"WhatsApp Account": "kunal_enterprises.permission_guards.sales_portal.accounts_query",
	"Order PDF": "kunal_enterprises.permission_guards.sales_portal.pdf_query",
	"File": "kunal_enterprises.permission_guards.sales_portal.files_query",
	"Tally Item": "kunal_enterprises.permission_guards.sales_portal.items_query",
	"Tally Godown": "kunal_enterprises.permission_guards.sales_portal.godowns_query",
	"User": "kunal_enterprises.permission_guards.owner_admin.user_query",
	"User Permission": "kunal_enterprises.permission_guards.owner_admin.user_permission_query",
	"Role": "kunal_enterprises.permission_guards.owner_admin.role_query",
	"Role Profile": "kunal_enterprises.permission_guards.owner_admin.role_profile_query",
}

has_permission = {
	"*": "kunal_enterprises.permission_guards.sales_portal.deny_generic_mutations",
	"Order": "kunal_enterprises.permission_guards.sales_portal.order_permission",
	"Order Intake Request": "kunal_enterprises.permission_guards.sales_portal.has_permission",
	"Quick Order Request": "kunal_enterprises.permission_guards.sales_portal.has_permission",
	"Customer": "kunal_enterprises.permission_guards.sales_portal.has_permission",
	"Sales Employee": "kunal_enterprises.permission_guards.sales_portal.has_permission",
	"WhatsApp Message": "kunal_enterprises.permission_guards.sales_portal.has_permission",
	"WhatsApp Account": "kunal_enterprises.permission_guards.sales_portal.has_permission",
	"Order PDF": "kunal_enterprises.permission_guards.sales_portal.has_permission",
	"File": "kunal_enterprises.permission_guards.sales_portal.has_permission",
	"Tally Item": "kunal_enterprises.permission_guards.sales_portal.has_permission",
	"Tally Godown": "kunal_enterprises.permission_guards.sales_portal.has_permission",

	"User": "kunal_enterprises.permission_guards.owner_admin.has_user_permission",
	"User Permission": "kunal_enterprises.permission_guards.owner_admin.has_user_permission_doc",
	"Role": "kunal_enterprises.permission_guards.owner_admin.has_role_permission",
	"Role Profile": "kunal_enterprises.permission_guards.owner_admin.has_role_profile_permission",
}

# DocType Class
# ---------------
# Override standard doctype classes

override_doctype_class = {
	"File": "kunal_enterprises.permission_guards.export_files.ExportProtectedFile",
	"WhatsApp Message": "kunal_enterprises.permission_guards.whatsapp.KunalWhatsAppMessage",
	"WhatsApp Account": "kunal_enterprises.permission_guards.whatsapp.KunalWhatsAppAccount",
	"Bulk WhatsApp Message": "kunal_enterprises.permission_guards.whatsapp.KunalBulkWhatsAppMessage",
}

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
	"Quick Order Request": {
		"before_validate": "kunal_enterprises.permission_guards.sales_portal.guard_business_write",
		"before_insert": "kunal_enterprises.permission_guards.sales_portal.guard_business_write",
		"before_cancel": "kunal_enterprises.permission_guards.sales_portal.guard_business_write",
		"before_update_after_submit": "kunal_enterprises.permission_guards.sales_portal.guard_business_write",
		"on_trash": "kunal_enterprises.permission_guards.sales_portal.guard_business_write",
	},
	"Order Intake Request": {
		"before_validate": "kunal_enterprises.permission_guards.sales_portal.guard_business_write",
		"before_insert": "kunal_enterprises.permission_guards.sales_portal.guard_business_write",
		"before_cancel": "kunal_enterprises.permission_guards.sales_portal.guard_business_write",
		"before_update_after_submit": "kunal_enterprises.permission_guards.sales_portal.guard_business_write",
		"on_trash": "kunal_enterprises.permission_guards.sales_portal.guard_business_write",
	},
	"Comment": {"before_validate": "kunal_enterprises.permission_guards.sales_portal.deny_side_effect_write", "before_insert": "kunal_enterprises.permission_guards.sales_portal.deny_side_effect_write", "on_trash": "kunal_enterprises.permission_guards.sales_portal.deny_side_effect_write"},
	"Communication": {"before_validate": "kunal_enterprises.permission_guards.sales_portal.deny_side_effect_write", "before_insert": "kunal_enterprises.permission_guards.sales_portal.deny_side_effect_write", "on_trash": "kunal_enterprises.permission_guards.sales_portal.deny_side_effect_write"},
	"ToDo": {"before_validate": "kunal_enterprises.permission_guards.sales_portal.deny_side_effect_write", "before_insert": "kunal_enterprises.permission_guards.sales_portal.deny_side_effect_write", "on_trash": "kunal_enterprises.permission_guards.sales_portal.deny_side_effect_write"},
	"DocShare": {"before_validate": "kunal_enterprises.permission_guards.sales_portal.deny_side_effect_write", "before_insert": "kunal_enterprises.permission_guards.sales_portal.deny_side_effect_write", "on_trash": "kunal_enterprises.permission_guards.sales_portal.deny_side_effect_write"},
	"Document Follow": {"before_validate": "kunal_enterprises.permission_guards.sales_portal.deny_side_effect_write", "before_insert": "kunal_enterprises.permission_guards.sales_portal.deny_side_effect_write", "on_trash": "kunal_enterprises.permission_guards.sales_portal.deny_side_effect_write"},

	"Auto Email Report": {
		"before_validate": "kunal_enterprises.permission_guards.exports.guard_auto_email_report",
	},
	"File": {
		"before_insert": "kunal_enterprises.permission_guards.sales_portal.deny_side_effect_write",
		"on_trash": "kunal_enterprises.permission_guards.sales_portal.deny_side_effect_write",
		"before_validate": ["kunal_enterprises.permission_guards.sales_portal.deny_side_effect_write", "kunal_enterprises.permission_guards.exports.keep_report_file_private"],
	},
	"WhatsApp Message": {
		"before_validate": [
			"kunal_enterprises.permission_guards.whatsapp.guard_intake_fields",
			"kunal_enterprises.integrations.order_intake_capture.capture_message_hook",
			"kunal_enterprises.integrations.order_intake_queue.invalidate_changed_message",
		],
		"on_update": "kunal_enterprises.integrations.whatsapp_inbox.changed",
		"on_trash": "kunal_enterprises.integrations.whatsapp_inbox.changed",
	},
	"Order": {
		"after_insert": "kunal_enterprises.integrations.sales_order_whatsapp.queue_order",
		"before_validate": "kunal_enterprises.permission_guards.sales_portal.guard_business_write",
		"before_insert": "kunal_enterprises.permission_guards.sales_portal.guard_business_write",
		"before_cancel": "kunal_enterprises.permission_guards.sales_portal.guard_business_write",
		"before_update_after_submit": "kunal_enterprises.permission_guards.sales_portal.guard_business_write",
		"on_update": ["kunal_enterprises.integrations.reconciliation_queue.invalidate_order",
			"kunal_enterprises.integrations.order_intake_learning.order_changed"],
		"on_cancel": "kunal_enterprises.integrations.order_intake_learning.order_changed",
		"on_trash": ["kunal_enterprises.permission_guards.sales_portal.guard_business_write", "kunal_enterprises.integrations.reconciliation_queue.invalidate_order"],
	},
	"Customer": {
		"on_update": "kunal_enterprises.integrations.reconciliation_queue.invalidate_customer",
		"on_trash": "kunal_enterprises.integrations.reconciliation_queue.invalidate_customer",
	},
	"Tally Voucher": {
		"on_update": "kunal_enterprises.integrations.reconciliation_queue.invalidate_voucher",
		"on_trash": "kunal_enterprises.integrations.reconciliation_queue.invalidate_voucher_delete",
	},
	"Tally Voucher Line": {
		"on_update": "kunal_enterprises.integrations.reconciliation_queue.invalidate_voucher_line",
		"on_trash": "kunal_enterprises.integrations.reconciliation_queue.invalidate_voucher_line",
	},
	"Tally Item": {
		"on_update": "kunal_enterprises.integrations.reconciliation_queue.invalidate_master",
		"on_trash": "kunal_enterprises.integrations.reconciliation_queue.invalidate_master",
		"after_rename": "kunal_enterprises.integrations.reconciliation_queue.invalidate_master_rename",
	},
	"Tally Godown": {
		"on_update": "kunal_enterprises.integrations.reconciliation_queue.invalidate_master",
		"on_trash": "kunal_enterprises.integrations.reconciliation_queue.invalidate_master",
		"after_rename": "kunal_enterprises.integrations.reconciliation_queue.invalidate_master_rename",
	},
	"Tally Customer Ledger": {
		"on_update": "kunal_enterprises.integrations.reconciliation_queue.invalidate_master",
		"on_trash": "kunal_enterprises.integrations.reconciliation_queue.invalidate_master",
		"after_rename": "kunal_enterprises.integrations.reconciliation_queue.invalidate_master_rename",
	},
	"User": {
		"before_insert": "kunal_enterprises.permission_guards.owner_admin.guard_user_write",
		"before_save": "kunal_enterprises.permission_guards.owner_admin.guard_user_write",
		"before_rename": "kunal_enterprises.permission_guards.owner_admin.guard_user_rename",
		"on_trash": "kunal_enterprises.permission_guards.owner_admin.guard_user_delete",
	},
	"Role": {
		"before_save": "kunal_enterprises.permission_guards.owner_admin.guard_role_write",
		"on_trash": "kunal_enterprises.permission_guards.owner_admin.guard_role_delete",
	},
	"Role Profile": {
		"before_save": "kunal_enterprises.permission_guards.owner_admin.guard_role_profile_write",
		"on_trash": "kunal_enterprises.permission_guards.owner_admin.guard_role_profile_delete",
	},
	"User Permission": {
		"before_insert": "kunal_enterprises.permission_guards.owner_admin.guard_user_permission_write",
		"before_save": "kunal_enterprises.permission_guards.owner_admin.guard_user_permission_write",
		"on_trash": "kunal_enterprises.permission_guards.owner_admin.guard_user_permission_delete",
	},
}

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"kunal_enterprises.tasks.all"
# 	],
# 	"daily": [
# 		"kunal_enterprises.tasks.daily"
# 	],
# 	"hourly": [
# 		"kunal_enterprises.tasks.hourly"
# 	],
# 	"weekly": [
# 		"kunal_enterprises.tasks.weekly"
# 	],
# 	"monthly": [
# 		"kunal_enterprises.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "kunal_enterprises.install.before_tests"

# Overriding Methods
# ------------------------------
#
override_whitelisted_methods = {
	"frappe.desk.form.utils.get_next": "kunal_enterprises.permission_guards.sales_portal.get_next",
	"frappe_whatsapp.utils.bulk_messaging.retry_failed": "kunal_enterprises.permission_guards.whatsapp.retry_failed",
	"frappe_whatsapp.utils.webhook.webhook": "kunal_enterprises.integrations.order_intake_webhook.webhook",
	"frappe.core.doctype.user.user.get_all_roles": "kunal_enterprises.permission_guards.owner_admin.get_all_roles",
	"frappe.core.doctype.user.user.get_roles": "kunal_enterprises.permission_guards.owner_admin.get_roles",
	"frappe.core.doctype.user.user.get_role_profile": "kunal_enterprises.permission_guards.owner_admin.get_role_profile",
	"frappe.core.doctype.user.user.reset_password": "kunal_enterprises.permission_guards.owner_admin.reset_password",
	"frappe.desk.desktop.get_workspace_sidebar_items": "kunal_enterprises.desk_navigation.get_workspace_sidebar_items",
}
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "kunal_enterprises.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["kunal_enterprises.utils.before_request"]
# after_request = ["kunal_enterprises.utils.after_request"]

# Job Events
# ----------
# before_job = ["kunal_enterprises.utils.before_job"]
# after_job = ["kunal_enterprises.utils.after_job"]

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
# 	"kunal_enterprises.auth.validate"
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
