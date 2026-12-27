/* Google Analytics 4 (G-613N3YSD1G) + Google Ads (AW-10839606048). Loads only on the production host. */
(function () {
  var ID = "G-613N3YSD1G";
  var ADS_ID = "AW-10839606048";
  var ADS_PURCHASE = ADS_ID + "/AHd8CM3s95EYEKCG3bAo";
  var live = location.hostname === "underpargolfapp.com";
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { dataLayer.push(arguments); };

  // ---- Campaign attribution. Last non-direct click in "up_attr" (cookie 90 days + localStorage): it is only
  // replaced when new campaign parameters arrive. The first campaign ever seen is kept in "up_attr_first".
  var KEYS = ["utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "gclid", "gbraid", "wbraid"];
  function readAttr(name) {
    var raw = null;
    try {
      var m = document.cookie.match(new RegExp("(?:^|; )" + name + "=([^;]*)"));
      if (m) raw = decodeURIComponent(m[1]);
    } catch (e) {}
    try { return JSON.parse(raw || localStorage.getItem(name)) || null; } catch (e) { return null; }
  }
  function saveAttr(name, obj) {
    var json = JSON.stringify(obj);
    try { localStorage.setItem(name, json); } catch (e) {}
    try { document.cookie = name + "=" + encodeURIComponent(json) + "; Max-Age=7776000; Path=/; SameSite=Lax; Secure"; } catch (e) {}
  }
  (function () {
    var q = new URLSearchParams(location.search), touch = {}, found = false;
    KEYS.forEach(function (k) {
      var v = (q.get(k) || "").trim().slice(0, 200);
      if (v) { touch[k] = v; found = true; }
    });
    if (!found) return;
    touch.landing_page = location.pathname;
    touch.referrer = (document.referrer || "").split("?")[0].slice(0, 200);
    touch.ts = new Date().toISOString();
    saveAttr("up_attr", touch);
    if (!readAttr("up_attr_first")) saveAttr("up_attr_first", touch);
  })();
  // Used by forms.js: { last: {...}, first: {...} }
  window.upAttribution = function () { return { last: readAttr("up_attr") || {}, first: readAttr("up_attr_first") || {} }; };

  // Safe helper for the rest of the site: no-op off production.
  window.upTrack = function (name, params) {
    if (!live) return;
    params = params || {};
    params.transport_type = "beacon";
    gtag("event", name, params);
  };
  if (!live) return;
  // Events queue in dataLayer until gtag loads, so waiting for the page to finish loading loses none of them.
  // The welcome page loads it straight away, because that is where sales are counted.
  function loadTag() {
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + ID;
    document.head.appendChild(s);
  }
  if (location.pathname === "/pages/welcome" || document.readyState === "complete") loadTag();
  else window.addEventListener("load", function () { setTimeout(loadTag, 0); });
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
    var sessionId = params.get("session_id") || "";
    // Only a real Stripe Checkout session counts as a sale. Opening this page directly must never record one.
    if (!/^cs_(live|test)_[A-Za-z0-9]+$/.test(sessionId)) {
      upTrack("welcome_view", { page_path: location.pathname });
      return;
    }
    // One count per payment, kept across tabs and visits.
    var key = "up_purchase_sent_" + sessionId;
    var seen = false;
    try { seen = !!(localStorage.getItem(key) || sessionStorage.getItem(key)); } catch (err) {}
    if (seen) return;
    try { sessionStorage.setItem(key, "1"); } catch (err) {}
    try { localStorage.setItem(key, "1"); } catch (err) {}
    var from = window.upAttribution().last;
    upTrack("purchase", {
      currency: "USD", value: value, transaction_id: sessionId,
      attr_source: from.utm_source, attr_campaign: from.utm_campaign, attr_keyword: from.utm_term, attr_gclid: from.gclid,
      items: [{ item_id: "app-" + plan, item_name: "App Plan (" + plan + ")", price: value, quantity: 1 }]
    });
    gtag("event", "conversion", {
      send_to: ADS_PURCHASE,
      value: value,
      currency: "USD",
      transaction_id: sessionId
    });
  }
})();
