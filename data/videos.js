/*
 * Beyond Light — video catalogue
 * Add one object per published video. The home page sorts videos newest first.
 *
 * Fields:
 *   id        unique slug
 *   title     video title
 *   type      "episode" (full-length 16:9) or "short" (vertical Short)
 *   status    "coming-soon" | "upcoming" | "published"
 *   published publication date/time in ISO 8601, e.g. "2026-12-30T18:00:00Z"
 *   episode   label such as "Episode 01" (optional)
 *   duration  runtime label such as "7:05" (optional)
 *   series    series label (optional)
 *   summary   one or two sentences for the card
 *   thumb     thumbnail path relative to the site root (optional)
 *   thumbWidths optional responsive widths; files named <thumb>-<width>.webp
 *   page      landing-page path relative to the site root (optional)
 *   youtube   full YouTube URL once published (optional)
 */
window.BL_VIDEOS = [
  {
    id: "ep02-time-dilation",
    title: "Why Time Slows Down",
    type: "episode",
    status: "published",
    episode: "Episode 02",
    duration: "14:22",
    series: "Real-Scale Series",
    summary: "A second here is a second anywhere. Or is it? Carry one clock toward the speed of light and down into deeper and deeper gravity, and watch it fall behind the clock left far away.",
    thumb: "assets/ep02-thumbnail.jpg",
    page: "videos/ep02-time-dilation.html",
    youtube: "https://www.youtube.com/watch?v=xadeg187sJg",
    published: "2026-12-30T19:43:49Z"
  },
  {
    id: "ep01-speed-of-light",
    title: "The Speed of Light Is Painfully Slow",
    type: "episode",
    status: "published",
    episode: "Episode 01",
    duration: "8:48",
    series: "Real-Scale Series",
    summary: "Light crosses the room before you can blink, yet at true scale, watch it leave the Sun and it barely seems to move. A journey from Earth to the edge of what light can ever reach.",
    thumb: "assets/ep01-thumbnail.jpg",
    page: "videos/ep01-speed-of-light.html",
    youtube: "https://www.youtube.com/watch?v=v0NwgYcitkQ",
    published: "2026-12-27T11:55:01Z"
  },
  {
    id: "short-vienna-to-paris",
    title: "Vienna to Paris in Under Three Minutes",
    type: "short",
    status: "published",
    published: "2026-12-31T19:40:29Z",
    duration: "0:25",
    series: "Short",
    summary: "The International Space Station moves at about 7.66 km per second. It covers the distance from Vienna to Paris in under two and a half minutes and circles Earth about every 92 minutes, so its crew sees around 16 sunrises a day. Parts are sped up here so they can be seen.",
    thumb: "assets/shorts/vienna-to-paris.webp",
    thumbWidths: [240, 480, 720],
    youtube: "https://www.youtube.com/shorts/enJMOOukwMs"
  },
  {
    id: "short-moon-is-leaving",
    title: "The Moon Is Leaving",
    type: "short",
    status: "published",
    published: "2026-12-28T20:39:42Z",
    duration: "0:25",
    series: "Short",
    summary: "Every year, the Moon drifts about 3.8 centimetres farther from Earth, pushed outward by our ocean tides.",
    thumb: "assets/shorts/moon-is-leaving.webp",
    thumbWidths: [240, 480, 720],
    youtube: "https://www.youtube.com/shorts/VbYh00VLcgc"
  },
  {
    id: "short-drop-a-ball",
    title: "Drop a Ball on Every World",
    type: "short",
    status: "published",
    published: "2026-12-28T10:01:25Z",
    duration: "0:31",
    series: "Short",
    summary: "See how long the same drop takes on the Moon, on Earth, and on a neutron star.",
    thumb: "assets/shorts/drop-a-ball.webp",
    thumbWidths: [240, 480, 720],
    youtube: "https://www.youtube.com/shorts/DsZA4ft1j-Y"
  },
  {
    id: "short-radio-bubble",
    title: "How Far Have Our Radio Signals Traveled?",
    type: "short",
    status: "published",
    published: "2026-12-27T23:54:35Z",
    duration: "0:27",
    series: "Short",
    summary: "Our radio signals have formed a bubble about 240 light-years wide, barely a dot in the Milky Way.",
    thumb: "assets/shorts/radio-bubble.webp",
    thumbWidths: [240, 480, 720],
    youtube: "https://www.youtube.com/shorts/6L9jc0HcD_g"
  },
  {
    id: "short-voyager-light-day",
    title: "Voyager 1 Flew for Nearly 50 Years. Light Takes a Day.",
    type: "short",
    status: "published",
    published: "2026-12-27T23:53:16Z",
    duration: "0:25",
    series: "Short",
    summary: "After nearly 50 years of flight, Voyager 1 is about one light-day from Earth.",
    thumb: "assets/shorts/voyager-light-day.webp",
    thumbWidths: [240, 480, 720],
    youtube: "https://www.youtube.com/shorts/LtVWXm3yf_g"
  },
  {
    id: "short-sun-light",
    title: "Your Sunlight Left the Sun Over 8 Minutes Ago",
    type: "short",
    status: "published",
    published: "2026-12-27T23:52:28Z",
    duration: "0:24",
    series: "Short",
    summary: "Sunlight takes about 8 minutes and 19 seconds to travel from the Sun to Earth.",
    thumb: "assets/shorts/sun-light.webp",
    thumbWidths: [240, 480, 720],
    youtube: "https://www.youtube.com/shorts/-g_CZcfuJTw"
  },
  {
    id: "short-cosmic-horizon",
    title: "The Part of the Universe Light Can Never Reach",
    type: "short",
    status: "published",
    published: "2026-12-27T21:57:19Z",
    duration: "0:25",
    series: "Short",
    summary: "As space expands, light leaving Earth today can never reach most of the universe.",
    thumb: "assets/shorts/cosmic-horizon.webp",
    thumbWidths: [240, 480, 720],
    youtube: "https://www.youtube.com/shorts/35u8c28iaAA"
  }
];
