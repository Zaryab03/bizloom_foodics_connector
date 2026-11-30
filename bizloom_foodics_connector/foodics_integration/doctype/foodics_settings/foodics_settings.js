frappe.ui.form.on("Foodics Settings", {
	refresh(frm) {
		if (frm.is_new()) return;
		const run = (label, method, args) => () =>
			frm.call({ doc: frm.doc, method, args: args || {}, freeze: true, freeze_message: __(label) }).then((r) => {
				const m = r.message || {};
				frappe.show_alert({ message: m.message || __("Done"), indicator: m.ok === false ? "red" : "green" }, 7);
				frm.reload_doc();
			});

		if (frm.is_dirty()) return; // actions run against saved settings only
		frm.add_custom_button(__("Test Connection"), run("Testing connection...", "test_connection"), __("Actions"));
		frm.add_custom_button(__("Fetch Branches"), run("Queueing...", "fetch_branches"), __("Actions"));
		frm.add_custom_button(__("Fetch Products"), run("Queueing...", "fetch_products"), __("Actions"));
		frm.add_custom_button(__("Sync Sales"), run("Queueing...", "sync_sales"), __("Actions"));
		frm.add_custom_button(__("View Logs"), () => frappe.set_route("List", "Foodics Sync Log"), __("Actions"));
	},
});
