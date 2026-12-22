import { $, $$, esc, icon, api, error, modal } from "./api.js";
import { uploads } from "./upload.js";
import { initial, mapColumns, editRules } from "./mapping.js";
import { preview } from "./preview.js";
let session, result;
function lock(busy) {
  for (const el of $$(
    "main button, main input, #sample, dialog button, main select",
  ))
    el.disabled = busy;
}
function setRules() {
  const p = result.plan;
  const groups = {
    trim: "Trim whitespace",
    title: "Title case",
    lower: "Lowercase",
    upper: "Uppercase",
    number: "Format numbers",
    date: "Standardize dates",
  };
  $("#rules").innerHTML =
    Object.entries(groups)
      .map(([key, title]) => {
        const fields = Object.keys(p.rules).filter((c) =>
          p.rules[c].includes(key),
        );
        return fields.length
          ? `<div class="flex rule" title="${esc(fields.join(", "))}">${icon("check")}${title}<small>${fields.length} ${fields.length === 1 ? "column" : "columns"}</small></div>`
          : "";
      })
      .join("") || "<p>No conversions selected.</p>";
  $("#duplicates").checked = p.drop_duplicates;
  $("#missing").checked = p.drop_missing;
  $("#conditions").textContent =
    "Match on " +
    (p.keys.join(" + ") || "all columns") +
    " · Required fields: " +
    (p.required.join(", ") || "none");
}
async function refresh(plan, source = session) {
  const reset = source !== session;
  lock(true);
  error(null);
  try {
    const next = await api("preview/" + source.id, plan);
    session = source;
    result = next;
    $("dialog").close();
  } catch (e) {
    if ($("dialog").open) {
      $(".dialogbody .alert")?.remove();
      $(".dialogbody").insertAdjacentHTML(
        "afterbegin",
        '<div class="alert">' + esc(e.message) + "</div>",
      );
      $(".dialogbody").scrollTop = 0;
    } else error(e);
    if (reset) throw e;
  } finally {
    lock(false);
    if (result) {
      setRules();
      preview(result, refresh, reset);
    }
  }
}
$("#mapping").onclick = () => mapColumns(session, result.plan, refresh);
$("#edit").onclick = () => editRules(result, refresh);
for (const key of ["duplicates", "missing"])
  $("#" + key).onchange = (e) => {
    if (key === "missing" && !result.plan.required.length) {
      e.target.checked = false;
      editRules(result, refresh);
      $(".dialogbody").insertAdjacentHTML(
        "afterbegin",
        '<div class="alert">Select a required field first. Then enable removal of incomplete rows.</div>',
      );
      return;
    }
    refresh({ ...result.plan, ["drop_" + key]: e.target.checked, keep: [] });
  };
$("#apply").onclick = () => {
  const s = result.stats;
  modal(
    "Apply cleaning rules?",
    `<p>Write <b>${s.total - s.remove} of ${s.total} rows</b> to a new dataset. The audit report records all decisions. Original files stay unchanged.</p><h3>${s.remove} rows marked for removal</h3><p>${s.duplicates} duplicate rows · ${s.missing} missing cells · ${s.issues} conversion issues</p>${s.remove ? '<h3><label class="check"><input type="checkbox" id="approve"> I approve the marked removals</label></h3>' : ""}`,
    `<button id="cancel">Cancel</button><button class="primary" id="confirm" ${s.remove ? "disabled" : ""}>Create exports</button>`,
  );
  $("#cancel").onclick = () => $("dialog").close();
  if (s.remove)
    $("#approve").onchange = (e) =>
      ($("#confirm").disabled = !e.target.checked);
  $("#confirm").onclick = async () => {
    const btn = $("#confirm");
    btn.disabled = true;
    btn.textContent = "Writing files…";
    const snapshot = result;
    try {
      const job = await api("apply/" + snapshot.input + "/" + snapshot.id, {
        confirm: "apply",
      });
      modal(
        "Exports ready",
        `<p>${job.count} rows saved · ${snapshot.stats.remove} removed. Download the cleaned data and review the audit trail.</p><div class="downloads">` +
          ["cleaned.csv", "cleaned.xlsx", "audit.csv", "report.json"]
            .map(
              (name) =>
                `<a class="btn" href="/api/exports/${job.id}/${name}" download>${icon("download")}${name}</a>`,
            )
            .join("") +
          "</div>",
      );
    } catch (e) {
      $("dialog").close();
      error(e);
    }
  };
};
$("#help").onclick = () =>
  modal(
    "Workspace guide",
    "<p><b>Import files</b> starts a new dataset. Drop additional files into Source files to append them. The first upload replaces the sample. Changing files resets the rules.</p><p><b>Map columns</b> matches fields across files. Review automatic suggestions before cleaning. Edit lets you choose each normalization, matching key and required field.</p><p>Green cells show edits. Amber cells mark missing values. A row may have several flags. The quality bar groups duplicates first. Click any row to inspect every change.</p><p><b>After</b> strikes through proposed removals. Use Output only to hide these rows. Changing removal rules clears individual overrides. Downloads always use the full output, independent of search and filters.</p>",
  );
const start = uploads((data) => refresh(initial(data.mapping), data));
for (const control of $$("#mapping,#edit,#duplicates,#missing,#review,#apply"))
  control.disabled = true;
start();
