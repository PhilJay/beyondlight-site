/*
 * Beyond Light — video catalogue
 * Add a new video by appending one object to this list. The home page grid and
 * the "More journeys" strip on episode pages are rendered from it.
 *
 * Fields:
 *   id        unique slug
 *   title     video title
 *   type      "episode" (full-length 16:9) or "short" (vertical Short)
 *   status    "coming-soon" | "upcoming" | "published"
 *   episode   label such as "Episode 01" (optional)
 *   duration  runtime label such as "7:05" (optional)
 *   series    series label (optional)
 *   summary   one or two sentences for the card
 *   thumb     thumbnail path relative to the site root (optional; omit for a placeholder)
 *   page      landing-page path relative to the site root (optional)
 *   youtube   full YouTube URL once published (optional)
 *   featured  true to make the card span two columns
 */
window.BL_VIDEOS = [
  {
    id: "ep01-speed-of-light",
    title: "The Speed of Light Is Painfully Slow",
    type: "episode",
    status: "published",
    episode: "Episode 01",
    duration: "8:48",
    series: "Real-Scale Series",
    summary: "Light crosses the room before you can blink — yet at true scale, watch it leave the Sun and it barely seems to move. A journey from Earth to the edge of what light can ever reach.",
    thumb: "assets/ep01-thumbnail.jpg",
    page: "videos/ep01-speed-of-light.html",
    youtube: "https://www.youtube.com/watch?v=v0NwgYcitkQ",
    featured: true
  },
  {
    id: "ep02-time-dilation",
    title: "Why Time Slows Down",
    type: "episode",
    status: "published",
    episode: "Episode 02",
    duration: "14:56",
    series: "Real-Scale Series",
    summary: "A second here is a second anywhere — or is it? Carry one clock toward the speed of light and down into deeper and deeper gravity, and watch it fall behind the clock left far away.",
    thumb: "assets/ep02-thumbnail.jpg",
    page: "videos/ep02-time-dilation.html",
    youtube: "https://www.youtube.com/watch?v=I6D-dQ3_jZs"
  },
  {
    id: "voyager-1-distance",
    title: "How Far Away Is Voyager 1, Really?",
    type: "episode",
    status: "upcoming",
    series: "Real-Scale Series",
    summary: "Nearly five decades of nonstop flight, drawn at true scale — and how long its signal takes to call home.",
    placeholder: "In production"
  },
  {
    id: "asteroid-belt-empty",
    title: "How Empty Is the Asteroid Belt?",
    type: "episode",
    status: "upcoming",
    series: "Real-Scale Series",
    summary: "Movie scenes show a maze of tumbling rocks. At real distances, the belt looks very different.",
    placeholder: "In production"
  },
  {
    id: "short-light-around-earth",
    title: "Light Circles Earth 7.5 Times a Second",
    type: "short",
    status: "upcoming",
    duration: "0:45",
    series: "Short",
    summary: "A quick, satisfying look at just how fast light feels on human scales — before we step outside.",
    placeholder: "In production"
  }
];
