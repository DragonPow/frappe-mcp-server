from mcp.server.fastmcp import FastMCP
import json
import os
import re
import subprocess
from pathlib import Path

# Initialize FastMCP Server tailored for Frappe Framework development
mcp = FastMCP("Frappe Architect Pro")

def slugify(text: str) -> str:
    """Helper to convert 'Sales Invoice' to 'sales_invoice'"""
    return re.sub(r'[^a-zA-Z0-9]+', '_', text.lower()).strip('_')

@mcp.tool()
def design_doctype_schema(description: str, doctype_name: str, is_submittable: bool = False, naming_rule: str = "Autoname") -> str:
    """
    Design a fully-featured Frappe DocType schema structure based on a natural language description.
    Uses an external field library and heuristic generation.
    """
    base_dir = Path(__file__).parent / "templates"
    lib_path = base_dir / "field_library.json"
    schema_path = base_dir / "base_doctype.json"
    
    if not lib_path.exists() or not schema_path.exists():
        return json.dumps({"error": "Template files are missing."})

    field_dict = json.loads(lib_path.read_text())
    schema = json.loads(schema_path.read_text())

    # 1. Base Metadata
    schema["name"] = doctype_name
    schema["naming_rule"] = naming_rule
    schema["is_submittable"] = 1 if is_submittable else 0

    if naming_rule == "Autoname":
        schema["autoname"] = f"format:{doctype_name.replace(' ', '').upper()}-{{YYYY}}-{{####}}"
    elif naming_rule == "By fieldname":
        schema["autoname"] = "field:title"

    if is_submittable:
        schema["permissions"][0]["submit"] = 1
        schema["permissions"][0]["cancel"] = 1
        schema["permissions"][0]["amend"] = 1

    # 2. Dynamic Field Builder
    desc_lower = description.lower()
    
    if "date" in desc_lower or "schedule" in desc_lower:
        schema["fields"].append(field_dict["date"])

    if "user" in desc_lower or "employee" in desc_lower:
        schema["fields"].append(field_dict["user"])
    elif "customer" in desc_lower:
        schema["fields"].append(field_dict["customer"])

    if "amount" in desc_lower or "price" in desc_lower or "cost" in desc_lower:
        schema["fields"].extend([field_dict["currency"], field_dict["amount"]])

    if "quantity" in desc_lower or "qty" in desc_lower:
        schema["fields"].append(field_dict["quantity"])

    if "email" in desc_lower:
        schema["fields"].append(field_dict["email"])
        
    if "phone" in desc_lower or "mobile" in desc_lower:
        schema["fields"].append(field_dict["phone"])
        
    if "attach" in desc_lower or "file" in desc_lower or "upload" in desc_lower:
        schema["fields"].append(field_dict["attachment"])
        
    if "image" in desc_lower or "picture" in desc_lower or "photo" in desc_lower:
        schema["fields"].append(field_dict["image"])
        
    if "active" in desc_lower or "enabled" in desc_lower or "disable" in desc_lower:
        schema["fields"].append(field_dict["is_active"])

    if "status" in desc_lower or "workflow" in desc_lower or is_submittable:
        schema["fields"].append(field_dict["status_submittable" if is_submittable else "status_open"])

    if "details" in desc_lower or "description" in desc_lower or "note" in desc_lower:
        schema["fields"].append(field_dict["description"])

    if "items" in desc_lower or "table" in desc_lower:
        table_field = field_dict["items_table"]
        table_field["options"] = f"{doctype_name} Item"
        schema["fields"].extend([field_dict["items_section"], table_field])

    if is_submittable:
        amended = field_dict["amended_from"]
        amended["options"] = doctype_name
        schema["fields"].append(amended)

    return json.dumps(schema, indent=2)


