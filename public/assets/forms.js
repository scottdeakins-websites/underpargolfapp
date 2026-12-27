/* Under Par: buy buttons → Stripe, sign-up survey → Zapier, waitlist → Zapier */
(function () {
  if (window.__upForms) return; // loaded once per page
  window.__upForms = true;
  var PRICES = { monthly: 49, annual: 490 };

  // Send to Zapier and resolve once the request is out. fetch(keepalive) is tried first; sendBeacon is only a
  // fallback, so a survey is never sent twice (a double send would start the sign-up workflow twice).
  function sendBeaconOrFetch(url, params) {
    var body = new URLSearchParams(params);
    try {
      return fetch(url, { method: "POST", body: body, mode: "no-cors", keepalive: true }).catch(function () {
        try { navigator.sendBeacon && navigator.sendBeacon(url, body); } catch (e) {}
      });
    } catch (e) {
      try { navigator.sendBeacon && navigator.sendBeacon(url, body); } catch (e2) {}
      return Promise.resolve();
    }
  }
  function uid() {
    if (window.crypto && crypto.randomUUID) return crypto.randomUUID();
    return "up-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 10);
  }
  function store(k, v) { try { if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) {} }
  function read(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function collect(form) {
    var out = {};
    new FormData(form).forEach(function (v, k) { out[k] = String(v).trim(); });
    return out;
  }
  function showError(form, msg) {
    var el = form.querySelector(".form-error");
    el.textContent = msg || "";
    el.hidden = !msg;
  }
  function beginCheckout(plan, source) {
    if (!window.upTrack) return;
    var v = PRICES[plan] || PRICES.monthly;
    upTrack("begin_checkout", { currency: "USD", value: v, plan: plan, source: source,
      items: [{ item_id: "app-" + plan, item_name: "App Plan (" + plan + ")", price: v, quantity: 1 }] });
  }
  function checkoutUrl(base, ref, email) {
    var url = base + "?" + (email ? "prefilled_email=" + encodeURIComponent(email) + "&" : "") +
      "client_reference_id=" + encodeURIComponent(ref);
    // Stripe accepts utm_* with letters, numbers, dashes and underscores only (150 characters). It has no gclid
    // parameter: gclid goes to Zapier with the survey, joined to the payment by ref.
    var last = attribution().last;
    ["utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"].forEach(function (k) {
      var v = String(last[k] || "").replace(/[^A-Za-z0-9_-]+/g, "_").slice(0, 150);
      if (v) url += "&" + k + "=" + v;
    });
    return url;
  }
  function attribution() { return window.upAttribution ? window.upAttribution() : { last: {}, first: {} }; }
  // Adds the campaign fields (last touch, and first touch as first_*) to what is sent to Zapier.
  function addAttribution(data) {
    var a = attribution();
    ["utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "gclid", "gbraid", "wbraid", "landing_page", "referrer"].forEach(function (k) {
      data[k] = a.last[k] || "";
      data["first_" + k] = a.first[k] || "";
    });
    return data;
  }

  // "Start" buttons on landing pages: jump to the survey with monthly or annual already picked
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[data-pick]");
    if (!a) return;
    var radio = document.querySelector('input[name="plan_choice"][value="' + a.getAttribute("data-pick") + '"]');
    if (radio) radio.checked = true;
    if (window.upTrack) upTrack("join_click", { link_text: (a.textContent || "").trim().slice(0, 60), plan: a.getAttribute("data-pick"), page_path: location.pathname });
  });

  // Buy buttons (data-buy, not used on the site right now): straight to Stripe (no survey first). The survey is then on the welcome page.
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[data-buy]");
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    var plan = a.getAttribute("data-buy") === "annual" ? "annual" : "monthly";
    var ref = uid();
    store("up_ref", ref);
    store("up_survey_ref", null);
    beginCheckout(plan, "buy_button");
    var url = checkoutUrl(a.href.split("?")[0], ref);
    setTimeout(function () { location.href = url; }, 150);
  });

  // Multi-step sign-up survey (before payment on join and landing pages, after payment on the welcome page)
  document.querySelectorAll("form.up-signup").forEach(function (form) {
    var steps = form.querySelectorAll(".step");
    var dots = form.querySelectorAll(".progress li");
    var mode = form.dataset.mode || "checkout";
    var i = 0;
    function show(n, scroll) {
      i = n;
      steps.forEach(function (s, k) { s.hidden = k !== n; });
      dots.forEach(function (d, k) { d.classList.toggle("on", k <= n); });
      form.querySelector(".back").hidden = n === 0;
      form.querySelector(".next").hidden = n === steps.length - 1;
      form.querySelector(".submit").hidden = n !== steps.length - 1;
      showError(form, "");
      if (!scroll) return;
      var top = form.getBoundingClientRect().top + window.scrollY - 110;
      if (window.scrollY > top) window.scrollTo({ top: top, behavior: "smooth" });
    }
    function valid(n) {
      var bad = null;
      steps[n].querySelectorAll("input[required], select[required], textarea[required]").forEach(function (f) {
        if (!bad && !f.checkValidity()) bad = f;
      });
      if (bad) { showError(form, bad.dataset.msg || "Please fill in the highlighted field."); bad.focus(); return false; }
      return true;
    }
    form.querySelector(".next").addEventListener("click", function () { if (valid(i)) show(i + 1, true); });
    form.querySelector(".back").addEventListener("click", function () { show(i - 1, true); });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!valid(i)) return;
      var data = collect(form);
      if (data.hp_field_x) return; // spam trap
      delete data.hp_field_x;
      data.page = location.pathname;
      var go;
      if (mode === "welcome") {
        var q = new URLSearchParams(location.search);
        data.plan = q.get("plan") === "annual" ? "annual" : "monthly";
        data.session_id = q.get("session_id") || "";
        data.ref = read("up_ref") || "";
        data.survey_timing = "after_payment";
        go = function () {
          store("up_survey_ref", data.ref || data.session_id || "done");
          form.hidden = true;
          var done = document.getElementById(form.dataset.done);
          if (done) { done.hidden = false; done.scrollIntoView({ behavior: "smooth", block: "center" }); }
        };
      } else {
        var plan = mode === "choose" ? (data.plan_choice === "annual" ? "annual" : "monthly") : form.dataset.plan;
        delete data.plan_choice;
        var ref = uid();
        data.ref = ref;
        data.plan = plan;
        data.survey_timing = "before_payment";
        store("up_ref", ref);
        store("up_survey_ref", ref);
        beginCheckout(plan, "survey");
        var base = mode === "choose" ? (plan === "annual" ? form.dataset.checkoutAnnual : form.dataset.checkoutMonthly) : form.dataset.checkout;
        var url = checkoutUrl(base, ref, data.email);
        go = function () { location.href = url; };
      }
      try { sessionStorage.setItem("up_first_name", data.first_name || ""); } catch (err) {}
      var btn = form.querySelector(".submit");
      btn.disabled = true;
      btn.textContent = "Saving your answers…";
      var finished = false;
      var finish = function () { if (finished) return; finished = true; clearTimeout(t); go(); };
      var t = setTimeout(finish, 2500);
      sendBeaconOrFetch(form.dataset.hook, addAttribution(data)).then(finish);
    });
    show(0, false);
  });

  // Single-step waitlist
  document.querySelectorAll("form.up-waitlist").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var bad = null;
      form.querySelectorAll("[required]").forEach(function (f) { if (!bad && !f.checkValidity()) bad = f; });
      if (bad) { showError(form, bad.dataset.msg || "Please fill in the highlighted field."); bad.focus(); return; }
      var data = collect(form);
      if (data.hp_field_x) return;
      delete data.hp_field_x;
      data.page = location.pathname;
      var btn = form.querySelector(".submit");
      btn.disabled = true;
      btn.textContent = "Saving…";
      if (window.upTrack) upTrack("generate_lead", { form: "full_access_waitlist", page_path: location.pathname });
      var done = function () {
        form.hidden = true;
        var el = document.getElementById(form.dataset.done);
        if (el) { el.hidden = false; el.querySelector(".who").textContent = data.first_name || "there"; el.scrollIntoView({ behavior: "smooth", block: "center" }); }
      };
      var shown = false;
      var once = function () { if (!shown) { shown = true; done(); } };
      setTimeout(once, 2500);
      sendBeaconOrFetch(form.dataset.hook, data).then(once);
    });
  });

  // Free practice plan PDF: email to Zapier (Mailchimp tag), then the download link
  document.querySelectorAll("form.up-lead").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var email = form.querySelector('[name="email"]');
      if (!email.checkValidity()) { showError(form, email.dataset.msg); email.focus(); return; }
      var data = collect(form);
      if (data.hp_field_x) return;
      delete data.hp_field_x;
      data.page = location.pathname;
      showError(form, "");
      form.querySelector(".submit").disabled = true;
      if (window.upTrack) upTrack("generate_lead", { form: "practice_plan_pdf", page_path: location.pathname });
      sendBeaconOrFetch(form.dataset.hook, addAttribution(data));
      form.hidden = true;
      document.getElementById(form.dataset.done).hidden = false;
    });
  });

  // Welcome page: name, plan, and the survey for anyone who paid without filling it in first
  var who = document.querySelector("[data-welcome-name]");
  if (who) { try { var n = sessionStorage.getItem("up_first_name"); if (n) who.textContent = ", " + n; } catch (e) {} }
  var planEl = document.querySelector("[data-welcome-plan]");
  if (planEl) { var p = new URLSearchParams(location.search).get("plan"); if (p === "annual") planEl.textContent = "Annual App Plan ($490/year)"; }
  var survey = document.querySelector("[data-welcome-survey]");
  if (survey) {
    var ref = read("up_ref");
    var surveyed = read("up_survey_ref");
    var alreadyDone = !!(ref && surveyed && surveyed === ref);
    survey.hidden = alreadyDone;
    var doneNote = document.querySelector("[data-welcome-survey-done]");
    if (doneNote) doneNote.hidden = !alreadyDone;
  }
  // Landing pages: sticky "Join" bar on mobile once the main button has scrolled out of view
  var sticky = document.querySelector(".lp-sticky");
  var mainCta = document.querySelector(".lp-cta");
  if (sticky && mainCta && "IntersectionObserver" in window) {
    document.body.classList.add("has-sticky");
    var survey2 = document.querySelector(".lp-survey");
    var ctaVisible = true, surveyVisible = false;
    var update = function () { sticky.classList.toggle("show", !ctaVisible && !surveyVisible); };
    new IntersectionObserver(function (es) { ctaVisible = es[0].isIntersecting; update(); }).observe(mainCta);
    if (survey2) new IntersectionObserver(function (es) { surveyVisible = es[0].isIntersecting; update(); }, { rootMargin: "0px 0px -40% 0px" }).observe(survey2);
  }
})();
