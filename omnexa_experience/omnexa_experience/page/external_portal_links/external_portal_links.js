frappe.pages["external_portal_links"].on_page_load = function (wrapper) {
	var page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("External Portal Links"),
		single_column: true,
	});

	frappe.call({
		method: "omnexa_experience.omnexa_experience.external_portal_links.get_external_portal_links",
		callback: function (r) {
			var links = (r.message || []).filter(function (l) {
				return l.is_active;
			});
			var html = '<div class="row">';
			if (!links.length) {
				html += '<div class="col-xs-12"><p class="text-muted">' + __("No external portal links available for your roles.") + "</p></div>";
			}
			links.forEach(function (l) {
				html +=
					'<div class="col-sm-6 col-md-4" style="margin-bottom:15px">' +
					'<div class="panel panel-default"><div class="panel-body">' +
					'<h4>' + frappe.utils.escape_html(l.portal_title || l.app_name || l.name) + "</h4>" +
					'<p class="text-muted">' + frappe.utils.escape_html(l.app_name || "") + "</p>" +
					(l.description ? "<p>" + frappe.utils.escape_html(l.description) + "</p>" : "") +
					'<a class="btn btn-primary btn-sm" target="' + (l.open_in_new_tab ? "_blank" : "_self") + '" href="' + frappe.utils.escape_html(l.external_url || "#") + '">' +
					__("Open Portal") + "</a></div></div></div>";
			});
			html += "</div>";
			$(page.body).html(html);
		},
	});
};