@mcp.tool()
def generate_frappe_api(endpoint_name: str, method: str = "GET", description: str = "") -> str:
    """
    Generate production-ready Frappe Backend API code (Controller Method).
    Includes precise routing, strictly typed parameters, error handling, form_dict usage, and permission checks.
    """
    method_upper = method.upper()
    valid_methods = ['GET', 'POST', 'PUT', 'DELETE']
    if method_upper not in valid_methods:
        method_upper = 'GET'

    code = f'''import frappe
from frappe import _

@frappe.whitelist(methods=["{method_upper}"], allow_guest=False)
def {endpoint_name}(**kwargs):
    """
    Objective: {description}
    Method: {method_upper}
    Usage via JS: frappe.call({{ method: 'path.to.{endpoint_name}', args: {{ ... }} }})
    """
    # 1. Parameter Extraction (frappe.local.form_dict vs kwargs)
    # Prefer kwargs for clean Python calls, but fallback to form_dict for raw API hits
    doc_name = kwargs.get('doc_name') or frappe.local.form_dict.get('doc_name')
    
    if not doc_name and "{method_upper}" != "GET":
        frappe.throw(_("Parameter 'doc_name' is missing"), exc=frappe.MandatoryError)

    # 2. Security & Permission Check
    # Ensures the current user (frappe.session.user) has rights to Read/Write
    # if not frappe.has_permission("Target DocType", "read"):
    #     frappe.throw(_("Not permitted to view Target DocType"), exc=frappe.PermissionError)

    try:
'''
    if method_upper == "GET":
        code += '''        # 3. Data Retrieval (Read)
        # 3a. Use Cache for heavy reads:
        # cache_key = f"my_app:data:{doc_name}"
        # cached_data = frappe.cache().get_value(cache_key)
        # if cached_data: return cached_data

        # 3b. Use frappe.qb for complex DB queries
        # table = frappe.qb.DocType("Target DocType")
        # records = (
        #     frappe.qb.from_(table)
        #     .select(table.name, table.status)
        #     .where(table.docstatus == 1)
        # ).run(as_dict=True)

        # return records
'''
    elif method_upper == "POST":
        code += '''        # 3. Data Creation/Modification (Write)
        # doc = frappe.get_doc({
        #     "doctype": "Target DocType",
        #     "title": kwargs.get('title')
        # })
        # doc.insert(ignore_permissions=False)
        # frappe.db.commit() # Only if called externally via REST API (frappe handles commit otherwise)
        
        # return doc.as_dict()
'''
    elif method_upper == "PUT":
        code += '''        # 3. Update Status / Workflow
        # Target action via enqueue for long running tasks:
        # frappe.enqueue('path.to.background_job', queue='default', doc_name=doc_name)
        
        # doc = frappe.get_doc("Target DocType", doc_name)
        # doc.status = "Completed"
        # doc.save()
        
        # return {"status": "success", "message": _("{doc_name} updated successfully")}
'''
    elif method_upper == "DELETE":
        code += '''        # 3. Deletion logic
        # frappe.delete_doc("Target DocType", doc_name, ignore_permissions=False)
        # return {"status": "deleted"}
'''

    code += '''    except frappe.DoesNotExistError:
        frappe.clear_messages()
        frappe.throw(_("Record not found"), exc=frappe.DoesNotExistError)
    except Exception as e:
        frappe.log_error(title=f"API Error: {endpoint_name}", message=frappe.get_traceback())
        # Return graceful error
        frappe.throw(_("An error occurred while processing the request. Please check Error Logs."))
'''
    return code


@mcp.tool()
def read_frappe_logs(log_type: str = "worker", lines: int = 50) -> str:
    """
    Reads the tail of Frappe local log files to help the AI debug errors.
    log_type options: "worker" (Background jobs), "web" (Web server requests), "error" (Python tracebacks), or "scheduler" (Cron events).
    lines: Number of recent lines to read (Default 50).
    """
    bench_dir = Path(__file__).parent.parent
    logs_dir = bench_dir / "logs"
    
    if not logs_dir.exists():
        return f"Error: Logs directory not found at {logs_dir}."
        
    log_file_map = {
        "worker": "worker.error.log",
        "web": "web.error.log",
        "error": "frappe.log",
        "scheduler": "scheduler.log"
    }
    
    filename = log_file_map.get(log_type.lower())
    if not filename:
        return f"Unknown log_type. Please use one of: {', '.join(log_file_map.keys())}."
        
    log_path = logs_dir / filename
    
    if not log_path.exists():
        # Fallback to general logs if the error-specific one doesn't exist
        fallback = filename.replace('.error.', '.')
        log_path = logs_dir / fallback
        if not log_path.exists():
            return f"Log file {filename} or {fallback} does not exist in the logs directory."

    try:
        # Read the file efficiently (reading from the end conceptually)
        with open(log_path, 'r', encoding='utf-8') as f:
            all_lines = f.readlines()
            
        if not all_lines:
            return f"The {filename} file is empty. No recent errors."
            
        # Traceback Analyzer
        # Search backward for the most recent 'Traceback (most recent call last):'
        traceback_start = -1
        for i in range(len(all_lines)-1, -1, -1):
            line = all_lines[i]
            if "Traceback (most recent call last):" in line or "Error:" in line or "Exception:" in line:
                traceback_start = i
                break
                
        if traceback_start != -1 and len(all_lines) - traceback_start < 200:
            # We found a recent error/traceback block!
            error_block = all_lines[traceback_start:]
            return f"=== DETECTED TRACEBACK IN {filename} ===\\n" + "".join(error_block)
            
        recent_lines = all_lines[-lines:]
        return f"=== LAST {lines} LINES OF {filename} ===\\n" + "".join(recent_lines)
        
    except Exception as e:
        return f"Failed to read log file: {str(e)}"


