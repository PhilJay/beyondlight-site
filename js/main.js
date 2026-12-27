/* Beyond Light — minimal site behaviour (no dependencies) */
(function () {
  "use strict";

  var root = document.body.getAttribute("data-root") || "";
  var YT = "https://www.youtube.com/@BeyondLightSpace";

  /* Navbar background on scroll + mobile menu */
  var nav = document.querySelector(".nav");
  if (nav) {
    /* Scrolled state via IntersectionObserver on a 12px sentinel: no scroll reads, no forced reflow */
    if ("IntersectionObserver" in window) {
      var sentinel = document.createElement("div");
      sentinel.setAttribute("aria-hidden", "true");
      sentinel.style.cssText = "position:absolute;top:0;left:0;width:1px;height:12px;pointer-events:none;visibility:hidden";
      document.body.prepend(sentinel);
      new IntersectionObserver(function (entries) {
        nav.classList.toggle("is-scrolled", !entries[0].isIntersecting);
      }).observe(sentinel);
    } else {
      var onScroll = function () { nav.classList.toggle("is-scrolled", window.scrollY > 12); };
      onScroll();
      window.addEventListener("scroll", onScroll, { passive: true });
    }
    var toggle = nav.querySelector(".nav-toggle");
    if (toggle) {
      toggle.addEventListener("click", function () {
        var open = nav.classList.toggle("is-open");
        toggle.setAttribute("aria-expanded", open ? "true" : "false");
      });
    }
  }

  /* Icons */
  var ICON_ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>';
  var ICON_PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l10.5-6.5z"/></svg>';

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function orbitSvg(seed) {
    var tilt = [-18, 14, -8][seed % 3];
    return '<svg class="orbit" viewBox="0 0 400 225" preserveAspectRatio="xMidYMid slice" aria-hidden="true">' +
      '<g transform="rotate(' + tilt + ' 200 112)" fill="none" stroke="rgba(190,210,245,.16)">' +
      '<ellipse cx="200" cy="112" rx="170" ry="58"/>' +
      '<ellipse cx="200" cy="112" rx="120" ry="40" stroke-dasharray="2 6"/>' +
      '<ellipse cx="200" cy="112" rx="72" ry="24"/>' +
      '</g>' +
      '<circle cx="' + (200 + 150 * Math.cos(seed)) + '" cy="' + (112 + 40 * Math.sin(seed)) + '" r="3" fill="#f5b95b" opacity=".9"/>' +
      '</svg>';
  }

  function statusLabel(v) {
    if (v.status === "published") return "";
    if (v.status === "coming-soon") return '<span class="badge soon">Coming soon</span>';
    return '<span class="badge upcoming">Upcoming</span>';
  }

  function cardHtml(v, i, opts) {
    opts = opts || {};
    var href = v.page ? root + v.page : (v.youtube || "");
    var linked = !!href && v.status !== "upcoming";
    var tag = linked ? "a" : "article";
    var cls = "card reveal" + (v.featured && !opts.compact ? " featured" : "") + (v.type === "short" ? " is-short" : "") + (v.thumb ? "" : " is-placeholder");
    var thumb;
    if (v.thumb) {
      var tbase = esc(root + v.thumb.replace(/\.(jpe?g|png|webp)$/i, ""));
      var tset = [400, 480, 640, 720, 800, 960, 1200, 1280].map(function (w) { return tbase + "-" + w + ".webp " + w + "w"; }).join(", ");
      var tsizes = v.featured ? "(max-width: 620px) calc(100vw - 42px), (max-width: 1080px) calc(100vw - 48px), 790px" : "(max-width: 620px) calc(100vw - 42px), (max-width: 1080px) calc(50vw - 37px), 383px";
      if (related0) tsizes = "(max-width: 620px) calc(100vw - 42px), (max-width: 1080px) calc(50vw - 37px), 383px";
      thumb = '<img src="' + esc(root + v.thumb) + '" srcset="' + tset + '" sizes="' + tsizes + '" alt="' + esc(v.title) + ' — thumbnail" loading="lazy" decoding="async" width="1280" height="720">';
    } else {
      thumb = '<div class="ph">' + orbitSvg(i + 1) +
        '<div class="ph-label"><span class="ph-icon"><img src="' + root + 'assets/logo/icon-64.webp" srcset="' + root + 'assets/logo/icon-40.webp 40w, ' + root + 'assets/logo/icon-64.webp 64w, ' + root + 'assets/logo/icon-72.webp 72w, ' + root + 'assets/logo/icon-104.webp 104w, ' + root + 'assets/logo/icon-128.webp 128w" sizes="34px" alt="" width="34" height="34" loading="lazy" decoding="async"></span>' +
        '<span class="ph-text">' + esc(v.placeholder || "In production") + '</span></div></div>';
    }
    var meta = [];
    if (v.episode) meta.push('<span class="ep">' + esc(v.episode) + "</span>");
    meta.push("<span>" + (v.type === "short" ? "Short" : "Full Episode") + "</span>");
    if (v.series && v.type !== "short" && !v.episode) meta.push("<span>" + esc(v.series) + "</span>");

    return "<" + tag + ' class="' + cls + '" data-type="' + esc(v.type) + '"' + (linked ? ' href="' + esc(href) + '"' : "") + ">" +
      '<div class="thumb">' + thumb + statusLabel(v) +
      (v.type === "short" ? '<span class="badge short upcoming">Short</span>' : "") +
      (v.duration ? '<span class="dur">' + esc(v.duration) + "</span>" : "") +
      (linked ? '<span class="play">' + ICON_PLAY + "</span>" : "") +
      "</div>" +
      '<div class="card-body">' +
      '<div class="meta-row">' + meta.join('<span class="dot"></span>') + "</div>" +
      "<h3>" + esc(v.title) + "</h3>" +
      (v.summary ? "<p>" + esc(v.summary) + "</p>" : "") +
      (linked ? '<span class="card-link">View episode page ' + ICON_ARROW + "</span>" : "") +
      "</div></" + tag + ">";
  }

  var videos = window.BL_VIDEOS || [];
  var related0 = !!document.getElementById("related-grid");

  /* Video poster: pick a size that matches the rendered video (poster has no srcset) */
  document.querySelectorAll("video[data-poster-sm]").forEach(function (v) {
    var small = window.matchMedia("(max-width: 780px)").matches || (window.innerWidth * (window.devicePixelRatio || 1) <= 800);
    v.poster = v.getAttribute(small ? "data-poster-sm" : "data-poster-lg");
  });

  /* Home grid */
  var grid = document.getElementById("video-grid");
  if (grid) {
    grid.innerHTML = videos.map(function (v, i) { return cardHtml(v, i); }).join("");
    var tabs = document.querySelectorAll(".tab[data-filter]");
    tabs.forEach(function (tab) {
      tab.addEventListener("click", function () {
        var f = tab.getAttribute("data-filter");
        tabs.forEach(function (t) { t.setAttribute("aria-selected", t === tab ? "true" : "false"); });
        grid.querySelectorAll(".card").forEach(function (c) {
          var type = c.getAttribute("data-type");
          c.hidden = !(f === "all" || (f === "episodes" && type === "episode") || (f === "shorts" && type === "short"));
        });
      });
    });
    /* Deep link #shorts selects the Shorts tab */
    if (location.hash === "#shorts") {
      var st = document.querySelector('.tab[data-filter="shorts"]');
      if (st) st.click();
    }
  }

  /* Related strip on episode pages */
  var related = document.getElementById("related-grid");
  if (related) {
    var current = document.body.getAttribute("data-video-id");
    var list = videos.filter(function (v) { return v.id !== current; }).slice(0, 3);
    related.innerHTML = list.map(function (v, i) { return cardHtml(v, i, { compact: true }); }).join("");
  }

  /* Episode showcase: swap in the YouTube player once an ID is set.
     Set data-youtube-id="VIDEO_ID" on #showcase after publishing. */
  var showcase = document.getElementById("showcase");
  if (showcase) {
    var playBtn = showcase.querySelector(".play-lg");
    var start = function () {
      var id = showcase.getAttribute("data-youtube-id");
      if (id) {
        var frame = document.createElement("iframe");
        frame.src = "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(id) + "?autoplay=1&rel=0";
        frame.title = showcase.getAttribute("data-title") || "Beyond Light video";
        frame.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
        frame.allowFullscreen = true;
        showcase.innerHTML = "";
        showcase.appendChild(frame);
      } else {
        window.open(YT, "_blank", "noopener");
      }
    };
    if (playBtn) playBtn.addEventListener("click", start);
  }

  /* Reveal on scroll */
  var reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && reveals.length) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add("in"); });
  }

  /* Footer year */
  document.querySelectorAll("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });
})();
