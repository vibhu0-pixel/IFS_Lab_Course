# How the lab dashboard works

This page explains the small dashboard in this folder for someone who knows Python but not React, Node.js or Vite. It covers what each piece is, how the pieces work together when you open the page, and what each file does. The live system's dashboard is built the same way, only bigger.

---

## 1. The picture

```
 ┌────────────┐      ┌──────────────────────┐      ┌───────────────────┐      ┌──────────────┐
 │  browser   │ ───► │  dashboard (Vite)    │ ───► │  API (FastAPI)    │ ───► │ hydro_lab.db │
 │  (Chrome,  │      │  port 5173 or 4173   │      │  port 8000        │      │ (SQLite)     │
 │   Edge)    │ ◄─── │  sends the page and  │ ◄─── │  answers with     │ ◄─── │              │
 └────────────┘      │  passes /api/... on  │      │  JSON             │      └──────────────┘
                     └──────────────────────┘      └───────────────────┘
       JavaScript runs here          Node.js runs this            Python runs this
```

There are three programs and one file:

1. **The database** (`hydro_lab.db`) holds the data. It is just a file and nothing runs.
2. **The API** (`api/api.py`) is a Python program. It waits for questions such as `/warning`, reads the database and answers in JSON. This is Lab 05, saved as a file.
3. **The dashboard server** (Vite, run by Node.js) sends the page to the browser. When the page asks for `/api/...`, Vite passes the question on to the API.
4. **The browser** runs the page's JavaScript. The JavaScript asks for the data and draws the map, the chart and the table.

The browser only ever talks to the dashboard server, which is why the dashboard's addresses all start with `/api/`.

---

## 2. The tools, compared with Python

| JavaScript world | What it is | The Python thing it is like |
| :-- | :-- | :-- |
| **JavaScript** | the language web pages run in | Python |
| **Node.js** | runs JavaScript on your PC, outside a browser | `python.exe` |
| **npm** | downloads libraries and runs the project's commands; comes with Node.js | `pip` |
| `package.json` | the list of libraries the project needs, and its commands | `requirements.txt` |
| `package-lock.json` | the exact version of every library, so everyone gets the same | a pinned `requirements.txt` |
| `node_modules/` | the folder where `npm install` puts the libraries (about 50 MB) | the libraries inside `.venv` |
| `npm install` | downloads everything in `package.json` | `pip install -r requirements.txt` |
| `npm run dev` | runs the command called `dev` in `package.json` | `python something.py` |
| **React** | a library for building a page out of small parts ("components") | no direct match; think of a function that returns a piece of a page |
| **JSX** (`.jsx` files) | JavaScript files that may contain HTML-like tags | an f-string that makes HTML, but checked |
| **Vite** | runs the page while you work on it, and builds it for real use | no direct match (see section 4) |
| **Leaflet** | draws maps in a web page | `geopandas.plot()` in Lab 03, but interactive |
| **ApexCharts** | draws charts in a web page | `matplotlib` |
| `fetch("/api/warning")` | asks an address for data | `urllib.request.urlopen(...)` or `client.get(...)` in Lab 05 |

---

## 3. What Node.js and npm do here

The browser runs JavaScript by itself. Node.js is needed only for the **tools around** the page:

- `npm install` reads `package.json` and downloads React, Vite, Leaflet and ApexCharts into `node_modules/`. You do this once.
- `npm run dev` starts Vite (a Node.js program), which serves the page.
- `npm run build` uses Vite to turn the source files into a few plain files.

Once the dashboard is built, Node.js is not needed to *show* it, only a program that hands out the built files. The live system's server keeps Node.js anyway, to build after an update and to serve the files.

The three commands are defined in `package.json`:

```json
"scripts": {
  "dev": "vite",
  "build": "vite build",
  "preview": "vite preview"
}
```

So `npm run dev` simply runs `vite`.

---

## 4. What Vite does

Browsers do not understand `.jsx` files, and they would have to download hundreds of small library files. Vite solves both. It works in two modes.

**Development: `npm run dev` (port 5173)**

- Vite starts a small web server.
- When the browser asks for a file, Vite turns the `.jsx` into plain JavaScript on the spot and sends it.
- When you save a file in `src/`, the page in the browser updates by itself in about a second. This is what you want while you work on the dashboard.

**Build: `npm run build`, then `npm run preview` (port 4173)**

- `npm run build` reads every file in `src/` and every library they use, and writes the result into `dist/`: one `index.html`, one `.js` file (everything, about 875 KB) and one `.css` file.
- `npm run preview` serves those finished files. It is faster, and it is what real users get.
- The live system works this way: it builds once, then serves `dist/`.

**The proxy**, set in `vite.config.js`, works in both modes:

```js
"/api": {
  target: "http://127.0.0.1:8000",
  rewrite: (path) => path.replace(/^\/api/, ""),
}
```

