frappe.listview_settings["Foodics Sync Log"] = {
	add_fields: ["status"],
	get_indicator(doc) {
		const c = { Success: "green", "Partial Success": "orange", Failed: "red", Running: "blue", Queued: "gray" };
		return [__(doc.status), c[doc.status] || "gray", "status,=," + doc.status];
	},
};
