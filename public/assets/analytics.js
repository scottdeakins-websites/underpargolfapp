/* Google Analytics 4 (G-613N3YSD1G). Loads only on the production host. */
(function () {
  var ID = "G-613N3YSD1G";
  var live = location.hostname === "underpargolfapp.com";
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { dataLayer.push(arguments); };
  // Safe helper for the rest of the site: no-op off production.
  window.upTrack = function (name, params) {
    if (!live) return;
    params = params || {};
    params.transport_type = "beacon";
    gtag("event", name, params);
  };
  if (!live) return;
  var s = document.createElement("script");
  s.async = true;
  s.src = "https://www.googletagmanager.com/gtag/js?id=" + ID;
  document.head.appendChild(s);
  gtag("js", new Date());
  gtag("config", ID);

  // Clicks: plan / join buttons and app-store links. PDF downloads are tracked by
  // GA4 enhanced measurement (file_download), so they are not duplicated here.
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[href]");
    if (!a) return;
    var href = a.getAttribute("href") || "";
    if (/join-the-under-par-team-standard-(monthly|annually)|\/pages\/join-today/.test(href)) {
      upTrack("join_click", { link_url: href, link_text: (a.textContent || "").trim().slice(0, 60), page_path: location.pathname });
    } else if (/apps\.apple\.com|play\.google\.com/.test(href)) {
      upTrack("app_store_click", { link_url: href, store: /apple/.test(href) ? "app_store" : "google_play" });
    }
  }, true);

  // Paid sign-up: Stripe returns people to /pages/welcome?plan=...
  if (location.pathname === "/pages/welcome") {
    var plan = new URLSearchParams(location.search).get("plan") === "annual" ? "annual" : "monthly";
    var key = "up_purchase_sent_" + plan;
    try {
      if (!sessionStorage.getItem(key)) {
        sessionStorage.setItem(key, "1");
        upTrack("purchase", {
          currency: "USD", value: plan === "annual" ? 374 : 39,
          transaction_id: "web-" + plan + "-" + Date.now(),
          items: [{ item_id: "app-" + plan, item_name: "App Plan (" + plan + ")", price: plan === "annual" ? 374 : 39, quantity: 1 }]
        });
      }
    } catch (err) {}
  }
})();