This means: when the page asks for `/api/warning`, Vite asks the API for `http://127.0.0.1:8000/warning` and hands the answer back. The page never needs to know where the API is.

---

## 5. What React does

A web page is a tree of HTML tags (`<div>`, `<h1>`, `<table>`, ...). React lets you write that page as **components**. A component is a JavaScript function that returns the HTML for one part of the page.

Our page has four components:

```
App                 (App.jsx)        the title, the dam status, three boxes
 ├── BasinMap       (BasinMap.jsx)   the map
 ├── FlowChart      (FlowChart.jsx)  the chart
 └── RainTable      (RainTable.jsx)  the table
```

`App.jsx` puts the other three into its boxes simply by writing them like tags: `<BasinMap />`, `<FlowChart />`, `<RainTable />`.

Every component uses the same two React tools.

**`useState`: a value that, when it changes, redraws the component**

```jsx
const [rows, setRows] = useState([]);     // rows starts as an empty list
```

When the data arrives, the code calls `setRows(data)`. React then runs the component again with the new `rows`, and the table on the screen fills in. You never change the screen by hand; you change the value and React redraws.

**`useEffect(..., [])`: do something once, after the component first appears**

```jsx
useEffect(() => {
  fetch("/api/rain-per-day")              // 1. ask the API
    .then((answer) => answer.json())      // 2. read the JSON into a JavaScript list
    .then(setRows);                       // 3. store it: React redraws the table
}, []);                                   // [] = only once, when the page opens
```

That is the whole pattern: **ask the API once, store the answer, React shows it.**

`.then(...)` means "when this is ready, do the next thing". Asking the internet takes time, and the page does not stop and wait; it carries on and comes back when the answer is there.

**JSX: HTML inside JavaScript**

```jsx
{rows.map((row) => (
  <tr key={row.day}>
    <td>{row.day}</td>
    ...
  </tr>
))}
```

`{ ... }` inside the tags means "JavaScript here". `rows.map(...)` is like a Python list comprehension: one `<tr>` (table row) per item. `key` is a unique name React needs for each row.

---

## 6. What happens when you open the page, step by step

1. The browser asks `http://localhost:5173/`. Vite sends `index.html`. It is almost empty: one `<div id="root">` and one line that loads `src/main.jsx`.
2. `main.jsx` runs. It takes the `App` component and puts it into that empty `<div>`.
3. React draws `App`: the blue title bar and three empty boxes. The status is not shown yet, because `warning` is still empty.
4. Right after, every component's `useEffect` runs, and the page sends its questions:
   - `App` asks `/api/warning`.
   - `BasinMap` asks `/api/maps/subbasins`, `/api/forecast-rain`, `/api/maps/rivers` and `/api/maps/places`.
   - `FlowChart` asks `/api/forecast/Chhukha dam`.
   - `RainTable` asks `/api/rain-per-day`.
5. Vite passes each question to the API on port 8000. The API runs one SQL query on `hydro_lab.db` (or reads a map file) and answers in JSON.
6. As each answer arrives, its component stores it (`setWarning`, `setPoints`, `setRows`) or draws it (the map). React redraws that box. All of this takes well under a second.

You can watch it: in the browser press **F12**, open the **Network** tab and reload. Every `/api/...` question and its answer is listed.

---

## 7. The files, one by one

### `api/api.py` (Python)

The API of Lab 05, as a file so that `uvicorn` can run it.

- At start, it fills any missing database table from `../../data/database/`.
- `ask(sql, values)` runs one SQL query and returns a table.
- It has 7 addresses of its own, plus FastAPI's `/docs`:

| Address | Answers | Used by |
| :-- | :-- | :-- |
| `/warning` | dam peak and `normal` / `warning` / `danger` | `App.jsx` |
| `/forecast/{place}` | flow every 15 min, in Bhutan Time | `FlowChart.jsx` |
| `/forecast-rain` | 72-hour forecast rain of each sub-basin | `BasinMap.jsx` |
| `/maps/{name}` | the map files (subbasins, rivers, places, catchment) | `BasinMap.jsx` |
| `/rain-per-day` | one row per day, one column per rain gauge | `RainTable.jsx` |
| `/stations`, `/rain/{station}` | as in Lab 05 | not used by the page; try them at `/docs` |
| `/docs` | FastAPI's own page to try every address | you |

Start it with `python -m uvicorn api:app --port 8000`. `uvicorn` is the web server; `api:app` means "the variable `app` in the file `api.py`".

### `dashboard/package.json`

The project's name, its three commands (`dev`, `build`, `preview`) and its libraries:

- `react`, `react-dom`: React itself, and the part that writes into the browser page.
- `leaflet`: maps.
- `apexcharts`, `react-apexcharts`: charts, and the small wrapper that lets React use them.
- `vite`, `@vitejs/plugin-react` (the "devDependencies", needed only to run and build): Vite, and its React add-on that understands `.jsx`.

