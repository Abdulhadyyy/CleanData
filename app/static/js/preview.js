import { $, esc, icon, pager, modal } from "./api.js";
let page = 1,
  mode = "after",
  data,
  save,
  reviewPage = 1;
const size = 8;
function badge(r) {
  const [text, style] = r.remove
    ? ["Remove", "remove"]
    : r.override
      ? ["Keep", ""]
      : r.duplicate_of
        ? ["Duplicate", "duplicate"]
        : r.missing.length
          ? ["Missing", "incomplete"]
          : r.issues.length
            ? ["Check", "incomplete"]
            : r.changed.length
              ? ["Updated", ""]
              : ["Clean", "unchanged"];
  return `<span class="badge ${style}">${text}</span>`;
}
function matches(r, filter) {
  if (filter === "all") return true;
  if (filter === "kept") return !r.remove;
  return Array.isArray(r[filter]) ? r[filter].length : r[filter];
}
function draw() {
  if (!data) return;
  const query = $("#search").value.toLowerCase();
  const rows = data.rows.filter(
    (r) =>
      matches(r, $("#filter").value) &&
      (!query ||
        Object.values(r[mode]).some((v) => v.toLowerCase().includes(query))),
  );
  page = Math.min(page, Math.max(1, Math.ceil(rows.length / size)));
  $("#head").innerHTML =
    "<tr><th>#</th><th>Decision</th>" +
    data.columns.map((c) => `<th title="${esc(c)}">${esc(c)}</th>`).join("") +
    "</tr>";
  $("#body").innerHTML =
    rows
      .slice((page - 1) * size, page * size)
      .map(
        (r) =>
          `<tr data-row="${r.id}" class="${r.remove && mode === "after" ? "removing" : ""}"><td><button class="link" aria-label="Review row ${r.id}">${r.id}</button></td><td>${badge(r)}</td>` +
          data.columns
            .map((c) => {
              const changed = r.changed.includes(c),
                missing = r.missing.includes(c);
              const val = r[mode][c];
              return `<td class="${missing ? "missing" : changed ? "changed" : ""}" title="${esc(changed ? r.before[c] + " → " + r.after[c] : val)}">${val.trim() ? esc(val) : "—"}</td>`;
            })
            .join("") +
          "</tr>",
      )
      .join("") ||
    '<tr><td class="empty" colspan="82">No rows match this filter.</td></tr>';
  $("#pager").innerHTML = pager(page, rows.length, size);
  $("#prev").onclick = () => {
    page--;
    draw();
  };
  $("#next").onclick = () => {
    page++;
    draw();
  };
}
for (const name of ["before", "after"])
  $("#" + name).onclick = () => {
    mode = name;
    $("#before").classList.toggle("active", name === "before");
    $("#after").classList.toggle("active", name === "after");
    draw();
  };
