/* Google Analytics 4 (G-613N3YSD1G) + Google Ads (AW-10839606048). Loads only on the production host. */
(function () {
  var ID = "G-613N3YSD1G";
  var ADS_ID = "AW-10839606048";
  var ADS_PURCHASE = ADS_ID + "/AHd8CM3s95EYEKCG3bAo";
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
  gtag("config", ADS_ID);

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

  // Paid sign-up: Stripe returns people to /pages/welcome?plan=...&session_id=cs_...
  if (location.pathname === "/pages/welcome") {
    var params = new URLSearchParams(location.search);
    var plan = params.get("plan") === "annual" ? "annual" : "monthly";
    var value = plan === "annual" ? 490 : 49;
    var sessionId = params.get("session_id") || ("web-" + plan + "-" + Date.now());
    // One count per payment: a reload (or reopening the page) must not count the sale twice.
    var key = "up_purchase_sent_" + (params.get("session_id") || plan);
    var seen = false;
    try { seen = !!(sessionStorage.getItem(key) || localStorage.getItem(key)); } catch (err) {}
    if (!seen) {
      try { sessionStorage.setItem(key, "1"); if (params.get("session_id")) localStorage.setItem(key, "1"); } catch (err) {}
      upTrack("purchase", {
        currency: "USD", value: value, transaction_id: sessionId,
        items: [{ item_id: "app-" + plan, item_name: "App Plan (" + plan + ")", price: value, quantity: 1 }]
      });
      gtag("event", "conversion", {
        send_to: ADS_PURCHASE,
        value: value,
        currency: "USD",
        transaction_id: sessionId
      });
    }
  }
})();
