// Screen 4 (P4.7): events drawn as their uncertainty ranges, one lane per source.
// Plain SVG, no library. Times are shown in IST, the case timezone.
"use strict";

window.TimelineChart = (() => {
  const NS = "http://www.w3.org/2000/svg";
  const IST = 330 * 60000;
  const MIN = 60000;
  const WINDOW = 60 * MIN;
  const LANE_LABEL = 120, PLOT = 860, RIGHT = 16, ROW = 22, GAP = 6, AXIS = 30;
  const CHAR = 7.3; // width of one 12px IBM Plex Mono character, in SVG units
  const ACTIONS = {
    badge_in: "badge in", badge_out: "badge out", logon: "logon", logoff: "logoff",
    usb_connected: "USB in", usb_removed: "USB out", file_copy: "file copy", file_access: "file read",
    upi_debit: "UPI paid", upi_credit: "UPI received", chat_message: "chat", camera_sighting: "sighting",
    web_post: "web post",
  };
  const view = { key: null, start: null };

  const node = (tag, attrs = {}, ...kids) => {
    const n = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    for (const k of kids) n.append(k instanceof Node ? k : document.createTextNode(k));
    return n;
  };
  const clock = (ms, seconds = false) => new Date(ms + IST).toISOString().slice(11, seconds ? 19 : 16);
  const ms = (iso) => Date.parse(iso);
  const mid = (e) => (ms(e.t_min) + ms(e.t_max)) / 2;

  // CCTV overlays are written dd-mm-yyyy HH:MM:SS in local (IST) time.
  function overlayReading(e) {
    const m = /^(\d{2})-(\d{2})-(\d{4}) (\d{2}):(\d{2}):(\d{2})$/.exec(e.original_time || "");
    return m ? Date.UTC(+m[3], +m[2] - 1, +m[1], +m[4], +m[5], +m[6]) - IST : null;
  }

  // Start on the hour-long stretch holding the most evidence that findings or alerts cite.
  function bestStart(events, focus) {
    const times = events.filter((e) => focus.has(e.id)).map(mid);
    const pool = times.length ? times : events.map(mid);
    let best = pool[0] ?? Date.now(), count = -1;
    for (const t of pool) {
      const n = pool.filter((u) => u >= t - 5 * MIN && u <= t - 5 * MIN + WINDOW).length;
      if (n > count) { count = n; best = t - 5 * MIN; }
    }
    return Math.floor((best + IST) / (5 * MIN)) * 5 * MIN - IST;
  }

  function laneKey(e, artifacts) {
    if (e.action === "camera_sighting") return e.fields?.camera || e.artifact_id;
    return e.artifact_id;
  }

  function laneName(key, artifacts) {
    const a = artifacts.find((x) => x.id === key);
    return a ? a.filename.replace(/\.(csv|txt|jsonl)$/, "") : key;
  }

  // Merge same-action events whose ranges touch (nine file copies become one bar).
  function groupLane(list) {
    const groups = [];
    for (const e of [...list].sort((a, b) => ms(a.t_min) - ms(b.t_min))) {
      const last = groups[groups.length - 1];
      if (last && last.action === e.action && e.action !== "web_post" && ms(e.t_min) <= last.t_max) {
        last.events.push(e);
        last.t_max = Math.max(last.t_max, ms(e.t_max));
      } else {
        groups.push({ action: e.action, events: [e], t_min: ms(e.t_min), t_max: ms(e.t_max) });
      }
    }
    return groups;
  }

  function render(container, { key, events, alerts, claims, artifacts, calibrated, onOpen }) {
    const alertIds = new Set(alerts.flatMap((a) => a.event_ids));
    const cited = new Set(claims.flatMap((c) => c.finding?.event_ids || []));
    if (view.key !== key || view.start === null) {
      view.key = key;
      view.start = bestStart(events, new Set([...alertIds, ...cited]));
    }
    const start = view.start, end = start + WINDOW;
    const x = (t) => LANE_LABEL + ((Math.min(Math.max(t, start), end) - start) / WINDOW) * PLOT;
    const inside = events.filter((e) => ms(e.t_max) >= start && ms(e.t_min) <= end);

    const lanes = new Map();
    for (const e of inside) {
      const k = laneKey(e, artifacts);
      if (!lanes.has(k)) lanes.set(k, []);
      lanes.get(k).push(e);
    }

    const chart = node("svg", { class: "tl", role: "group", "aria-label": `Evidence from ${clock(start)} to ${clock(end)} IST` });
    let y = AXIS;
    // Physical access first, then cameras, the computer, money and messages.
    const order = ["door_log", "cctv_still", "pc_event_log", "bank_upi", "chat_export"];
    const rank = ([k, list]) => {
      const a = artifacts.find((x) => x.id === list[0].artifact_id);
      return [order.indexOf(a?.type) + 1 || order.length + 1, String(k)];
    };
    const sorted = [...lanes].sort((p, q) => {
      const [ra, ka] = rank(p), [rb, kb] = rank(q);
      return ra - rb || ka.localeCompare(kb);
    });
    for (const [k, list] of sorted) {
      // Pack bars (and their labels) into as few rows as fit without overlapping.
      const rows = [];
      const placed = groupLane(list).map((g) => {
        const first = g.events[0];
        const actor = first.actor && g.action !== "camera_sighting" ? " · " + first.actor : "";
        const reading = overlayReading(first);
        // A camera bar says what its own clock showed and, when calibrated, where that moves.
        const camera = reading === null ? "" : first.calibration
          ? ` · overlay ${clock(reading, true)} → ${clock(mid(first), true)} ± ${first.calibration.uncertainty_s} s`
          : ` · overlay ${clock(reading, true)}, uncalibrated ± 10 min`;
        const label = ACTIONS[g.action] + (g.events.length > 1 ? " ×" + g.events.length : "") + actor + camera;
        const x0 = x(g.t_min), x1 = Math.max(x(g.t_max), x0 + 3);
        const width = label.length * CHAR + 6;
        // Near the right edge the label goes to the left of its bar instead.
        const flip = x1 + width > LANE_LABEL + PLOT + RIGHT && x0 - width > LANE_LABEL;
        const left = flip ? x0 - width : x0, reach = flip ? x1 : x1 + width;
        let row = rows.findIndex((r) => r < left - 4);
        if (row < 0) { row = rows.length; rows.push(0); }
        rows[row] = reach;
        return { g, label, x0, x1, row, flip };
      });
      const height = Math.max(1, rows.length) * (ROW + GAP);
      chart.append(node("rect", { class: "tl-lane", x: 0, y: y - GAP / 2, width: LANE_LABEL + PLOT + RIGHT, height }));
      chart.append(node("text", { class: "tl-lane-name", x: 8, y: y + ROW / 2 + 4 }, laneName(k, artifacts)));

      for (const { g, label, x0, x1, row, flip } of placed) {
        const top = y + row * (ROW + GAP);
        const flagged = g.events.some((e) => alertIds.has(e.id));
        const tone = flagged ? "alert" : g.events.some((e) => cited.has(e.id)) ? "cited" : "plain";
        const first = g.events[0];
        const tip = g.events.map((e) => `${e.locator}: ${e.original_time} ${e.original_tz} → ${clock(ms(e.t_min), true)}–${clock(ms(e.t_max), true)} IST`
          + (e.calibration ? ` (calibrated ${e.calibration.offset_s >= 0 ? "+" : ""}${e.calibration.offset_s} s ± ${e.calibration.uncertainty_s} s)` : "")).join("\n");
        const bar = node("g", { class: `tl-bar ${tone}`, tabindex: "0", role: "button",
          "aria-label": `${label}, ${clock(g.t_min, true)} to ${clock(g.t_max, true)}. Open ${first.locator}` },
          node("title", {}, tip),
          node("rect", { x: x0, y: top, width: x1 - x0, height: ROW, rx: 3 }),
          node("text", flip ? { x: x0 - 6, y: top + ROW / 2 + 4, "text-anchor": "end" } : { x: x1 + 6, y: top + ROW / 2 + 4 }, label));
        const open = () => onOpen(first);
        bar.addEventListener("click", open);
        bar.addEventListener("keydown", (ev) => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); open(); } });
        chart.append(bar);

        // A calibrated camera reading keeps a marker where its own clock put it.
        const reading = first.calibration ? overlayReading(first) : null;
        if (reading !== null && reading >= start && reading <= end) {
          const rx = x(reading);
          chart.append(node("line", { class: "tl-original", x1: rx, x2: rx, y1: top + 1, y2: top + ROW - 1 }));
          if (Math.abs(rx - x0) > 2) chart.append(node("line", { class: "tl-shift", x1: rx, x2: x0, y1: top + ROW / 2, y2: top + ROW / 2 }));
        }
      }
      y += height;
    }

    // Axis on top: a tick every 5 minutes, a label every 10.
    const axis = node("g", { class: "tl-axis" });
    for (let t = start; t <= end; t += 5 * MIN) {
      const tx = x(t);
      axis.append(node("line", { x1: tx, x2: tx, y1: AXIS - 6, y2: y }));
      if ((t - start) % (10 * MIN) === 0) axis.append(node("text", { x: tx, y: AXIS - 12, "text-anchor": "middle" }, clock(t)));
    }
    chart.prepend(axis);
    chart.setAttribute("viewBox", `0 0 ${LANE_LABEL + PLOT + RIGHT} ${y + 4}`);
    chart.setAttribute("width", LANE_LABEL + PLOT + RIGHT);

    const outside = events.length - inside.length;
    const pan = (delta) => () => { view.start += delta; render(container, { key, events, alerts, claims, artifacts, calibrated, onOpen }); };
    const html = (tag, attrs, ...kids) => {
      const n = document.createElement(tag);
      for (const [k, v] of Object.entries(attrs)) k === "onclick" ? n.addEventListener("click", v) : n.setAttribute(k, v);
      n.append(...kids);
      return n;
    };
    const controls = html("div", { class: "tl-controls" },
      html("button", { type: "button", onclick: pan(-30 * MIN) }, "← 30 min"),
      html("strong", {}, `${clock(start)}–${clock(end)} IST`),
      html("button", { type: "button", onclick: pan(30 * MIN) }, "30 min →"),
      html("span", { class: "muted" }, `${inside.length} events shown, ${outside} outside this window. Clock calibration ${calibrated ? "on" : "off"}.`));
    const legend = html("p", { class: "tl-legend muted" },
      html("span", { class: "key alert" }), " In a timeline alert  ",
      html("span", { class: "key cited" }), " Cited by a finding  ",
      html("span", { class: "key plain" }), " Other  ",
      html("span", { class: "key original" }), " Camera overlay before calibration. Bars span each record's uncertainty range; select one to open its source row.");
    container.replaceChildren(controls, html("div", { class: "tl-scroll" }, chart), legend);
  }

  return { render };
})();
