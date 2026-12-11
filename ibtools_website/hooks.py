app_name = "ibtools_website"
app_title = "IBTools Website"
app_publisher = "IBTools"
app_description = (
	"The main website of the IBTools organization: its vision and the suite of open-source ministry tools."
)
app_email = ""
app_license = "MIT-0"
app_logo_url = "/assets/ibtools_website/images/ibtools-mark.svg"

# Website
# -------

# Frappe's base page with the site's name in every browser tab title.
base_template = "templates/ibtools_base.html"

# "/" for visitors. A signed-in desk user still lands in the desk.
home_page = "home"

# The look: the Churchit "Order of Service" type and rules, in the IBTools palette.
web_include_css = [
	"/assets/ibtools_website/css/fonts.css",
	"/assets/ibtools_website/css/order_of_service.css",
	"/assets/ibtools_website/css/palette.css",
	"/assets/ibtools_website/css/site.css",
]
web_include_js = ["/assets/ibtools_website/js/site.js"]

website_context = {
	"favicon": "/assets/ibtools_website/images/ibtools-mark.svg",
	"splash_image": "/assets/ibtools_website/images/ibtools-mark.svg",
}

# Brand, the light/dark switch and the Tools menu, for every website page.
update_website_context = "ibtools_website.website.update_website_context"

# Installation
# ------------

# Starter content: the seven tools, the home page copy, the menu and the footer. Each is written
# only where it is still empty, so a migrate never overwrites what an editor changed in the desk.
after_install = "ibtools_website.install.after_install"
after_migrate = "ibtools_website.install.after_migrate"

# Desk
# ----

add_to_apps_screen = [
	{
		"name": "ibtools_website",
		"logo": app_logo_url,
		"title": "IBTools Website",
		"route": "/desk/ibtools-app",
		"has_permission": "frappe.permissions.is_system_user",
	}
]
