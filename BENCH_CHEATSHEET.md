# Bench command Cheat Sheet

*Reference guide for advanced and undocumented `bench` CLI commands.*
**Source References:** `apps/frappe/frappe/commands/site.py`, `apps/frappe/frappe/commands/utils.py`

## 1. Database & Schema Operations
Commands for direct database analysis and modification.

| Command | Description |
| :--- | :--- |
| `bench --site [site] describe-database-table --doctype [DocType]` | Describes table schema, indexes, and total record count. Unearths cardinality if `--column` is passed. |
| `bench --site [site] transform-database --table [table_name] --engine [Storage Engine] --row_format [COMPACT]` | Modifies MariaDB table storage engine and row format. Pass `all` to convert all tables. |
| `bench --site [site] add-database-index --doctype [DocType] --column [fieldname]` | Forcefully adds a MySQL index to a column and persists it in property setter. |
| `bench --site [site] reset-perms` | Resets permissions for all custom-free DocTypes to factory defaults. |

## 2. Advanced Site Management
Commands for manipulating the site state, users, and files.

| Command | Description |
| :--- | :--- |
| `bench --site [site] destroy-all-sessions --reason "Maintenance"` | Logs out all active users from the site immediately. |
| `bench --site [site] disable-user [email]` | Quickly disable a user's account from the CLI. |
| `bench --site [site] add-system-manager [email] --first-name [X]` | Bypass UI to create a new System Manager. Requires `--password`. |
| `bench --site [site] reinstall --yes` | Wipes the entire database array and starts fresh. Data loss is permanent. |
| `bench --site [site] partial-restore [path_to_sql]` | Restores a partial backup (only specific tables), avoiding full database overwrite. |

## 3. Development & Debugging
Useful tricks for local App development.

| Command | Description |
| :--- | :--- |
| `bench --site [site] execute [python_dot_path_method] --args "[1, 2]" --kwargs "{'x': 1}"` | Executes any Python function in the Frappe environment. Use `--profile` to see cProfile stats. |
| `bench --site [site] console --autoreload` | Open an interactive generic Python shell. `--autoreload` auto-applies code changes without restarting the console! |
| `bench --site [site] export-doc [doctype] [name]` | Exports a specific database document into a modular `.csv` or `.json` structure for Git. |
| `bench --site [site] export-fixtures --app [app_name]` | Dump custom fields, property setters, and configured fixtures to `[app]/fixtures/`. |
| `bench --site [site] show-config --format json` | Dumps the parsed compilation of `common_site_config.json` and `site_config.json` into STDOUT. |
| `bench build --app [app_name] --save-metafiles` | Compiles JS/CSS assets. `--save-metafiles` stores `esbuild` data to analyze bundle size. |

## 4. Environment Information
| Command | Description |
| :--- | :--- |
| `bench --site [site] list-apps --format json` | Output all installed apps for the current site in parseable JSON or text format. |
