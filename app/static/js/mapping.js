import { $, $$, esc, icon, modal } from "./api.js";
export function initial(mapping) {
  const columns = [...new Set(mapping.flat())];
  const defaults = {
    Name: "title",
    Email: "lower",
    City: "title",
    Amount: "number",
    "Order date": "date",
  };
  const rules = Object.fromEntries(
    columns.map((c) => [
      c,
      Object.hasOwn(defaults, c) ? ["trim", defaults[c]] : ["trim"],
    ]),
  );
  return {
    mapping,
    rules,
    required: columns.includes("Email") ? ["Email"] : [],
    keys: columns.includes("Customer ID") ? ["Customer ID"] : [],
    keep: [],
    drop_duplicates: false,
    drop_missing: false,
  };
}
export function mapColumns(data, plan, save) {
  modal(
    "Map columns",
    `<p>Use the same destination name across files to merge matching fields. Every source column is preserved. Saving resets cleaning rules and row overrides.</p>
 <datalist id="targets">${[...new Set(plan.mapping.flat())].map((c) => `<option value="${esc(c)}"></option>`).join("")}</datalist>` +
      data.files
        .map(
          (file, i) =>
            `<h3>${esc(file.name)}</h3>` +
            file.headers
              .map(
                (h, j) =>
                  `<label class="maprow"><span>${esc(h)}</span>${icon("arrow-right")}<input maxlength="100" list="targets" value="${esc(plan.mapping[i][j])}"></label>`,
              )
              .join(""),
        )
        .join(""),
    '<button class="primary" id="save">Update mapping</button>',
  );
  $("#save").onclick = () => {
    const inputs = $$(".maprow input");
    const mapping = plan.mapping.map((names) =>
      names.map(() => inputs.shift().value.trim()),
    );
    save(initial(mapping));
  };
}
export function editRules(result, save) {
  const { plan, columns } = result;
  const options = {
    "": "None",
    title: "Title case",
    lower: "Lowercase",
    upper: "Uppercase",
    number: "Number",
    date: "ISO date",
  };
  modal(
    "Cleaning rules",
    `<p>Trim removes extra spaces and clears missing tokens. Dates use day first for slashed dates such as 20/03/2026. Invalid conversions keep the source value.</p>
 <h3>Column settings</h3><div class="editrow"><b>Column</b><b>Trim</b><b>Convert to</b><b>Key</b><b>Required</b></div>` +
      columns
        .map((c, i) => {
          const rules = plan.rules[c] || [];
          return `<div class="editrow item"><span>${esc(c)}</span><input type="checkbox" aria-label="Trim column ${i + 1}" ${rules.includes("trim") ? "checked" : ""}><select aria-label="Conversion ${i + 1}">${Object.entries(
            options,
          )
            .map(
              ([k, v]) =>
                `<option value="${k}" ${rules.includes(k) ? "selected" : ""}>${v}</option>`,
            )
            .join(
              "",
            )}</select><input type="checkbox" aria-label="Match column ${i + 1}" ${plan.keys.includes(c) ? "checked" : ""}><input type="checkbox" aria-label="Require column ${i + 1}" ${plan.required.includes(c) ? "checked" : ""}></div>`;
        })
        .join("") +
      "<p><b>Key</b> determines duplicates after normalization. Leave all keys unchecked to compare full rows. <b>Required</b> determines which blanks count toward removal. Changing these rules clears individual overrides.</p>",
    '<button id="save" class="primary">Update preview</button>',
  );
  $("#save").onclick = () => {
    const next = {
      ...plan,
      rules: Object.create(null),
      keys: [],
      required: [],
      keep: [],
    };
    $$(".editrow.item").forEach((el, i) => {
      const [trim, key, required] = el.querySelectorAll("input");
      const c = columns[i];
      next.rules[c] = [
        trim.checked ? "trim" : "",
        el.querySelector("select").value,
      ].filter(Boolean);
      if (key.checked) next.keys.push(c);
      if (required.checked) next.required.push(c);
    });
    if (!next.required.length) next.drop_missing = false;
    save(next);
  };
}