$("#search").oninput = $("#filter").onchange = () => {
  page = 1;
  draw();
};
function inspect(id) {
  const r = data.rows[id - 1];
  modal(
    "Review row " + id,
    `<p>File ${r.source} · ${esc(r.file)} · Row ${r.line}</p><h3>${r.duplicate_of ? "Duplicate of record " + r.duplicate_of : r.changed.length + " changed fields"}</h3>
 <p>${r.missing.length ? "Missing values in " + esc(r.missing.join(", ")) : ""}</p><p>${esc(r.issues.join(" · "))}</p>
 <div class="auditrow"><b>Before</b><b></b><b>After</b></div>` +
      data.columns
        .map(
          (c) =>
            `<p>${esc(c)}</p><div class="auditrow"><span>${esc(r.before[c]) || "—"}</span>${icon("arrow-right")}<span class="${r.changed.includes(c) ? "diff" : ""}">${esc(r.after[c]) || "—"}</span></div>`,
        )
        .join("") +
      `<p>${r.remove ? "Marked for removal · " + esc(r.reasons.join(", ")) : r.override ? "You chose to keep this row." : "This row will be retained."}</p>`,
    `<button id="back">All changes</button>${r.remove || r.override ? `<button class="primary" id="override">${r.override ? "Use rule" : "Keep this row"}</button>` : ""}`,
  );
  $("#back").onclick = review;
  if ($("#override"))
    $("#override").onclick = () =>
      save({
        ...data.plan,
        keep: r.override
          ? data.plan.keep.filter((n) => n !== id)
          : [...data.plan.keep, id],
      });
}
function review() {
  const list = data.rows.filter(
    (r) =>
      r.duplicate_of ||
      r.changed.length ||
      r.missing.length ||
      r.issues.length ||
      r.override,
  );
  reviewPage = Math.min(reviewPage, Math.max(1, Math.ceil(list.length / 30)));
  modal(
    "Review changes",
    `<p>${list.length} rows with edits or flags. Select a row to compare values and review its decision.</p>` +
      list
        .slice((reviewPage - 1) * 30, reviewPage * 30)
        .map(
          (r) =>
            `<button class="reviewrow" data-row="${r.id}"><span>#${r.id} · ${esc(r.file)} · Row ${r.line}</span>${badge(r)}</button>`,
        )
        .join(""),
    `<button id="older" ${reviewPage === 1 ? "disabled" : ""}>Previous</button><button id="newer" ${reviewPage * 30 >= list.length ? "disabled" : ""}>Next</button>`,
  );
  $("#older").onclick = () => {
    reviewPage--;
    review();
  };
  $("#newer").onclick = () => {
    reviewPage++;
    review();
  };
}
$("#review").onclick = () => {
  reviewPage = 1;
  review();
};
for (const node of [$("#body"), $("dialog")])
  node.addEventListener("click", (e) => {
    const tr = e.target.closest("[data-row]");
    if (tr) inspect(+tr.dataset.row);
  });
export function preview(result, update, reset) {
  data = result;
  save = update;
  if (reset) {
    page = 1;
    $("#filter").value = "all";
    $("#search").value = "";
    $("#after").click();
  }
  if ($("#filter").value === "remove" && !data.stats.remove)
    $("#filter").value = "all";
  const s = data.stats;
  $("#decision").textContent =
    `${s.total - s.remove} rows to keep · ${s.remove} to remove`;
  $("#status").textContent =
    `${data.columns.length} columns · ${s.issues} conversion issues · Select a row to inspect it`;
  $("#metrics").innerHTML = [
    ["table-2", "Total rows", s.total, "#3b6cb6", "#eaf2ff"],
    ["copy", "Duplicates", s.duplicates, "#875dbb", "#f4edfc"],
    ["circle-alert", "Missing cells", s.missing, "#cc7913", "#fff4df"],
    ["wand-sparkles", "Rows edited", s.changed, "#09815e", "#e2f6ef"],
  ]
    .map(
      ([glyph, title, value, color, bg]) =>
        `<div class="metric flex"><span class="glyph" style="--tone:${color};--tonebg:${bg}">${icon(glyph)}</span><div><small>${title}</small><strong>${value}</strong></div></div>`,
    )
    .join("");
  const check = data.rows.filter(
    (r) => !r.duplicate_of && (r.missing.length || r.issues.length),
  ).length;
  const groups = [
    [s.total - s.duplicates - check, "Ready", "#16a378"],
    [check, "Needs review", "#e6a03f"],
    [s.duplicates, "Duplicate", "#9971cd"],
  ].filter(([n]) => n);
  $("#bar").innerHTML = groups
    .map(
      ([n, _, color]) => `<span style="flex:${n};background:${color}"></span>`,
    )
    .join("");
  $("#legend").innerHTML = groups
    .map(
      ([n, title, color]) =>
        `<span style="--color:${color}">${title} (${n})</span>`,
    )
    .join("");
  draw();
}
