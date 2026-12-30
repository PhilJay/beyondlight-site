/* Refresh the static homepage catalogue for visitors without JavaScript and for Markdown.
   Usage: node tests/sync_videos.js
   The website itself needs no build step. */
const fs = require("fs");
const path = require("path");
const vm = require("vm");
const root = path.resolve(process.argv[2] || path.join(__dirname, ".."));
const read = f => fs.readFileSync(path.join(root, f), "utf8");
const js = read("js/main.js");
const context = { window: {}, root: "" };
vm.createContext(context);
vm.runInContext(read("data/videos.js"), context);
const icons = js.split("\n").filter(l => /^\s*var ICON_(ARROW|PLAY)\s*=/.test(l)).join("\n");
const start = js.indexOf("  function esc(");
const end = js.indexOf("  /* Video poster:");
if (start < 0 || end < 0) throw new Error("Could not find video rendering code");
vm.runInContext(icons + "\n" + js.slice(start, end) + "\nglobalThis.result={videos,cardHtml};", context);
let html = read("index.html");
for (const type of ["episode", "short"]) {
  const id = type === "episode" ? "episodes-track" : "shorts-track";
  const re = new RegExp('(<div class="video-track video-track-' + type + '" id="' + id + '"[^>]*>)[\\s\\S]*?(</div>\\s*</div>)');
  const cards = context.result.videos.filter(v => v.type === type)
    .map((v, i) => context.result.cardHtml(v, i)).join("\n          ");
  if (!re.test(html)) throw new Error("Could not find " + id);
  html = html.replace(re, (m, open, close) => open + "\n          " + cards + "\n        " + close);
}
fs.writeFileSync(path.join(root, "index.html"), html);
console.log("Updated static homepage catalogue.");
