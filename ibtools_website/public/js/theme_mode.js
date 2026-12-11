// Light/dark mode for the IBTools website, as in Churchit: the visitor's choice is kept in
// localStorage and set as data-theme on <html>, the attribute Frappe's own dark tokens key off.
// website.py inlines this file into <head> so it runs before the first paint; until a visitor
// chooses, their system setting wins.
(function () {
	var STORAGE_KEY = "ibtools-theme-mode";
	var root = document.documentElement;

	function savedMode() {
		try {
			return localStorage.getItem(STORAGE_KEY);
		} catch (e) {
			return null;
		}
	}

	function apply(mode) {
		root.setAttribute("data-theme", mode);
	}

	apply(savedMode() || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"));

	document.addEventListener("click", function (event) {
		if (!event.target.closest(".theme-switch")) return;
		var mode = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
		apply(mode);
		try {
			localStorage.setItem(STORAGE_KEY, mode);
		} catch (e) {
			// private browsing: the choice lasts for this page only
		}
	});
})();
