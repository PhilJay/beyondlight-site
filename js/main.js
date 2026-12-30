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
    var linked = !!href && v.status !== "upcoming" && v.status !== "coming-soon";
    var external = linked && !v.page;
    var tag = linked ? "a" : "article";
    var short = v.type === "short";
    var cls = "card" + (short ? " is-short" : "") + (v.thumb ? "" : " is-placeholder");
    var thumb;
    if (v.thumb) {
      var tbase = esc(root + v.thumb.replace(/\.(jpe?g|png|webp)$/i, ""));
      var widths = v.thumbWidths || (/\.webp$/i.test(v.thumb) ? [] : [400, 480, 640, 720, 800, 960, 1200, 1280]);
      var tset = widths.map(function (w) { return tbase + "-" + w + ".webp " + w + "w"; }).join(", ");
      var tsizes = short ? "(max-width: 620px) 72vw, (max-width: 1080px) 28vw, 270px" : "(max-width: 620px) 86vw, (max-width: 1248px) 75vw, 900px";
      if (opts.compact) tsizes = "(max-width: 620px) calc(100vw - 42px), (max-width: 1080px) calc(50vw - 37px), 383px";
      thumb = '<img src="' + esc(root + v.thumb) + '"' + (tset ? ' srcset="' + tset + '" sizes="' + tsizes + '"' : "") +
        ' alt="' + esc(v.title) + ': thumbnail" loading="lazy" decoding="async" width="' + (short ? 480 : 1280) + '" height="' + (short ? 853 : 720) + '">';
    } else {
      thumb = '<div class="ph">' + orbitSvg(i + 1) +
        '<div class="ph-label"><span class="ph-text">' + esc(v.placeholder || "In production") + '</span></div></div>';
    }
    var meta = [];
    if (v.episode) meta.push('<span class="ep">' + esc(v.episode) + "</span>");
    meta.push("<span>" + (short ? "Short" : "Full Episode") + "</span>");

    return "<" + tag + ' class="' + cls + '" data-type="' + esc(v.type) + '"' + (linked ? ' href="' + esc(href) + '"' : "") +
      (external ? ' target="_blank" rel="noopener noreferrer"' : "") + ">" +
      '<div class="thumb">' + thumb + statusLabel(v) +
      (v.duration ? '<span class="dur">' + esc(v.duration) + "</span>" : "") +
      (linked ? '<span class="play">' + ICON_PLAY + "</span>" : "") +
      "</div>" +
      '<div class="card-body">' +
      '<div class="meta-row">' + meta.join('<span class="dot"></span>') + "</div>" +
      "<h3>" + esc(v.title) + "</h3>" +
      (v.summary && !short ? "<p>" + esc(v.summary) + "</p>" : "") +
      (linked ? '<span class="card-link">' + (external ? (short ? "Watch Short on YouTube" : "Watch on YouTube") : "View episode page") + ICON_ARROW +
        (external ? '<span class="sr-only"> (opens in a new tab)</span>' : "") + "</span>" : "") +
      "</div></" + tag + ">";
  }

  var videos = (window.BL_VIDEOS || []).map(function (v, i) { return { v: v, i: i }; }).sort(function (a, b) {
    var ap = a.v.status === "published" ? 1 : 0;
    var bp = b.v.status === "published" ? 1 : 0;
    if (ap !== bp) return bp - ap;
    var ad = Date.parse(a.v.published || "") || 0;
    var bd = Date.parse(b.v.published || "") || 0;
    return (bd - ad) || (a.i - b.i);
  }).map(function (item) { return item.v; });

  /* All full episodes archive */
  function archiveHtml(v, i) {
    var page = v.page ? root + v.page : (v.youtube || "");
    var external = !v.page;
    var extAttrs = ' target="_blank" rel="noopener noreferrer"';
    var image = "";
    if (v.thumb) {
      var base = esc(root + v.thumb.replace(/\.(jpe?g|png|webp)$/i, ""));
      var widths = v.thumbWidths || (/\.webp$/i.test(v.thumb) ? [] : [400, 480, 640, 720, 800, 960, 1200, 1280]);
      var set = widths.map(function (w) { return base + "-" + w + ".webp " + w + "w"; }).join(", ");
      image = '<img src="' + esc(root + v.thumb) + '"' +
        (set ? ' srcset="' + set + '" sizes="(max-width: 780px) calc(100vw - 38px), 660px"' : "") +
        ' alt="' + esc(v.title) + ': thumbnail" width="1280" height="720" ' +
        (i === 0 ? 'fetchpriority="high"' : 'loading="lazy"') + ' decoding="async">';
    }
    var media = image ? '<a class="archive-media" href="' + esc(page) + '" tabindex="-1" aria-hidden="true"' +
      (external ? extAttrs : "") + ">" + image +
      (v.duration ? '<span class="dur">' + esc(v.duration) + "</span>" : "") + "</a>" :
      '<div class="archive-media"></div>';
    var links = "";
    if (v.page) links += '<a class="btn btn-gold btn-sm" href="' + esc(page) + '">View episode page</a>';
    if (v.youtube) links += '<a class="btn ' + (v.page ? "btn-ghost" : "btn-gold") + ' btn-sm" href="' + esc(v.youtube) + '"' + extAttrs + '>Watch on YouTube<span class="sr-only">: ' + esc(v.title) + " (opens in a new tab)</span></a>";
    return '<li class="archive-item" data-video="' + esc(v.id) + '">' + media +
      '<div class="archive-body"><div class="meta-row">' +
      '<span class="ep">' + esc(v.episode || "Full Episode") + "</span>" +
      (v.duration ? '<span class="dot"></span><span>Duration: ' + esc(v.duration) + "</span>" : "") +
      '</div><h2><a href="' + esc(page) + '"' + (external ? extAttrs : "") + ">" + esc(v.title) + "</a></h2>" +
      (v.summary ? "<p>" + esc(v.summary) + "</p>" : "") +
      '<div class="archive-actions">' + links + "</div></div></li>";
  }

  /* Video poster: pick a size that matches the rendered video (poster has no srcset) */
  document.querySelectorAll("video[data-poster-sm]").forEach(function (v) {
    var small = window.matchMedia("(max-width: 780px)").matches || (window.innerWidth * (window.devicePixelRatio || 1) <= 800);
    v.poster = v.getAttribute(small ? "data-poster-sm" : "data-poster-lg");
  });

  /* Home carousels */
  var grid = document.getElementById("video-grid");
  if (grid) {
    var updates = [];
    var reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
    document.querySelectorAll("[data-video-group]").forEach(function (group) {
      var type = group.getAttribute("data-video-group");
      var track = group.querySelector(".video-track");
      var list = videos.filter(function (v) { return v.type === type; });
      track.innerHTML = list.map(function (v, i) { return cardHtml(v, i); }).join("");
      var controls = group.querySelector(".carousel-controls");
      var prev = group.querySelector("[data-carousel-prev]");
      var next = group.querySelector("[data-carousel-next]");

      function step() {
        var first = track.querySelector(".card");
        if (!first) return track.clientWidth;
        return first.getBoundingClientRect().width + (parseFloat(getComputedStyle(track).columnGap) || 0);
      }
      function move(direction) {
        var width = step();
        var visible = Math.max(1, Math.floor((track.clientWidth + 1) / width));
        var count = type === "short" ? visible : 1;
        var index = Math.round(track.scrollLeft / width);
        track.scrollTo({ left: Math.max(0, (index + direction * count) * width), behavior: reduced.matches ? "auto" : "smooth" });
      }
      function update() {
        var max = track.scrollWidth - track.clientWidth;
        if (group.hidden) return;
        controls.hidden = max <= 2;
        prev.setAttribute("aria-disabled", track.scrollLeft <= 2 ? "true" : "false");
        next.setAttribute("aria-disabled", track.scrollLeft >= max - 2 ? "true" : "false");
      }
      prev.addEventListener("click", function () { if (prev.getAttribute("aria-disabled") !== "true") move(-1); });
      next.addEventListener("click", function () { if (next.getAttribute("aria-disabled") !== "true") move(1); });
      track.addEventListener("scroll", update, { passive: true });
      track.addEventListener("keydown", function (e) {
        if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
        if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
          e.preventDefault();
          var width = step();
          var index = Math.round(track.scrollLeft / width) + (e.key === "ArrowRight" ? 1 : -1);
          track.scrollTo({ left: Math.max(0, index * width), behavior: reduced.matches ? "auto" : "smooth" });
        } else if (e.key === "Home" || e.key === "End") {
          e.preventDefault();
          track.scrollTo({ left: e.key === "Home" ? 0 : track.scrollWidth, behavior: reduced.matches ? "auto" : "smooth" });
        }
      });
      /* Mouse dragging; touch and pen keep native scrolling. */
      var drag = null;
      var suppressClick = false;
      var settleTimer = null;

      function finishSettling() {
        window.clearTimeout(settleTimer);
        settleTimer = null;
        track.classList.remove("is-dragging");
      }

      function onDragMove(e) {
        if (!drag || e.pointerId !== drag.id) return;
        if (e.pointerType === "mouse" && (e.buttons & 1) === 0) {
          endDrag(e);
          return;
        }
        var dx = e.clientX - drag.x;
        var dy = e.clientY - drag.y;
        if (!drag.active) {
          if (Math.abs(dx) < 6 && Math.abs(dy) < 6) return;
          drag.active = true;
          suppressClick = true;
          track.classList.add("is-dragging");
          try { track.setPointerCapture(e.pointerId); } catch (err) {}
          if (window.getSelection) window.getSelection().removeAllRanges();
        }
        e.preventDefault();
        track.scrollLeft = Math.max(0, Math.min(drag.max, drag.left - dx));
      }

      function clearDrag() {
        if (drag) {
          try {
            if (track.hasPointerCapture(drag.id)) track.releasePointerCapture(drag.id);
          } catch (err) {}
        }
        drag = null;
        window.removeEventListener("pointermove", onDragMove);
        window.removeEventListener("pointerup", endDrag);
        window.removeEventListener("pointercancel", endDrag);
        window.removeEventListener("blur", endDrag);
      }

      function endDrag(e) {
        if (!drag) return;
        if (e && e.type !== "blur" && e.pointerId !== drag.id) return;
        var active = drag.active;
        clearDrag();
        if (!active) return;
        var width = step();
        var max = Math.max(0, track.scrollWidth - track.clientWidth);
        var target = Math.round(track.scrollLeft / width) * width;
        if (Math.abs(max - track.scrollLeft) < Math.abs(target - track.scrollLeft)) target = max;
        target = Math.max(0, Math.min(max, target));
        finishSettling();
        if (!reduced.matches && Math.abs(target - track.scrollLeft) > 1) {
          track.classList.add("is-dragging");
          track.scrollTo({ left: target, behavior: "smooth" });
          settleTimer = window.setTimeout(finishSettling, 450);
        } else {
          track.scrollTo({ left: target, behavior: "auto" });
        }
      }

      track.addEventListener("pointerdown", function (e) {
        suppressClick = false;
        if (e.pointerType !== "mouse" || e.button !== 0 || !e.isPrimary) return;
        if (drag) clearDrag();
        finishSettling();
        drag = {
          id: e.pointerId,
          x: e.clientX,
          y: e.clientY,
          left: track.scrollLeft,
          max: Math.max(0, track.scrollWidth - track.clientWidth),
          active: false
        };
        window.addEventListener("pointermove", onDragMove, { passive: false });
        window.addEventListener("pointerup", endDrag);
        window.addEventListener("pointercancel", endDrag);
        window.addEventListener("blur", endDrag);
      });
      track.addEventListener("dragstart", function (e) { e.preventDefault(); });
      track.addEventListener("click", function (e) {
        if (suppressClick && e.detail !== 0) {
          e.preventDefault();
          e.stopPropagation();
          e.stopImmediatePropagation();
        }
        suppressClick = false;
      }, true);
      track.addEventListener("wheel", finishSettling, { passive: true });

      if ("ResizeObserver" in window) new ResizeObserver(update).observe(track);
      else window.addEventListener("resize", update);
      updates.push(update);
      update();
    });

    var tabs = Array.prototype.slice.call(document.querySelectorAll(".tab[data-filter]"));
    function selectTab(tab) {
      var f = tab.getAttribute("data-filter");
      tabs.forEach(function (t) {
        t.setAttribute("aria-selected", t === tab ? "true" : "false");
        t.setAttribute("tabindex", t === tab ? "0" : "-1");
      });
      grid.querySelectorAll("[data-video-group]").forEach(function (group) {
        var type = group.getAttribute("data-video-group");
        var empty = !group.querySelector(".card");
        group.hidden = empty || !(f === "all" || (f === "episodes" && type === "episode") || (f === "shorts" && type === "short"));
      });
      if (grid.getAttribute("role") === "tabpanel") grid.setAttribute("aria-labelledby", tab.id);
      updates.forEach(function (u) { u(); });
    }
    tabs.forEach(function (tab, i) {
      tab.addEventListener("click", function () { selectTab(tab); });
      tab.addEventListener("keydown", function (e) {
        var n = i;
        if (e.key === "ArrowRight") n = (i + 1) % tabs.length;
        else if (e.key === "ArrowLeft") n = (i - 1 + tabs.length) % tabs.length;
        else if (e.key === "Home") n = 0;
        else if (e.key === "End") n = tabs.length - 1;
        else return;
        e.preventDefault();
        selectTab(tabs[n]);
        tabs[n].focus();
      });
    });
    /* Deep link #shorts selects the Shorts tab */
    function selectFromHash() {
      var target = location.hash === "#shorts" ? "shorts" : null;
      if (target) {
        var st = document.querySelector('.tab[data-filter="shorts"]');
        if (st) st.click();
      }
    }
    selectTab(tabs[0]);
    selectFromHash();
    window.addEventListener("hashchange", selectFromHash);
  }

  var archiveList = document.getElementById("archive-list");
  if (archiveList) {
    var archiveContent = videos.filter(function (v) {
      return v.type === "episode" && v.status === "published" && (v.page || v.youtube);
    }).map(archiveHtml).join("");
    var archiveTemplate = document.createElement("template");
    archiveTemplate.innerHTML = archiveContent;
    // Keep the prerendered list when it already matches, preserving loaded images.
    var generated = Array.from(archiveTemplate.content.children);
    var existing = Array.from(archiveList.children);
    var unchanged = generated.length === existing.length && generated.every(function (item, i) {
      return item.outerHTML === existing[i].outerHTML;
    });
    if (!unchanged) archiveList.innerHTML = archiveContent;
  }

  /* Related strip on episode pages */
  var related = document.getElementById("related-grid");
  if (related) {
    var current = document.body.getAttribute("data-video-id");
    var others = videos.filter(function (v) { return v.id !== current && v.status === "published"; });
    var list = others.filter(function (v) { return v.type === "episode"; }).slice(0, 3);
    related.innerHTML = list.map(function (v, i) { return cardHtml(v, i, { compact: true }); }).join("");
  }

  /* Episode showcase: swap in the YouTube player once an ID is set.
     Set data-youtube-id="VIDEO_ID" on #showcase after publishing. */
  var showcase = document.getElementById("showcase");
  if (showcase) {
    var playBtn = showcase.querySelector(".play-lg");
    var chapterLinks = Array.prototype.slice.call(document.querySelectorAll(".chapters a[data-chapter-start]"));
    var ytOrigin = "https://www.youtube-nocookie.com";
    var player = null;
    var playerReady = false;
    var pendingSeek = null;
    var handshake = null;
    var handshakeStarted = 0;
    var ignoreTimeUntil = 0;

    var highlightChapter = function (seconds) {
      var active = -1;
      chapterLinks.forEach(function (link, i) {
        if (Number(link.getAttribute("data-chapter-start")) <= seconds) active = i;
      });
      chapterLinks.forEach(function (link, i) {
        if (i === active) link.setAttribute("aria-current", "true");
        else link.removeAttribute("aria-current");
      });
    };
    var postToPlayer = function (message) {
      if (player && player.contentWindow) player.contentWindow.postMessage(JSON.stringify(message), ytOrigin);
    };
    var sendSeek = function (seconds) {
      postToPlayer({ event: "command", func: "seekTo", args: [seconds, true], id: 1, channel: "widget" });
      postToPlayer({ event: "command", func: "playVideo", args: [], id: 1, channel: "widget" });
    };
    var listenToPlayer = function () {
      postToPlayer({ event: "listening", id: 1, channel: "widget" });
    };
    var flushSeek = function () {
      if (pendingSeek !== null) {
        var seconds = pendingSeek;
        pendingSeek = null;
        ignoreTimeUntil = Date.now() + 1200;
        sendSeek(seconds);
      }
    };
    var startHandshake = function () {
      if (!chapterLinks.length) return;
      clearInterval(handshake);
      handshakeStarted = Date.now();
      handshake = setInterval(function () {
        if (playerReady) { clearInterval(handshake); flushSeek(); return; }
        listenToPlayer();
        // If the embedded player does not respond, reload it at the requested chapter.
        if (Date.now() - handshakeStarted > 10000) {
          clearInterval(handshake);
          if (pendingSeek !== null) {
            var fallback = pendingSeek;
            pendingSeek = null;
            player.src = ytOrigin + "/embed/" + encodeURIComponent(showcase.getAttribute("data-youtube-id")) +
              "?start=" + fallback + "&autoplay=1&enablejsapi=1&rel=0";
          }
        }
      }, 250);
    };
    var start = function (seconds) {
      var id = showcase.getAttribute("data-youtube-id");
      if (id) {
        var frame = document.createElement("iframe");
        frame.src = ytOrigin + "/embed/" + encodeURIComponent(id) +
          (typeof seconds === "number" ? "?start=" + seconds + "&autoplay=1&enablejsapi=1&rel=0" :
            "?autoplay=1" + (chapterLinks.length ? "&enablejsapi=1" : "") + "&rel=0");
        frame.title = showcase.getAttribute("data-title") || "Beyond Light video";
        frame.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
        frame.allowFullscreen = true;
        player = frame;
        frame.addEventListener("load", function () {
          if (chapterLinks.length && !playerReady) listenToPlayer();
        });
        showcase.innerHTML = "";
        showcase.appendChild(frame);
        startHandshake();
      } else {
        window.open(YT, "_blank", "noopener");
      }
    };
    if (playBtn) playBtn.addEventListener("click", function () {
      start();
      if (chapterLinks.length) highlightChapter(0);
    });

    if (chapterLinks.length) {
      window.addEventListener("message", function (e) {
        if (!player || e.origin !== ytOrigin || e.source !== player.contentWindow) return;
        var data = e.data;
        if (typeof data === "string") {
          try { data = JSON.parse(data); } catch (err) { return; }
        }
        if (!data || typeof data !== "object") return;
        if (data.event === "onReady" || data.event === "initialDelivery" || data.event === "infoDelivery") {
          playerReady = true;
          clearInterval(handshake);
          var hadPending = pendingSeek !== null;
          flushSeek();
          if (!hadPending && data.info && typeof data.info.currentTime === "number" && Date.now() >= ignoreTimeUntil) {
            highlightChapter(data.info.currentTime);
          }
        }
      });

      chapterLinks.forEach(function (link) {
        link.addEventListener("click", function (e) {
          if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
          if (!showcase.getAttribute("data-youtube-id")) return;
          e.preventDefault();
          var seconds = Number(link.getAttribute("data-chapter-start"));
          highlightChapter(seconds);
          ignoreTimeUntil = Date.now() + 1200;
          if (!player) {
            start(seconds);
          } else if (playerReady) {
            sendSeek(seconds);
          } else {
            pendingSeek = seconds;
            startHandshake();
          }
          showcase.setAttribute("tabindex", "-1");
          showcase.setAttribute("role", "region");
          showcase.setAttribute("aria-label", "Episode video player");
          showcase.focus({ preventScroll: true });
          var reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
          showcase.scrollIntoView({ behavior: reduced ? "auto" : "smooth", block: "start" });
        });
      });
    }
  }

  /* Reveal on scroll, including sections skipped by fast scrolling or anchor links */
  var reveals = Array.prototype.slice.call(document.querySelectorAll(".reveal"));
  function showPassedReveals() {
    reveals = reveals.filter(function (el) {
      if (el.classList.contains("in")) return false;
      if (el.getBoundingClientRect().top < window.innerHeight * 0.94) {
        el.classList.add("in");
        return false;
      }
      return true;
    });
    if (!reveals.length) {
      window.removeEventListener("scroll", scheduleReveals);
      window.removeEventListener("resize", scheduleReveals);
    }
  }
  var revealQueued = false;
  function scheduleReveals() {
    if (revealQueued) return;
    revealQueued = true;
    window.requestAnimationFrame(function () {
      revealQueued = false;
      showPassedReveals();
    });
  }
  if ("IntersectionObserver" in window && reveals.length) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    reveals.forEach(function (el) { io.observe(el); });
    window.addEventListener("scroll", scheduleReveals, { passive: true });
    window.addEventListener("resize", scheduleReveals);
    showPassedReveals();
  } else {
    reveals.forEach(function (el) { el.classList.add("in"); });
  }

  /* Footer year */
  document.querySelectorAll("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });
})();
