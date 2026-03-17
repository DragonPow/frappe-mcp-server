# Frappe MCP Server - Future Implementations Checklist

This document details the roadmap for future capabilities to be added to the Frappe MCP Server. As Frappe is a vast and feature-rich framework, giving the AI tools to natively interact with these subsystems will massively boost its capabilities.

## 1. Advanced Bench & Environment Management
- [ ] `execute_bench_command`: A tool to safely execute `bench` CLI commands (e.g., `bench clear-cache`, `bench migrate`, `bench restart`) and return their stdout/stderr outputs.
- [ ] `get_system_logs`: A tool to fetch and tail the most recent N lines of Frappe logs (like `logs/frappe.log`, `logs/worker.log`, `logs/web.log`, `logs/scheduler.log`) for rapid AI-assisted debugging.
- [ ] `manage_redis_cache`: Tools to specifically read from (`frappe.cache().get_value`) or clear (`frappe.clear_cache`) the Frappe Redis Cache.
- [ ] `manage_site_config`: Read and safely update `site_config.json` and `common_site_config.json` directly through the MCP.
- [ ] `manage_supervisor_processes`: Interact with supervisor/systemctl to restart specific bench workers (e.g. `bench restart --web`, `bench restart --worker`).
- [ ] `bench_console_evaluate`: A tool that can evaluate a complex multiline Python script directly against the site's database using the equivalent of `bench execute` or `bench console`.

## 2. Deep DocType & Schema Engineering
- [ ] `export_custom_fields`: Automatically bundle Custom Fields and Property Setters into a custom app's `fixtures/` via code.
- [ ] `modify_doctype_schema`: A robust tool to read a DocType JSON, add/remove/edit fields, and run `bench migrate` to safely apply the schema changes to the MariaDB/PostgreSQL database.
- [ ] `generate_doctype_scaffold`: Generate the boilerplates for a new DocType including the `.json`, `.py`, and `.js` files based on a natural language description.
- [ ] `analyze_table_cardinality`: Utilize the new `bench describe-database-table` to analyze a DocType's row count and index health directly from MariaDB.
- [ ] `manage_document_states`: A tool to explicitly transition a document through its workflow states (e.g. Draft -> Submitted -> Cancelled).

## 3. Webhooks & API Integration
- [ ] `configure_webhook`: Directly create a new Webhook DocType configuration to ping external services.
- [ ] `test_rest_endpoint`: A built-in Frappe HTTP client that can simulate API calls (GET/POST/PUT) locally against the running site to verify custom `@frappe.whitelist()` methods.
- [ ] `generate_api_wrapper`: Automatically write python endpoints in `api.py` that wrap complex ORM queries for external frontend consumption.

## 4. File & Attachment Operations
- [ ] `upload_file`: Upload files directly into the Frappe File Manager (`frappe.core.doctype.file.file`) and optionally attach them to a specific document.
- [ ] `download_file`: Fetch the raw content of an uploaded file.
- [ ] `list_attachments`: Given a `doctype` and `name`, list all attached files and their URLs.

## 5. Background Jobs (RQ) & Scheduling
- [ ] `enqueue_job`: A tool to manually trigger heavy background tasks via `frappe.enqueue`.
- [ ] `get_queue_status`: Read from `RQ` to inspect the `default`, `short`, and `long` queues. View failed jobs or currently executing workers.
- [ ] `manage_scheduled_jobs`: Read and trigger Scheduled Job Types (Cron jobs) manually to test nightly/weekly processes.

## 6. Output & Printing
- [ ] `generate_pdf`: Use `frappe.get_print(..., as_pdf=True)` to generate and return a PDF representation of a document for the user.
- [ ] `get_print_html`: Retrieve the rendered HTML for a document given a specific Print Format.
- [ ] `create_print_format`: Generate Jinja templates for Custom Print Formats directly.

## 7. Security & User Management
- [ ] `assign_role`: A tool to assign or remove roles from a User (`frappe.core.doctype.user.user.add_role`).
- [ ] `manage_user_permissions`: Add or remove User Permissions for row-level security.
- [ ] `clear_user_session`: Terminate a specific user's login session (`frappe.sessions.clear_sessions`).

## 8. Development & Testing
- [ ] `manage_server_scripts`: A specialized code-editor-style tool to fetch, edit, and save `Server Script` and `Client Script` DocTypes seamlessly, with syntax verification.
- [ ] `run_frappe_tests`: Trigger `frappe.test_runner.main()` for a specific App or DocType and parse the test output to return to the AI for TDD workflows.
- [ ] `export_fixtures`: Automatically trigger `bench export-fixtures` for a specific app and commit the changes to track configuration.

## 9. Translation Management
- [ ] `get_translations`: Fetch translation strings for a target language.
- [ ] `add_translation`: Add new translation key-value pairs (`frappe.translate`) to support localization natively through the AI.

---
**How to implement these:**
Each of these checklist items will require a new Python function registered in `server.py` using the `@mcp.tool()` decorator. Many of these can utilize the internal API wrappers found in `frappe/client.py`, `frappe/handler.py`, and `frappe/commands/` as inspiration.
