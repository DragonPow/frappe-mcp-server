# Frappe Utilities Cheat Sheet
*Reference guide for System Utilities: Redis Cache, Background Jobs, Email, and Logging.*

## 1. Redis Cache API (`frappe.cache()`)
Use Redis to store temporary data and speed up operations instead of querying MariaDB.
**Source References:** `apps/frappe/frappe/utils/redis_wrapper.py`

| Syntax & Kwargs | Description |
| :--- | :--- |
| `frappe.cache().set_value("my_key", "my_data", expires_in_sec=3600)` | Store data in Redis with an optional TTL. |
| `frappe.cache().get_value("my_key")` | Retrieve data from Redis. Returns `None` if expired/missing. |
| `frappe.cache().get_value("my_key", generator=my_func)` | **[Advanced]** Calls `my_func()` if the cache misses, stores the result automatically, and returns it. |
| `frappe.cache().hset("my_hash", "key", "val")` | Store data in a Redis Hash. |
| `frappe.cache().hget("my_hash", "key")` | Retrieve from a Redis Hash. |
| `frappe.clear_cache(doctype="User")` | Clear cache for a specific DocType. |

## 2. Background Jobs (`frappe.enqueue`)
Offload heavy tasks to Redis Queue (RQ) workers to prevent HTTP request timeouts.
**Source References:** `apps/frappe/frappe/utils/background_jobs.py`

| Queue Name | Default Timeout | Typical Use Case |
| :--- | :--- | :--- |
| `short` | 300s (5 mins) | Quick background tasks, small document creations. |
| `default` | 300s (5 mins) | Standard queue for most operations. |
| `long` | 1500s (25 mins) | Heavy reports, bulk data imports. |

| Syntax & Kwargs | Description |
| :--- | :--- |
| `frappe.enqueue("my_app.api.my_heavy_function", queue="short", my_arg="xyz")` | Queue a function for background execution. Pass kwargs natively. |
| `frappe.enqueue(..., enqueue_after_commit=True)` | **[Advanced/Safe]** Delays queueing the job in Redis until the *current DB transaction* commits successfully. |
| `frappe.enqueue(..., now=True)` | **[Advanced]** Ignores Redis and executes the function immediately (synchronously) via `frappe.call`. |
| `frappe.enqueue(..., deduplicate=True, job_id="unique-123")` | **[Advanced]** Do not re-queue if `job_id` is already pending/running. |
| `frappe.enqueue_doc("Sales Invoice", "SINV-001", "submit", queue="long")` | Call a Document Controller method (e.g., `submit`) in the background. |

## 3. Email API (`frappe.sendmail`)
Built-in method to send emails. Emails are usually queued in the `Email Queue` DocType and sent via the scheduler.
**Source References:** `apps/frappe/frappe/__init__.py`

| Syntax & Kwargs | Description |
| :--- | :--- |
| `frappe.sendmail(recipients=["test@example.com"], subject="Hello", content="<p>Hi</p>")` | Standard send mail call. |
| `frappe.sendmail(..., reference_doctype="Task", reference_name="TASK-01")` | Connects the email to a document, making it visible in the document's timeline. |
| `frappe.sendmail(..., queue_separately=True)` | **[Advanced]** If multiple recipients, creates a separate `Email Queue` record for each person. |
| `frappe.sendmail(..., send_after="2024-12-01 10:00:00")` | **[Advanced]** Schedule the email to be processed only after a specific DateTime. |
| `frappe.sendmail(..., delayed=False, now=True)` | **[Advanced]** Bypass the Email Queue and attempt to send the SMTP email immediately. |
| `frappe.sendmail(..., template="my_template", args={"name": "John"})` | Render a Jinja template located in `templates/emails/`. |
| `frappe.sendmail(..., attachments=[{"file_url": "/private/files/x.pdf"}])` | Attach specific files uploaded in the system to the email. |

## 4. Error Logging & Debugging
Handling errors gracefully for monitoring without crashing the app aggressively.

| Syntax | Description |
| :--- | :--- |
| `frappe.log_error(title="API Failure", message="Detailed traceback here")` | Inserts a record into the `Error Log` DocType (Visible in UI to Sysadmins). Does not halt execution. |
| `frappe.get_traceback()` | Capture the full Python traceback string (Useful inside `except Exception:` blocks to pass into `frappe.log_error`). |
| `frappe.throw("Message", exc=frappe.PermissionError)` | Halt execution immediately, revert DB transaction, show yellow warning toast in UI for User. |
| `print(var)` vs `frappe.errprint(var)` | `print()` goes to Gunicorn terminal log. `errprint()` is buffered and injected into HTTP Response for debugger tools. |
