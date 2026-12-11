// Copyright (c) 2026, IBTools and contributors
// License: MIT-0. See LICENSE
//
// The IBTools website's script: the current page in the navbar, and the turntable of tools on
// the home page. Plain JavaScript, no build step: Frappe's website bundle has no module loader.

(function () {
	"use strict";

	var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

	// ---- The current page in the navbar ---------------------------------------------------------

	function trimPath(path) {
		return path.replace(/\/+$/, "") || "/";
	}

	function markCurrentPage() {
		var here = trimPath(location.pathname);
		if (here === "/home") here = "/";
		document.querySelectorAll(".navbar .navbar-nav > .nav-item").forEach(function (item) {
			var current = Array.prototype.some.call(item.querySelectorAll("a[href]"), function (link) {
				var href = link.getAttribute("href");
				if (!href || href.charAt(0) === "#") return false;
				var url = new URL(href, location.origin);
				if (url.origin !== location.origin) return false;
				var path = trimPath(url.pathname);
				return path === "/" ? here === "/" : here === path || here.indexOf(path + "/") === 0;
			});
			if (!current) return;
			// Not "active": Frappe's own make_navbar_active() clears that after this runs, and marks
			// only an exact match of an item's first link, so never the Tools menu.
			item.classList.add("ibt-current");
			var link = item.querySelector(":scope > .nav-link");
			if (link) link.setAttribute("aria-current", "page");
		});
	}

	// ---- The turntable --------------------------------------------------------------------------
	//
	// Every tool sits on a ring seen slightly from above, like records on a turntable. The ring
	// turns slowly; the tool in front is named in the caption underneath. It stops while the
	// pointer is over it, while it has the keyboard focus, while it is off screen, and for good
	// once the visitor turns it by hand (prev/next, arrow keys, a drag) or presses pause. Visitors
	// who ask for reduced motion get a still ring they turn themselves.

	var SECONDS_PER_TOOL = 4.5;
	var SNAP_MS = 650;
	var DRAG_THRESHOLD = 6;

	function Turntable(root) {
		this.root = root;
		this.ring = root.querySelector(".ibt-turntable-ring");
		this.items = Array.prototype.slice.call(root.querySelectorAll(".ibt-turntable-item"));
		this.count = this.items.length;
		this.step = 360 / this.count;
		this.angle = 0; // the ring's turn in degrees; tool i sits at i * step + angle, 0 is in front
		this.playing = !reduceMotion.matches;
		this.hovering = false;
		this.focused = false;
		this.visible = true;
		this.snap = null;
		this.drag = null;
		this.front = -1;
		this.frame = null;
		this.last = 0;

		this.caption = root.querySelector(".ibt-turntable-caption");
		this.captionCategory = root.querySelector(".ibt-turntable-category");
		this.captionLink = root.querySelector(".ibt-turntable-title a");
		this.captionStatus = root.querySelector(".ibt-turntable-title .ibt-status");
		this.captionTagline = root.querySelector(".ibt-turntable-tagline");
		this.controls = root.querySelector(".ibt-turntable-controls");
		this.toggle = root.querySelector("[data-turntable-toggle]");

		this.tick = this.tick.bind(this);
		this.bind();
		this.root.classList.add("is-ready");
		this.caption.hidden = false;
		this.controls.hidden = false;
		this.layout();
		this.render();
		this.updateToggle();
		this.wake();
	}

	Turntable.prototype.bind = function () {
		var self = this;

		this.root.querySelector("[data-turntable-prev]").addEventListener("click", function () {
			self.takeControl();
			self.turnTo(self.front - 1);
		});
		this.root.querySelector("[data-turntable-next]").addEventListener("click", function () {
			self.takeControl();
			self.turnTo(self.front + 1);
		});
		this.toggle.addEventListener("click", function () {
			self.playing = !self.playing;
			self.updateToggle();
			self.wake();
		});

		this.ring.addEventListener("pointerenter", function () {
			self.hovering = true;
		});
		this.ring.addEventListener("pointerleave", function () {
			self.hovering = false;
			self.wake();
		});

		// The keyboard: a tool's link brings it to the front when it gets the focus, and the ring
		// holds still while a tool has the focus (not the controls: Play must play).
		this.ring.addEventListener("focusin", function (event) {
			self.focused = true;
			var item = event.target.closest(".ibt-turntable-item");
			if (item) self.turnTo(self.items.indexOf(item));
		});
		this.ring.addEventListener("focusout", function (event) {
			if (self.ring.contains(event.relatedTarget)) return;
			self.focused = false;
			self.wake();
		});
		this.ring.addEventListener("keydown", function (event) {
			var by = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[event.key];
			if (!by) return;
			event.preventDefault();
			self.takeControl();
			var index = self.wrap(self.front + by);
			self.turnTo(index);
			self.items[index].querySelector("a").focus({ preventScroll: true });
		});

		// A drag turns the ring by hand; a drag is never also a click on the tool under it.
		this.ring.addEventListener("pointerdown", function (event) {
			if (event.button !== 0) return;
			self.drag = { x: event.clientX, angle: self.angle, id: event.pointerId, moved: false };
		});
		this.ring.addEventListener("pointermove", function (event) {
			var drag = self.drag;
			if (!drag || drag.id !== event.pointerId) return;
			var dx = event.clientX - drag.x;
			if (!drag.moved && Math.abs(dx) < DRAG_THRESHOLD) return;
			if (!drag.moved) {
				drag.moved = true;
				self.ring.setPointerCapture(event.pointerId);
				self.root.classList.add("is-dragging");
				self.takeControl();
			}
			self.snap = null;
			// About one tool's width of drag turns the ring by one tool.
			self.angle = drag.angle + (dx / self.itemWidth) * self.step;
			self.render();
		});
		function endDrag(event) {
			var drag = self.drag;
			if (!drag || drag.id !== event.pointerId) return;
			self.drag = null;
			if (!drag.moved) return;
			self.root.classList.remove("is-dragging");
			self.justDragged = true;
			setTimeout(function () {
				self.justDragged = false;
			}, 0);
			self.turnTo(self.nearest());
		}
		this.ring.addEventListener("pointerup", endDrag);
		this.ring.addEventListener("pointercancel", endDrag);
		this.ring.addEventListener(
			"click",
			function (event) {
				if (self.justDragged) {
					event.preventDefault();
					event.stopPropagation();
				}
			},
			true
		);
		this.ring.addEventListener("dragstart", function (event) {
			event.preventDefault();
		});

		if ("ResizeObserver" in window) {
			new ResizeObserver(function () {
				self.layout();
				self.render();
			}).observe(this.root);
		} else {
			window.addEventListener("resize", function () {
				self.layout();
				self.render();
			});
		}
		if ("IntersectionObserver" in window) {
			new IntersectionObserver(function (entries) {
				self.visible = entries[0].isIntersecting;
				self.wake();
			}).observe(this.root);
		}
		document.addEventListener("visibilitychange", function () {
			self.last = 0;
			self.wake();
		});
		reduceMotion.addEventListener("change", function () {
			if (reduceMotion.matches) {
				self.playing = false;
				self.updateToggle();
			}
		});
	};

	// The visitor turned the ring by hand: it stays where they put it.
	Turntable.prototype.takeControl = function () {
		if (!this.playing) return;
		this.playing = false;
		this.updateToggle();
	};

	Turntable.prototype.updateToggle = function () {
		var label = this.toggle.dataset[this.playing ? "labelPause" : "labelPlay"];
		this.toggle.setAttribute("aria-label", label);
		this.toggle.title = label;
		this.root.classList.toggle("is-playing", this.playing);
		// A caption that changes every few seconds is not read aloud; one the visitor changed is.
		this.caption.setAttribute("aria-live", this.playing ? "off" : "polite");
	};

	Turntable.prototype.layout = function () {
		var width = this.root.clientWidth;
		var item = this.items[0].offsetWidth || 120;
		this.itemWidth = item;
		this.radiusX = Math.max(width / 2 - item * 0.42, item * 0.6);
		this.radiusY = Math.min(this.radiusX * 0.3, item * 0.55);
		this.ring.style.height = Math.round(item * 1.15 + this.radiusY * 2) + "px";
	};

	Turntable.prototype.wrap = function (index) {
		return ((index % this.count) + this.count) % this.count;
	};

	// The tool nearest the front at the ring's present turn.
	Turntable.prototype.nearest = function () {
		return this.wrap(Math.round(-this.angle / this.step));
	};

	// Turn the shortest way round until tool `index` is in front.
	Turntable.prototype.turnTo = function (index) {
		var target = -index * this.step;
		var delta = (((target - this.angle) % 360) + 540) % 360 - 180;
		if (Math.abs(delta) < 0.01) return;
		if (reduceMotion.matches) {
			this.angle += delta;
			this.snap = null;
			this.render();
			return;
		}
		this.snap = { from: this.angle, to: this.angle + delta, start: performance.now() };
		this.wake();
	};

	Turntable.prototype.spinning = function () {
		return this.playing && !this.hovering && !this.focused && !this.drag && this.visible && !document.hidden;
	};

	Turntable.prototype.wake = function () {
		if (this.frame || !(this.snap || this.spinning())) return;
		this.last = 0;
		this.frame = requestAnimationFrame(this.tick);
	};

	Turntable.prototype.tick = function (now) {
		this.frame = null;
		var dt = this.last ? Math.min((now - this.last) / 1000, 0.1) : 0;
		this.last = now;

		if (this.snap) {
			var t = Math.min((now - this.snap.start) / SNAP_MS, 1);
			var eased = t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
			this.angle = this.snap.from + (this.snap.to - this.snap.from) * eased;
			if (t >= 1) this.snap = null;
		} else if (this.spinning()) {
			this.angle -= (this.step / SECONDS_PER_TOOL) * dt;
		}
		this.angle = ((this.angle % 360) + 360) % 360 - 360;
		this.render();

		if (this.snap || this.spinning()) this.frame = requestAnimationFrame(this.tick);
	};

	Turntable.prototype.render = function () {
		var front = 0;
		var best = -2;
		for (var i = 0; i < this.count; i++) {
			var theta = ((i * this.step + this.angle) * Math.PI) / 180;
			var cos = Math.cos(theta);
			var depth = (cos + 1) / 2; // 1 in front, 0 at the back
			var x = Math.sin(theta) * this.radiusX;
			var y = cos * this.radiusY; // the front sits low, the back high, as seen from above
			var scale = 0.5 + 0.5 * depth;
			var el = this.items[i];
			el.style.transform =
				"translate(-50%, -50%) translate(" + x.toFixed(1) + "px, " + y.toFixed(1) + "px) scale(" + scale.toFixed(3) + ")";
			el.style.zIndex = String(Math.round(depth * 100));
			el.style.setProperty("--depth", depth.toFixed(3));
			if (cos > best) {
				best = cos;
				front = i;
			}
		}
		if (front !== this.front) this.setFront(front);
	};

	Turntable.prototype.setFront = function (index) {
		if (this.front >= 0) this.items[this.front].classList.remove("is-front");
		this.front = index;
		var item = this.items[index];
		item.classList.add("is-front");
		var data = item.dataset;
		this.root.style.setProperty("--front-color", item.style.getPropertyValue("--tool-color"));
		this.captionCategory.textContent = data.category;
		this.captionLink.textContent = data.name;
		this.captionLink.href = data.url;
		this.captionStatus.textContent = data.status;
		this.captionStatus.className = "ibt-status ibt-status-" + data.statusClass;
		this.captionTagline.textContent = data.tagline;
	};

	// ---- Start ----------------------------------------------------------------------------------

	function start() {
		markCurrentPage();
		document.querySelectorAll("[data-turntable]").forEach(function (root) {
			if (root.querySelectorAll(".ibt-turntable-item").length > 1) new Turntable(root);
		});
	}

	if (document.readyState === "loading") {
		document.addEventListener("DOMContentLoaded", start);
	} else {
		start();
	}
})();
