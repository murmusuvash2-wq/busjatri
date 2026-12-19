/**
 * Shared "Suggest a Missing Bus" empty-state & community contributor widget.
 * Used across static timetable indexes (/bus-time-table/, /via/<stop>,
 * /kolkata-city-bus-timetable) and optionally called by SPA search/op boards.
 */
(function () {
  "use strict";

  var REPORT_URL = "https://script.google.com/macros/s/AKfycby3uePQMRoPwXg-7rWRgtF5TIyHe7e1brhGscIC_t_CtzVJiHke8DOf3-Ff5zMk1VZv/exec";

  function esc(s) {
    return String(s || "").replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function submitMissingBus(payload) {
    if (typeof window.sendReport === "function") {
      try {
        window.sendReport(payload);
        return true;
      } catch (e) {}
    }
    try {
      var body = new URLSearchParams();
      Object.keys(payload || {}).forEach(function (k) {
        if (payload[k] !== undefined && payload[k] !== null) body.append(k, String(payload[k]));
      });
      if (navigator.sendBeacon) {
        var blob = new Blob([body.toString()], { type: "application/x-www-form-urlencoded" });
        if (navigator.sendBeacon(REPORT_URL, blob)) return true;
      }
      fetch(REPORT_URL, {
        method: "POST",
        mode: "no-cors",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: body.toString(),
      }).catch(function () {});
      return true;
    } catch (e) {
      return false;
    }
  }

  function buildHtml(opts) {
    opts = opts || {};
    var route = opts.route || "";
    var stop = opts.stop || "";
    var placeholderBus = opts.placeholderBus || "e.g. SBSTC / Maa Tara / S-9";
    var placeholderTime = opts.placeholderTime || "e.g. 7:30 AM, 2:15 PM";
    var uid = "bjSug_" + Math.random().toString(36).slice(2, 8);
    return (
      '<div class="bj-suggest-card" data-bj-suggest="' + uid + '">' +
        '<div class="bj-suggest-top">' +
          '<div>' +
            '<div class="bj-suggest-title">' +
              '<span class="label-en">Know a bus that runs here?</span>' +
              '<span class="label-bn">এই রুটে বাস চলে কিন্তু তালিকায় নেই?</span>' +
            '</div>' +
            '<p class="bj-suggest-sub">' +
              '<span class="label-en">Share the bus name &amp; departure time — we verify and add real schedules to BusJatri.</span>' +
              '<span class="label-bn">বাসের নাম ও ছাড়ার সময় পাঠান — যাচাই করে সময়সূচীতে যুক্ত করা হবে।</span>' +
            '</p>' +
          '</div>' +
          '<button type="button" class="bj-suggest-toggle" data-bj-toggle>' +
            '<span class="label-en">+ Suggest a bus</span>' +
            '<span class="label-bn">+ বাসের তথ্য দিন</span>' +
          '</button>' +
        '</div>' +
        '<form class="bj-suggest-form" data-bj-form hidden>' +
          '<div class="bj-suggest-fields">' +
            '<input type="text" class="bj-suggest-in" data-bj-route placeholder="' + esc(stop ? "Route / Via " + stop : "From → To (e.g. Bankura → Asansol)") + '" value="' + esc(route) + '" required>' +
            '<input type="text" class="bj-suggest-in" data-bj-bus placeholder="' + esc(placeholderBus) + '" required>' +
            '<input type="text" class="bj-suggest-in" data-bj-time placeholder="' + esc(placeholderTime) + '">' +
            '<input type="text" class="bj-suggest-in" data-bj-note placeholder="Via stops / notes (optional)">' +
          '</div>' +
          '<div class="bj-suggest-actions">' +
            '<button type="submit" class="bj-suggest-send">' +
              '<span class="label-en">Submit Bus Info &rarr;</span>' +
              '<span class="label-bn">তথ্য পাঠান &rarr;</span>' +
            '</button>' +
            '<span class="bj-suggest-status" data-bj-status></span>' +
          '</div>' +
        '</form>' +
      '</div>'
    );
  }

  function bindSuggestForms(root) {
    var scope = root || document;
    var cards = scope.querySelectorAll ? scope.querySelectorAll(".bj-suggest-card:not([data-bound])") : [];
    for (var i = 0; i < cards.length; i++) {
      (function (card) {
        card.setAttribute("data-bound", "1");
        var toggle = card.querySelector("[data-bj-toggle]");
        var form = card.querySelector("[data-bj-form]");
        var status = card.querySelector("[data-bj-status]");
        if (toggle && form) {
          toggle.addEventListener("click", function () {
            var isHidden = form.hasAttribute("hidden");
            if (isHidden) {
              form.removeAttribute("hidden");
              var firstIn = form.querySelector("[data-bj-bus]") || form.querySelector("input");
              if (firstIn) firstIn.focus();
            } else {
              form.setAttribute("hidden", "");
            }
          });
        }
        if (form) {
          form.addEventListener("submit", function (e) {
            e.preventDefault();
            var rVal = (form.querySelector("[data-bj-route]") || {}).value || "";
            var bVal = (form.querySelector("[data-bj-bus]") || {}).value || "";
            var tVal = (form.querySelector("[data-bj-time]") || {}).value || "";
            var nVal = (form.querySelector("[data-bj-note]") || {}).value || "";
            if (!rVal.trim() || !bVal.trim()) return;
            submitMissingBus({
              type: "missing-bus",
              bus: bVal.trim(),
              reg: "",
              route: rVal.trim(),
              current: "",
              time: tVal.trim(),
              note: (nVal.trim() ? nVal.trim() + " | " : "") + "Missing bus suggestion",
              page: location.href,
              name: "Commuter",
            });
            var btn = form.querySelector(".bj-suggest-send");
            if (btn) btn.disabled = true;
            if (status) {
              status.innerHTML = '<span class="label-en">Thank you! Received for verification.</span><span class="label-bn">ধন্যবাদ! তথ্যটি যাচাইয়ের জন্য পাঠানো হয়েছে।</span>';
            }
          });
        }
      })(cards[i]);
    }
  }

  window.bjBuildSuggestHtml = buildHtml;
  window.bjBindSuggestForms = bindSuggestForms;
  window.bjSubmitMissingBus = submitMissingBus;
  window.bjRenderSuggestBox = function (targetEl, opts) {
    if (!targetEl) return;
    targetEl.innerHTML = buildHtml(opts);
    bindSuggestForms(targetEl);
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () { bindSuggestForms(document); });
  } else {
    bindSuggestForms(document);
  }
})();