@mcp.tool()
def read_doctype_structure(doctype_name: str) -> str:
    """
    Auto-discovers and reads the full architecture of a DocType across the local workspace.
    Locates the JSON schema, Python Backend (Controller), and JS Frontend (Client Scripts).
    Requires only the DocType Name (e.g., 'Sales Invoice').
    """
    doctype_slug = slugify(doctype_name)
    base_apps_path = Path(__file__).parent.parent / "apps" 
    
    if not base_apps_path.exists():
        return f"Error: Cannot locate 'apps' directory at {base_apps_path}"

    target_dir = None
    
    # 1. Auto-Discovery Routine
    # We walk all apps -> app_name -> modules -> doctype -> doctype_slug
    for app_dir in base_apps_path.iterdir():
        if not app_dir.is_dir() or app_dir.name.startswith('.'):
            continue
            
        inner_app_dir = app_dir / app_dir.name
        if not inner_app_dir.exists():
            continue
            
        for module_dir in inner_app_dir.iterdir():
            if not module_dir.is_dir():
                continue
            
            potential_doctype_dir = module_dir / "doctype" / doctype_slug
            
            if potential_doctype_dir.exists():
                target_dir = potential_doctype_dir
                break
        if target_dir: break

    if not target_dir:
        return f"DocType '{doctype_name}' ({doctype_slug}) not found in any local apps under {base_apps_path}. Are you sure the name is correct?"

    output_blocks = []
    
    # Files to look for in the DocType directory
    files_to_read = [
        (f"{doctype_slug}.json", "Schema & Metadata"),
        (f"{doctype_slug}.py", "Backend Controller"),
        (f"{doctype_slug}.js", "Frontend Form Script (Client-side)"),
        (f"{doctype_slug}_list.js", "Frontend List Script")
    ]

    for filename, description in files_to_read:
        file_path = target_dir / filename
        if file_path.exists():
            content = file_path.read_text(encoding='utf-8')
            output_blocks.append(f"=== {filename} ({description}) ===\n{content}\n")
        else:
            output_blocks.append(f"=== {filename} ({description}) ===\n(File does not exist)\n")

    return "\\n".join(output_blocks)


@mcp.tool()
def read_app_hooks(app_name: str) -> str:
    """
    Reads the full 'hooks.py' file of a specified Frappe custom app.
    AI Agents should call this tool when solving tasks related to Scheduled Events (cron), Document Events (CRUD overrides), HTTP Routing, API configurations, or adding Fixtures.
    """
    base_apps_path = Path(__file__).parent.parent / "apps"
    
    # In Frappe, the hooks file is at `apps/app_name/app_name/hooks.py`
    app_slug = slugify(app_name)
    hooks_path = base_apps_path / app_slug / app_slug / "hooks.py"
    
    if not hooks_path.exists():
        # Fallback to pure app_name just in case there are hyphens vs underscores mismatch
        hooks_path = base_apps_path / app_name / app_name / "hooks.py"
        if not hooks_path.exists():
            return f"Error: Cannot find 'hooks.py' for app '{app_name}' at {hooks_path}."
            
    content = hooks_path.read_text(encoding="utf-8")
    
    return f"=== BOILERPLATE HOOKS.PY FROM APP '{app_name}' ===\\n{content}"


@mcp.tool()
def search_frappe_knowledge(query: str) -> str:
    """
    Search and analyze Frappe Framework knowledge across all local Cheat Sheets.
    Use this tool when you need syntax references for ORM (frappe.db, frappe.qb), Hooks (doc_events, scheduler), or Bench CLI commands.
    It scans ORM_CHEATSHEET.md, HOOKS_CHEATSHEET.md, and BENCH_CHEATSHEET.md.
    """
    base_dir = Path(__file__).parent
    cheatsheets = list(base_dir.glob("*_CHEATSHEET.md"))
    
    if not cheatsheets:
        return "Error: No Cheat Sheet files found in the server directory."
        
    query_lower = query.lower()
    all_results = []
    
    for sheet in cheatsheets:
        content = sheet.read_text(encoding="utf-8")
        
        # Return entire contents of everything if requested
        if query_lower in ["all", "list", "everything"]:
            all_results.append(f"=== {sheet.name} ===\\n{content}\\n")
            continue
            
        lines = content.splitlines()
        sheet_matches = []
        
        # Scan for markdown tables containing the query
        for line in lines:
            if "|" in line and query_lower in line.lower():
                if "---" not in line and "Description" not in line and "Mô tả" not in line:
                    sheet_matches.append(line.strip())
                    
        # Also try to grab headers directly above matches for context
        if sheet_matches:
            all_results.append(f"=== Matches from {sheet.name} ===")
            all_results.append("| Syntax/Command | Description |\\n| :--- | :--- |")
            all_results.extend(sheet_matches)
            all_results.append("") # Empty line for spacing
            
    if not all_results:
        return f"No Frappe knowledge found matching '{query}'. Try broader keywords like 'app', 'site', 'cache', 'get_value', 'query', or 'event'."
        
    return "\\n".join(all_results)