These are the same libraries, at the same versions, as the live dashboard. The live one also has a router (several pages), a login and Bootstrap (ready-made styles).

### `dashboard/vite.config.js`

The ports (5173 for dev, 4173 for preview), the `/api` proxy (section 4), and one line that switches off a warning about the big `.js` file.

### `dashboard/index.html`

The empty page: a `<div id="root">` and the line that loads `src/main.jsx`.

### `dashboard/src/main.jsx` (4 lines that matter)

Loads `App` and `App.css`, and puts `App` into `<div id="root">`.

### `dashboard/src/App.jsx`: the page

- Asks `/api/warning` once and keeps the answer in `warning`.
- Draws the title, the status badge (its colour comes from the CSS class `normal`, `warning` or `danger`), and three `<section>` boxes holding `<BasinMap />`, `<FlowChart />` and `<RainTable />`.

### `dashboard/src/BasinMap.jsx`: the map

Leaflet is not a React library, so this component is a little different:

- `useRef` gives a handle to an empty `<div>`. Leaflet draws the map inside it (`L.map(box.current)`).
- `L.tileLayer(...)` adds the background map from OpenStreetMap, which needs internet.
- `Promise.all([...])` asks the API four things at once and waits for all four.
- Then it draws in order, so the dots end up on top: the sub-basins, the rivers, then the dam and loggers as red dots (`L.circleMarker`).
- Each sub-basin's colour strength (`fillOpacity`) goes from 0.1 (least forecast rain) to 0.9 (most). The tooltip shows the millimetres.

### `dashboard/src/FlowChart.jsx`: the chart

- Asks `/api/forecast/Chhukha dam` and turns each row into a point `{x: time, y: flow}`.
- `options` sets the look: time axis, y from 0 to 900, black line, red dashed warning line at 850.
- The `+ "Z"` on the time tells the chart "do not shift this time to the PC's time zone". The API already sends Bhutan Time.

### `dashboard/src/RainTable.jsx`: the table

- Asks `/api/rain-per-day`, keeps it in `rows`, and draws one `<tr>` per day.

### `dashboard/src/App.css`: the look

Colours, the blue title bar, the green, yellow or red status badge, and the layout: two columns, with the map on the left over both rows and the chart and table on the right.

### `dashboard/.gitignore`

Tells Git not to save `node_modules/` (about 50 MB) and `dist/` (rebuilt any time). Anyone can recreate them with `npm install` and `npm run build`.

---

## 8. If you want to change something

| To change | Edit | Then |
| :-- | :-- | :-- |
| the title | `App.jsx`, the `<h1>` line | save; with `npm run dev` the page updates by itself |
| a colour or the layout | `App.css` | save |
| the warning line or the y-axis range | `FlowChart.jsx`, `options` | save |
| which gauges the table shows | `api.py` (`/rain-per-day`) and `RainTable.jsx` (`STATIONS`) | restart the API (Ctrl + C, start again), then reload the page |
| what the API answers | `api.py` | restart the API |
| the API's port | the `--port` when starting it, and `target` in `vite.config.js` | restart both |

After any change, `npm run build` again if you want the built version (`dist/`) to have it.

---

## 9. The live system, compared

| | This lab | The live system |
| :-- | :-- | :-- |
| database | SQLite file | PostgreSQL |
| API | `api.py`, 7 addresses | one big FastAPI file with many addresses, plus a separate factsheet API |
| dashboard | 4 components, 1 page | many components, several pages (router), login |
| fetching | `fetch` | `fetch` for data, `axios` for login and users |
| how it runs | `npm run dev` or `build` + `preview`, by hand | built once and served by `vite preview`, started automatically at boot by a scheduled task; a web server in front adds the host name and https |
| data | fixed sample | new data every few minutes, a new forecast four times a day |

The layers are the same: **database → API → Vite → browser**. Once you can follow this lab's dashboard, you can follow the live one.

---

## 10. Words

| Word | Means |
| :-- | :-- |
| component | a function that returns one part of the page (`App`, `BasinMap`, ...) |
| JSX | HTML-like tags inside JavaScript (`.jsx` files) |
| state (`useState`) | a value React watches; change it and that part of the page is redrawn |
| effect (`useEffect`) | code that runs after the component appears; with `[]`, only once |
| `fetch` | asks an address for data |
| promise, `.then` | "this answer comes later; when it comes, do this" |
| JSON | the text format the API answers in: lists `[...]` and dictionaries `{...}`, like Python's |
| proxy | Vite passing `/api/...` questions on to the API |
| port | the number that tells programs on one PC apart (8000 = API, 5173 = dev, 4173 = preview) |
| `localhost`, `127.0.0.1` | "this PC" |
| build | turning the source files into the few plain files in `dist/` |
| `node_modules` | the downloaded libraries; never edit, never copy, recreate with `npm install` |
