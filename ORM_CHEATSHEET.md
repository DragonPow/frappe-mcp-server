# Frappe ORM & Database API Cheat Sheet
*Reference guide for Frappe's Object Relational Mapping (ORM) and Database methods.*

## 1. Document Manipulation (`frappe.get_doc` / Document Class)
Use these when you need to trigger application logic, validations, and controller methods (`validate`, `on_update`). This is heavier than direct DB writes.
**Source References:** `apps/frappe/frappe/model/document.py`

| Syntax & Kwargs | Description |
| :--- | :--- |
| `doc = frappe.get_doc(doctype, name)` | Load a document into memory by its primary key (name). |
| `doc = frappe.get_doc(doctype, name, for_update=True)`| **[Advanced]** Locks the row in MariaDB (`SELECT ... FOR UPDATE`) until transaction commits. |
| `doc = frappe.new_doc(doctype)` | Initialize a new, unsaved document instance. |
| `doc.insert(ignore_permissions=True, ignore_if_duplicate=True, ignore_mandatory=True)` | Save a new document to the DB for the first time. Hidden kwargs bypass specific validations. |
| `doc.save(ignore_permissions=True, ignore_version=True)` | Update an existing document. `ignore_version` prevents creating a new row in `Version` tracking. |
| `doc.delete()` | Delete the document and trigger `on_trash` events. |
| `doc.submit()` | Submit a Submittable document (changes `docstatus` from 0 to 1). |
| `doc.cancel()` | Cancel a Submittable document (changes `docstatus` from 1 to 2). |
| `doc.append("child_table_fieldname", {"field": "val"})` | Add a new row to a child table without saving yet. |

## 2. Direct Database Reads (`frappe.db`)
Use these for fast data retrieval. They bypass Document logic and fetch directly from MariaDB.
**Source References:** `apps/frappe/frappe/database/database.py`

| Syntax & Kwargs | Description |
| :--- | :--- |
| `frappe.db.get_value(doctype, filters, fieldname, for_update=True)` | Extract single value. `for_update` acts as a DB lock for concurrency. |
| `frappe.db.get_value(..., pluck=True)` | **[Advanced]** Return just the plain single value instead of a nested struct. |
| `frappe.db.get_value(..., cache=True)` | Fetch from Local Memory/Redis Cache before hitting MariaDB. |
| `frappe.db.get_all(doctype, filters={...}, fields=["*"])` | Fetch multiple records as a list of Dicts. **Bypasses permissions**. |
| `frappe.db.get_list(doctype, filters={...}, fields=["*"])` | Fetch multiple records, but **applies User Permissions**. Slower than `get_all`. |
| `frappe.db.exists(doctype, name_or_filters)` | Returns the `name` if the record exists, otherwise `None`. Extremely fast check. |
| `frappe.db.count(doctype, filters={...})` | Return integer count of matching records. |
| `frappe.db.sql("SELECT * FROM tabUser", as_dict=True)` | Execute Raw SQL query (Dangerous! Prefer `frappe.qb` instead). |

## 3. Direct Database Writes (`frappe.db`)
Use for bulk updates or minor background writes. Does NOT trigger `on_update` or Validation!
**Source References:** `apps/frappe/frappe/database/database.py`

| Syntax | Description |
| :--- | :--- |
| `frappe.db.set_value(doctype, name, fieldname, value)` | Instantly update a single field in the DB. Extremely useful for status updates. |
| `frappe.db.commit()` | Commit current transaction explicitly. (Usually Frappe auto-commits at the end of a web request). |
| `frappe.db.rollback()` | Undo changes in the current transaction. |

## 4. Query Builder (`frappe.qb`) - Modern DB Operations
The recommended way to construct complex SQL queries safely.

| Syntax | Description |
| :--- | :--- |
| `frappe.qb.DocType("User")` | Initialize a table reference variable (e.g., `user = frappe.qb.DocType("User")`). |
| `frappe.qb.from_(user).select(user.name).run()` | Basic Select. Equivalent to `SELECT name FROM tabUser`. |
| `frappe.qb.from_(user).where(user.enabled == 1)` | Add a basic WHERE clause. |
| `frappe.qb.from_(user).inner_join(role).on(...)` | INNER JOIN syntax with another table. |
| `query.run(as_dict=True)` | Execute the Query Builder object and return results as Python Dictionaries. |

### Query Builder Functions Context
Use `from frappe.query_builder.functions import Sum, Count, Max` for aggregations.
