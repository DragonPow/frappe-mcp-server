# Frappe MCP Server

A Model Context Protocol (MCP) server designed to supercharge AI assistants with deep, framework-level understanding of Frappe and ERPNext. This server provides AI agents with read/write capabilities, codebase navigation, documentation retrieval, and direct interaction with Frappe's architecture.

## Features

- **Read & Write Access:** Safely read from and write to Frappe DocTypes via the standard REST API.
- **Deep Source Analysis:** Access comprehensive, source-backed cheat sheets detailing advanced APIs, hidden kwargs, and internal methods for:
  - ORM & Database interactions (`ORM_CHEATSHEET.md`)
  - REST & Webhook integrations (`INTEGRATION_CHEATSHEET.md`)
  - Application Hooks & Background Jobs (`HOOKS_CHEATSHEET.md`)
  - Core Utilities (Email, Cache, Logging) (`UTILITIES_CHEATSHEET.md`)
  - Frontend JS API & UI Dialogs (`FRONTEND_API_CHEATSHEET.md`)
  - Advanced Bench CLI commands (`BENCH_CHEATSHEET.md`)
- **Direct App Interaction:** Explore the Frappe Bench directory structure, read specific application configurations, and browse through custom apps.
- **Built for AI:** Engineered specifically as an MCP server, standardizing how LLMs communicate with Frappe deployments.

## Prerequisites

- Python 3.10+
- A running Frappe Bench environment with your site accessible.
- API keys (API Key & API Secret) generated for a user with appropriate permissions on your Frappe site.

## Installation

1. Create a `frappe-mcp-server` directory (e.g., inside your `frappe-bench` directory or standalone).
2. Clone this repository or copy the server files into the directory.
3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Server

Since this is an MCP server, it is meant to be run by an MCP client (such as Claude Desktop or other compatible AI agents).

Example command to start the server:
```bash
python server.py
```
*Note: Make sure to configure your MCP client with the path to the python interpreter that has the required dependencies.*

## Server Configuration

The MCP client needs to be configured to pass the appropriate environment variables or arguments for the MCP server to hit your Frappe site.

Typically, the AI agent will ask you for or require the following environment variables to communicate with your Frappe site properly:
- `FRAPPE_URL`: Your site URL (e.g., `http://my-site.localhost:8000`)
- `FRAPPE_API_KEY`: The API Key generated for a user.
- `FRAPPE_API_SECRET`: The API Secret generated for that user.

*Note: How these are passed depends entirely on the MCP client you are using.*

## Available Resources & Knowledge Base

The server exposes the following cheat sheets as resources to the AI, allowing it to "deep dive" into Frappe's architecture:

- `ORM_CHEATSHEET`: Internal Database and Document wrapper functions (e.g., `frappe.get_doc`, `frappe.db.get_all`).
- `HOOKS_CHEATSHEET`: Core hooks, background workers scheduling, and document events structure.
- `FRONTEND_API_CHEATSHEET`: Frappe Client JS APIs including `frappe.ui.Dialog`, `frm`, and client scripts.
- `UTILITIES_CHEATSHEET`: Caching logic, background job dispatch (`enqueue`), and email utilities.
- `INTEGRATION_CHEATSHEET`: Full specification of REST API v1 & v2 endpoints.
- `BENCH_CHEATSHEET`: Advanced Bench CLI commands for system management.

## Contributing

Contributions are welcome! If you discover undocumented Frappe features or want to add support for newer Frappe versions, feel free to open a Pull Request.

## License

MIT License. See standard terms for details.
