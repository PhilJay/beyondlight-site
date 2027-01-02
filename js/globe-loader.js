(function () {
  var stage = document.getElementById("globe-stage");
  if (!stage) return;
  var start = document.getElementById("globe-start");
  var ui = document.getElementById("globe-ui");
  var status = document.getElementById("globe-status");
  var fallback = document.getElementById("globe-fallback");
  var poster = stage.querySelector(".globe-poster-wrap");
  var hint = document.getElementById("globe-hint");
  var loading = false;

  function webglAvailable() {
    try {
      var c = document.createElement("canvas");
      return !!(window.WebGLRenderingContext && (c.getContext("webgl2") || c.getContext("webgl")));
    } catch (e) { return false; }
  }

  function fail(msg) {
    stage.classList.remove("is-loading");
    stage.classList.add("is-fallback");
    if (start) start.hidden = true;
    if (fallback) { fallback.hidden = false; fallback.textContent = msg; }
    if (status) status.textContent = msg;
  }

  function activate() {
    if (loading) return;
    loading = true;
    if (!webglAvailable()) {
      fail("Interactive 3D isn't available in this browser, but you can still enjoy this still view.");
      return;
    }
    stage.classList.add("is-loading");
    start.disabled = true;
    start.querySelector("span").textContent = "Loading 3D…";
    if (status) status.textContent = "Loading the 3D globe.";
    var highRes = window.matchMedia("(min-width: 900px)").matches && !(navigator.connection && navigator.connection.saveData);
    var reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    import("./globe3d.js").then(function (mod) {
      return mod.createGlobe(stage, {
        textureBase: "assets/globe/",
        highRes: highRes,
        reducedMotion: reducedMotion,
        onContextLost: function () { fail("The 3D view stopped unexpectedly. Reload the page to try again."); }
      });
    }).then(function (globe) {
      stage.classList.remove("is-loading");
      stage.classList.add("is-active");
      if (poster) poster.setAttribute("aria-hidden", "true");
      start.hidden = true;
      if (ui) ui.hidden = false;
      if (hint) hint.hidden = false;
      globe.canvas.setAttribute("aria-label", "Interactive 3D model of Earth");
      if (status) status.textContent = "3D Earth loaded. Drag to rotate, scroll or pinch to zoom.";
      var buttons = ui ? ui.querySelectorAll("[data-body]") : [];
      buttons.forEach(function (b) {
        b.addEventListener("click", function () {
          var name = b.getAttribute("data-body");
          b.disabled = true;
          globe.setBody(name).then(function () {
            buttons.forEach(function (o) { o.setAttribute("aria-pressed", String(o === b)); });
            if (status) status.textContent = name === "moon" ? "Showing the Moon." : "Showing Earth.";
            if (hint) hint.textContent = hint.dataset.hint;
          }).catch(function () {
            if (status) status.textContent = "The Moon texture couldn't be loaded.";
          }).then(function () { b.disabled = false; });
        });
      });
      if (ui) ui.querySelectorAll("[data-zoom]").forEach(function (b) {
        b.addEventListener("click", function () { globe.zoomBy(parseFloat(b.getAttribute("data-zoom"))); });
      });
      try { globe.canvas.focus({ preventScroll: true }); } catch (e) {}
    }).catch(function () {
      start.disabled = false;
      loading = false;
      fail("The 3D view couldn't be loaded. Please check your connection and try again.");
    });
  }

  if (start) start.addEventListener("click", activate);
})();
