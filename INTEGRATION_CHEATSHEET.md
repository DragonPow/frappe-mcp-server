# Frappe REST API & Integration Cheat Sheet
*Reference guide for Frappe REST endpoints. Covers the legacy V1 and modern V2 architecture.*

## 1. REST API V1 (Legacy HTTP / Default)
The standard API format that ships natively out of the box. Mapped via `frappe/api/v1.py`.
**Base URL Format:** `POST /api/method/{path}` or `GET /api/resource/{DocType}`

### V1 Endpoints (from `api/v1.py`)
| Endpoint | Method | Description & Parameters |
| :--- | :--- | :--- |
| `/api/resource/{DocType}` | GET | List documents. Params: `fields=["name"]`, `filters=[["x", "=", 1]]`, `limit_page_length=20`. |
| `/api/resource/{DocType}` | POST | Create a new document. Pass JSON body (excluding `'doctype'`). |
| `/api/resource/{DocType}/{name}` | GET | Read single doc by primary key. Returns JSON `{ "data": { ... } }`. |
| `/api/resource/{DocType}/{name}` | PUT | Update doc. Pass JSON body with fields to update. |
| `/api/resource/{DocType}/{name}` | DELETE | Delete the document. Returns HTTP 202 if successful. |
| `/api/resource/{DocType}/{name}` | POST | Run a whitelisted method attached to this specific document instance (uses `run_method`). |
| `/api/method/{app.api.method}` | POST/GET | Call a standalone Python `@frappe.whitelist` function. |
| `/api/method/login` | POST | Login endpoint. Params: `usr=email`, `pwd=password`. Returns session cookies. |
| `/api/method/logout` | POST/GET | Logout current session. |

## 2. REST API V2 (Modern strict HTTP)
The newer, stricter REST approach using standard HTTP status codes. Mapped via `frappe/api/v2.py`.
**Base URL Format:** `GET /api/v2/document/{DocType}` OR `POST /api/v2/method/{method}`

### V2 Endpoints (from `api/v2.py`)
| Endpoint | Method | Description & Parameters |
| :--- | :--- | :--- |
| `/api/v2/document/{DocType}`| GET | List docs. Params: `limit=20`, `start=0`, `fields=name,creation`, `filters={"x": 1}`. |
| `/api/v2/document/{DocType}`| POST | Create doc. Pass JSON body. Returns HTTP 201 Created and the exact new document JSON. |
| `/api/v2/document/{DocType}/{name}` | GET | Read single doc. Returns the document dictionary directly. |
| `/api/v2/document/{DocType}/{name}` | PUT/PATCH| Update doc. Returns the updated document. |
| `/api/v2/document/{DocType}/{name}` | DELETE | Delete doc. Returns HTTP 202 Accepted. |
| `/api/v2/document/{DocType}/{name}/copy` | GET | **[V2 Exclusive]** Return a clean copy of the document ready to be used as a payload for POST. |
| `/api/v2/document/{DocType}/{name}/method/{method}` | GET/POST | **[V2 Exclusive]** Execute a whitelisted method bound to a specific document instance. |
| `/api/v2/doctype/{DocType}/meta` | GET | **[V2 Exclusive]** Fetch the DocType's schema metadata. |
| `/api/v2/doctype/{DocType}/count` | GET | **[V2 Exclusive]** Get total row count for the DocType. |
| `/api/v2/method/<method>` | POST | Call standalone RPC method. |
| `/api/v2/method/<doctype>/<method>`| POST | Call Doctype Controller method (without initializing a specific document). |
| `/api/v2/method/run_doc_method` | GET/POST | Run a whitelisted method on an in-memory document JSON payload without saving it. |

## 3. Webhooks (Outgoing API)
Instead of polling, Frappe can push data out to external systems (e.g., Slack, Zapier).

**Setup in UI or `hooks.py` via Fixture:**
In `hooks.py`, you can't define webhooks natively as code. You must go to the `Webhook` DocType on the site, create the rule, and Export as Fixture.
- Trigger: Document Save / Submit.
- Condition (Python expression on eval): `doc.status == 'Approved' and doc.total > 1000`.
- Target: `https://hooks.slack.com/services/XXXX`.
- Request Data: Send JSON with dynamic Jinja variables like `{{ doc.name }} has been approved`.

## 4. Postman / External Authentication
How an external system (React/Mobile App) proves identity to Frappe.

| Auth Header Type | Header Syntax | Generation Method |
| :--- | :--- | :--- |
| **Token Auth (API Key/Secret)** | `Authorization: token api_key:api_secret` | Go to User Profile -> Settings -> API Access -> "Generate Keys". Best for server-to-server. |
| **Session Cookie (Browser)** | `Cookie: sid=[hash]; system_user=yes`| Make a request to `/api/method/login`. The server responds with `Set-Cookie`. Use for Web Apps. |
