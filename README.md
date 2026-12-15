# tallinn-bus

A personal page with live bus departures for two stops in Tallinn.
A single static `index.html` — no build step, no backend.

Live at: <https://upyrj.github.io/tallinn-bus/>

## What it shows

One stop at a time, picked with the tab bar at the top. For every departure: the
route number, the terminus, minutes until departure and the exact time. Each card
has **times** and **map** buttons that open the original `transport.tallinn.ee`
page for that exact stop.

Tabs:

* the **first** tab follows the trip — from 03:00 to 15:00 the morning stop
  (Kitseküla) leads, the rest of the day the evening one (Varre). Set in the
  `ORDER` constant in `index.html`;
* on a first visit the first tab opens;
* the stop you pick is remembered: a reload, tapping the header to refresh, or
  reopening the installed app all come back to the same tab. The choice is kept
  in the URL (`#11314-1`) and in `localStorage`, so a link with the fragment
  opens that tab for anyone.

Both stops are fetched in one request and refreshed together, so switching tabs
is instant and shows current data.

## How it works

The browser calls the open API directly, one request for both stops:

```
https://transport.tallinn.ee/siri-stop-departures.php?stopid=6122,1900&time=<ms>
```

The response is plain text (headerless CSV):

```
Transport,RouteNum,ExpectedTimeInSeconds,ScheduleTimeInSeconds,79483,version20201024
stop,6122
bus,39,79606,79418,Vana-Lõuna,123,Z
stop,1900
bus,28,79968,79968,Väike-Õismäe,485,Z
```

* the first line is a header; `79483` is the server clock in seconds since midnight (local)
* `stop,<siriId>` starts a stop block, the lines below it are departures
* a departure line is `transport, number, expected time, scheduled time, terminus, seconds until departure, flag`
* `expected` differs from `scheduled` whenever GPS data is available

The API sends `Access-Control-Allow-Origin: *`, which is why the page works from
any domain and needs no server. Data is refreshed every 15 seconds.

## The dot next to the departure

A small dot sits above the “m” of “min” when the time did **not** come from the
timetable: the operator adjusted it using the vehicle's position. Its colour
says how far the departure moved, in either direction:

| colour | deviation from the timetable |
|---|---|
| *(no dot)* | nothing is known — the time shown is the timetable |
| green | −15 s … +30 s |
| yellow | +30 s … 5 min late |
| red | 5 min or more late |
| blue | more than 15 s early |

Hovering the dot (on desktop) shows the exact figure, e.g. `+9 min vs timetable`.

Two things worth knowing, because both look like bugs but are not:

* **No dot does not mean “on time”.** The feed carries no flag saying whether a
  departure is being tracked — only two numbers: the planned time and the
  adjusted one. A bus that is tracked and running exactly on schedule produces
  the same two equal numbers as a bus nobody is tracking. The page makes no
  claim in that case, so it draws nothing.
* **Some stops can never show a dot.** Kitseküla (`11314-1`) is the first or
  second stop of every trip — that is where buses start — so the operator
  publishes the plain timetable and the deviation is always zero. Varre
  (`00011-1`) sits at 95% of the route, so most of its departures carry a dot.

## Changing the stops

Everything lives in `index.html`, in the `STOPS` block:

```js
var STOPS = [
  { id: "00011-1", siri: 6122, name: "Varre",     sub: "Vana-Lõuna tn", label: "", routes: [] },
  { id: "11314-1", siri: 1900, name: "Kitseküla", sub: "Vana-Lõuna tn", label: "", routes: [] }
];
```

* `id` — the stop code from the original site's URL (`...#stop/<id>`)
* `siri` — the internal id the API answers to; find it with:

  ```bash
  curl -s https://transport.tallinn.ee/data/stops.txt | grep '^00011-1;'
  # 00011-1;6122;5941847;2475021;...;Varre
  #         ^^^^ — that is the siri id
  ```

* `name`, `sub`, `label` — card heading; `sub` is the street as the operator lists
  it in their `stops.txt` (it is empty for Varre — the operator lists no street
  there, and the page does not invent one)
* `routes: [3]` — if filled in, departures of other routes are dimmed

Which tab is first is set by the `ORDER` constant: from 03:00 to 15:00 the
morning stop leads, later the evening one.

`POLL_MS` is the polling interval. Every departure the feed returns is listed —
the API decides the window (roughly the next hour).

## Install on the phone (PWA)

Open <https://upyrj.github.io/tallinn-bus/> in the phone browser:

* **Android / Chrome** — an **Install app** button shows up at the bottom of the
  page (or use the menu → "Install app").
* **iPhone / Safari** — tap Share → **Add to Home Screen**. The page prints that
  hint itself, since iOS never fires `beforeinstallprompt`.

After that it behaves like a normal app: its own icon, no address bar, opens in
one tap. That works thanks to `manifest.webmanifest` (192/512 icons plus a
maskable one) and the `sw.js` service worker, which caches the page shell — with
no network the interface still opens and honestly reports "offline", because
cached departure times would be misleading.

## Files

| file | purpose |
|---|---|
| `index.html` | the page itself (all code and styles inline) |
| `manifest.webmanifest` | PWA manifest |
| `sw.js` | service worker (shell cache, offline) |
| `icon-192.png`, `icon-512.png`, `icon-maskable-512.png` | app icons |
| `apple-touch-icon.png`, `favicon.ico` | iOS and browser-tab icons |
| `tools/make-icons.py` | icon generator (`python3 tools/make-icons.py`) |
