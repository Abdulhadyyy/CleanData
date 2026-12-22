import { $, esc, api, icon, error } from "./api.js";
let selected = [],
  loading = false;
export function uploads(onLoad) {
  async function open(files) {
    if (loading) return;
    loading = true;
    const uploader = $("#upload");
    const prior = uploader.innerHTML;
    uploader.disabled = true;
    $("#apply").disabled = true;
    uploader.textContent = "Reading files…";
    try {
      error(null);
      let data;
      if (files) {
        if (
          !files.length ||
          files.length > 8 ||
          files.some((f) => f.size > 5 * 1024 ** 2)
        )
          throw Error("Select 1–8 files, each up to 5 MB.");
        const body = new FormData();
        files.forEach((f) => body.append("files", f));
        data = await api("upload", body);
      } else data = await api("sample", {});
      await onLoad(data);
      selected = files || [];
      $("#count").textContent = data.files.length;
      $("#sources").innerHTML = data.files
        .map((f, i) => {
          const ext = f.name.split(".").pop().toLowerCase();
          return `<div class="flex source"><span class="file ${ext}">${icon("file-spreadsheet")}${ext.toUpperCase()}</span><span><strong title="${esc(f.name)}">${esc(f.name)}</strong><small>${f.count} rows · ${f.headers.length} columns</small></span>${files && files.length > 1 ? `<button class="plain" data-remove="${i}" aria-label="Remove file ${i + 1}">${icon("x")}</button>` : icon("circle-check")}</div>`;
        })
        .join("");
      $("#drop strong").textContent = files
        ? "Add files or browse"
        : "Drop files or browse";
      $("#type").textContent = files ? "Your files" : "Sample data";
    } catch (e) {
      error(e);
    } finally {
      loading = false;
      uploader.innerHTML = prior;
      uploader.disabled = false;
      $("#apply").disabled = !$("#sources").children.length;
    }
  }
  $("#sources").onclick = (e) => {
    const b = e.target.closest("[data-remove]");
    if (b) open(selected.filter((_, i) => i !== Number(b.dataset.remove)));
  };
  const drop = $("#drop"),
    pick = $("#pick");
  let append = false;
  $("#upload").onclick = () => {
    append = false;
    pick.click();
  };
  drop.onclick = () => {
    append = true;
    pick.click();
  };
  pick.onchange = () => {
    if (pick.files.length) open([...(append ? selected : []), ...pick.files]);
    pick.value = "";
  };
  drop.ondragover = (e) => {
    e.preventDefault();
    drop.classList.add("drag");
  };
  drop.ondragleave = () => drop.classList.remove("drag");
  drop.ondrop = (e) => {
    e.preventDefault();
    if (drop.disabled) return;
    drop.classList.remove("drag");
    open([...selected, ...e.dataTransfer.files]);
  };
  $("#sample").onclick = () => open(null);
  return () => open(null);
}