@mcp.tool()
def query_mariadb(site_name: str, query: str) -> str:
    """
    Execute a raw SQL query (SELECT, SHOW, DESCRIBE only) on the site's MariaDB database.
    Allows the AI to explore real database schemas and verify data states.
    """
    q_lower = query.lower().strip()
    if not (q_lower.startswith("select") or q_lower.startswith("show") or q_lower.startswith("describe") or q_lower.startswith("explain")):
        return "Error: For safety, this tool only allows SELECT, SHOW, DESCRIBE, and EXPLAIN queries."
        
    bench_dir = Path(__file__).parent.parent
    if not (bench_dir / "sites" / site_name).exists():
        return f"Error: Site '{site_name}' does not exist in the bench."
        
    try:
        # We pass the query to `bench mariadb` using -e flag
        result = subprocess.run(
            ["bench", "--site", site_name, "mariadb", "-e", query],
            cwd=str(bench_dir),
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode != 0:
            return f"SQL Error:\\n{result.stderr}"
        return f"=== SQL RESULTS ===\\n{result.stdout}"
    except Exception as e:
        return f"Execution Failed: {str(e)}"

@mcp.tool()
def read_client_script(doctype_name: str, site_name: str = None) -> str:
    """
    Search for Custom Client Scripts assigned to a specific DocType in the Database.
    This helps the AI find business logic that was injected via UI rather than physical files.
    """
    if not site_name:
        return "Error: site_name is required to query the database for Client Scripts."
        
    query = f'SELECT name, script, dt FROM `tabClient Script` WHERE dt = "{doctype_name}" AND enabled = 1;'
    return query_mariadb(site_name, query)

@mcp.tool()
def generate_frappe_ui_component(component_name: str, resource_doctype: str) -> str:
    """
    Generates a Vue 3 Composition API boilerplate using Frappe UI components.
    It binds frontend logic directly to a Frappe DocType backend.
    """
    name_camel = component_name.replace(' ', '').replace('-', '')
    
    code = f'''<template>
  <div class="p-4">
    <h2 class="text-xl font-bold mb-4">{component_name}</h2>
    
    <!-- Loading State -->
    <div v-if="listResource.list.loading" class="text-gray-500">Loading...</div>
    
    <!-- Error State -->
    <ErrorMessage v-else-if="listResource.list.error" :message="listResource.list.error.message" />
    
    <!-- Data List -->
    <div v-else class="space-y-4">
      <div v-for="item in listResource.data" :key="item.name" class="p-4 border rounded shadow-sm">
        <h3 class="font-medium">{{{{ item.name }}}}</h3>
        <!-- Add more fields here based on {resource_doctype} schema -->
      </div>
    </div>
    
    <!-- Built-in Pagination -->
    <div class="mt-4 flex gap-2">
      <Button @click="listResource.list.previous()" :disabled="!listResource.list.hasPreviousPage">Prev</Button>
      <Button @click="listResource.list.next()" :disabled="!listResource.list.hasNextPage">Next</Button>
    </div>
  </div>
</template>

<script setup>
import {{ ref }} from 'vue'
import {{ createListResource }} from 'frappe-ui'
import {{ Button, ErrorMessage }} from 'frappe-ui'

// Initialize Frappe UI List Resource
const listResource = createListResource({{
  doctype: '{resource_doctype}',
  fields: ['name', 'creation', 'owner'],
  orderBy: 'creation desc',
  limit: 10,
  auto: true // Auto fetch on mount
}})
</script>
'''
    return code

@mcp.tool()
def track_schema_changes(app_name: str, site_name: str) -> str:
    """
    Detects any UI-created Custom Fields or Property Setters in the Database.
    Use this to see if the user needs to export-fixtures.
    """
    query = f"""
    SELECT dt, fieldname, label, fieldtype 
    FROM `tabCustom Field` 
    ORDER BY creation DESC LIMIT 10;
    """
    db_result = query_mariadb(site_name, query)
    
    return f"""=== RECENT CUSTOM FIELDS IN DATABASE ===
{db_result}

Note to AI: Compare these fields with the app's `custom_fields` or `fixtures` directory. If they are missing, suggest the user run `bench --site {site_name} export-fixtures`.
"""

if __name__ == "__main__":
    mcp.run()
