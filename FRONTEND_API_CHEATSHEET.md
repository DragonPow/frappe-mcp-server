# Frappe Client (Browser JS) API Cheat Sheet

*Reference guide for Frappe's frontend Javascript APIs: Forms, Dialogs, Messages, and REST calls.*

## 1. Dialogs & Messages (`frappe.ui`)
Display popups and messages to the user.
**Source References:** `apps/frappe/frappe/public/js/frappe/ui/messages.js`, `apps/frappe/frappe/public/js/frappe/ui/dialog.js`

| Method | Description |
| :--- | :--- |
| `frappe.msgprint("Error text")` | Triggers a popup message. |
| `frappe.msgprint({ message, title, indicator: "red", primary_action: { label, action() } })` | **[Advanced]** Render a message with an action button and specific color block. |
| `frappe.show_alert("Saved!", 5)` | Shows a toast notification at the bottom right for 5 seconds. Alias: `frappe.toast`. |
| `frappe.confirm("Are you sure?", () => { /* yes */ }, () => { /* no */ })` | Ask for confirmation. |
| `frappe.prompt(fields, (values) => { ... }, "Title", "Submit")` | Simple dialog with an array of fields (like `[{fieldname:"reason", fieldtype:"Data"}]`). |
| `frappe.show_progress("Task", 10, 100, "Processing...", true)` | Renders a progress bar modal. |

**Advanced Frappe Dialog:**
```javascript
let d = new frappe.ui.Dialog({
    title: 'Enter details',
    size: 'small', // small, large, extra-large
    fields: [
        { label: 'First Name', fieldname: 'first_name', fieldtype: 'Data' },
        { label: 'Age', fieldname: 'age', fieldtype: 'Int' }
    ],
    primary_action_label: 'Submit',
    primary_action(values) {
        console.log(values);
        d.hide(); // Hide manually when done
    }
});

// Advanced API
d.set_value("first_name", "John");
d.add_custom_action("Secondary Button", () => console.log("clicked"));
d.show();
```

## 2. Form API (`frm`)
Manipulating the currently open Document Form (Client Scripts mostly context).
**Source References:** `apps/frappe/frappe/public/js/frappe/form/form.js`

| Method | Description |
| :--- | :--- |
| `frm.set_value('fieldname', 'value')` | Safely change a field value. Triggers `on_change` events. |
| `frm.set_df_property('fieldname', 'hidden', 1)` | Change Document Field metadata dynamically (hide, block, mandate). |
| `frm.add_custom_button('Print Label', () => { ... }, 'Actions')` | Add a button to the top-right toolbar, within the "Actions" dropdown group. |
| `frm.clear_custom_buttons()` | Remove added custom buttons (useful inside `refresh`). |
| `frm.save('Submit', () => { console.log('Saved'); }, btn_element, on_error)` | **[Advanced]** Manually trigger a form save/submit with success callbacks. |
| `frm.is_new()` | Returns boolean. True if document has not yet been saved. |
| `frm.is_dirty()` | Returns boolean. True if form has unsaved modifications. |
| `frm.set_query('item_code', () => { return { filters: { item_group: 'Hardware' } } })` | Filter Link field drop-downs dynamically. |

## 3. UI State Management (Hide, Read-Only, Mandatory)
Control how fields look dynamically based on other fields.

| Syntax | Description |
| :--- | :--- |
| `frm.set_df_property('field', 'hidden', 1)` | Hide a field on the form. (0 to show). |
| `frm.set_df_property('field', 'read_only', 1)` | Make a field read-only. (0 to allow typing). |
| `frm.set_df_property('field', 'reqd', 1)` | Make a field mandatory (Red star). (0 to make optional). |
| `frm.toggle_display('field', is_true)` | Best shorthand for hiding/showing fields cleanly. |
| `frm.toggle_enable('field', is_true)` | Best shorthand for making fields read-only or writable. |
| `frm.toggle_reqd('field', is_true)` | Best shorthand for toggling mandatory status. |

## 4. Child Table Manipulation (Grid API)
Use prefix `[table_fieldname]_add` or specify table events in a separate `frappe.ui.form.on` call.

| Syntax | Description |
| :--- | :--- |
| `frappe.ui.form.on("Child DocType", { ... })` | Listen to events specifically on the rows of a Child Table. (e.g., `amount: function(frm, cdt, cdn)`). |
| `let row = frm.add_child("table_fieldname")` | Add a new blank row to the table in memory. |
| `frappe.model.set_value(cdt, cdn, "field", "V")`| Change a value inside a specific row of a child table. (cdt = Row DocType, cdn = Row Name). |
| `frm.refresh_field("table_fieldname")` | Force Frappe to redraw the table visually after you manipulated data via code above. |

## 5. Server Interaction (`frappe.call`)
Calling Python Whitelisted functions.

| Snippet | Description |
| :--- | :--- |
| `frappe.call({ method: "app.api.ping", args: { "x": 1 }, callback: function(r){ console.log(r.message); } })` | Basic RPC call. Note returns `.message`. |
| `frappe.db.get_value("Item", "ITM-001", "item_name", (r) => { ... })` | Client wrapper to fetch a single value quickly. |
| `frappe.db.set_value("Item", "ITM-001", "item_group", "Hardware")` | Client wrapper to update a value quickly. |
| `frappe.client.insert({ doctype: "Task", subject: "Review code" })` | Insert a new document from UI securely. |

## 6. Routing & Environment
| Snippet | Description |
| :--- | :--- |
| `frappe.set_route("Form", "Sales Invoice", "SINV-001")` | Change URL and navigate to a specific form or page via JS. |
| `frappe.session.user` | Get the current logged-in user email. |
