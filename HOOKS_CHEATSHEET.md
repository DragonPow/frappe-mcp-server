# Frappe Hooks.py Cheat Sheet
*Reference guide for Frappe's Application Configuration file (`hooks.py`).*
**Source References:** `apps/frappe/frappe/hooks.py`

## 1. Document Events (`doc_events`)
Fires Python methods automatically when standard Document actions occur.

| Syntax | Description |
| :--- | :--- |
| `before_insert` | Triggered just before a new document is inserted into the Database. Used for auto-generating values. |
| `after_insert` | Triggered immediately after insertion. Best for sending welcome emails or creating linked records. |
| `validate` | Triggered before `save`. Throw `frappe.ValidationError` here to stop saving if data is bad. |
| `before_save` | Triggered right before the final DB write on update. |
| `on_update` | Triggered after save. Used to update metrics, logs, or sync with third parties. |
| `on_submit` | Triggered when docstatus changes to 1 (Submitted). |
| `on_cancel` | Triggered when docstatus changes to 2 (Cancelled). |
| `on_trash` | Triggered before deletion. |
| `after_rename` | Triggered when a document's primary key (name) is changed. |
| `on_update_after_submit` | Triggered when a whitelisted field is modified after the document is already submitted. |
| `on_change` | Triggered whenever any value actually changes. |

**Structure in hooks.py:**
```python
doc_events = {
    "Sales Invoice": {
        "on_submit": "my_app.api.sync_invoice_to_erp",
        "validate": "my_app.validations.check_credit_limit"
    },
    "*": { # Applies to ALL DocTypes (Use with extreme caution!)
        "on_update": "my_app.log.track_everything"
    }
}
```

## 2. Global System & Request Hooks
Intercept global HTTP requests, Auth events, or Background jobs.

| Hook Key | Description |
| :--- | :--- |
| `before_request` | List of methods to execute before every HTTP Request. (e.g., Rate Limiting). |
| `after_request` | List of methods to execute after every HTTP Request. |
| `before_job` | List of methods to execute before any Background Jobs (RQ) start. |
| `after_job` | List of methods to execute after Background Jobs finish. |
| `on_session_creation` | Auth event triggered when a user successfully authenticates. |
| `on_login` | Auth event when user fully logs in. |
| `on_logout` | Auth event when user logs out. |
| `before_migrate` / `after_migrate` | Hooks used to inject logic during `bench migrate` command. |

## 3. Scheduler Events (Cron Jobs)
Automate Python tasks to run at specific intervals. Remember to run `bench enable-scheduler`.
**Source References:** `apps/frappe/frappe/utils/background_jobs.py`

| Syntax | Frequency |
| :--- | :--- |
| `all` | Runs every 4 minutes. |
| `hourly` | Runs at minute 00 of every hour. |
| `hourly_long` | Same as hourly, but for tasks that take a long time (assigned to Long Worker queue). |
| `daily` | Runs once a day (usually at midnight site-time). |
| `weekly` | Runs once a week on Sunday. |
| `monthly` | Runs on the 1st of every month. |
| `cron` | Use standard Linux cron syntax (e.g., `0/15 * * * *` for every 15 minutes). |

**Structure in hooks.py:**
```python
scheduler_events = {
    "daily": [
        "my_app.tasks.send_daily_reports"
    ],
    "cron": {
        "0/15 * * * *": [
            "my_app.tasks.ping_healthcheck"
        ]
    }
}
```

## 4. Fixtures (Exporting Configuration Data)
Use fixtures to sync Database records (like Custom Fields) across environments via Git.

| Type | Description |
| :--- | :--- |
| `"Custom Field"` | Exports all Custom Fields created via UI for your app. |
| `"Property Setter"` | Exports modifications to core Frappe fields (e.g., making a standard field Mandatory). |
| `"Client Script"` | Exports UI Form/List scripts written in the Database. |
| `"Workflow"` | Exports Approval Workflows. |

**Structure in hooks.py:**
```python
fixtures = [
    "Custom Field",
    "Property Setter",
    {"dt": "Role", "filters": [["role_name", "in", ("Sales Mgr", "Audit Mgr")]]} # Export specific rows
]
```

## 5. Overriding Core Systems
Advanced techniques to hijack core Frappe functionality.

| Override Type | Description |
| :--- | :--- |
| `override_whitelisted_methods` | Reroutes an API call (e.g., `frappe.auth.get_logged_user`) to your custom Python function. |
| `override_doctype_class` | Replaces the core Document class (e.g., `erpnext.setup.doctype.company.company.Company`) with a subclass you define. |
| `override_doctype_dashboards` | Customize the Dashboard (links to other documents) at the top of a form. |
