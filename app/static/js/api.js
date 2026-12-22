export const $ = (selector) => document.querySelector(selector);
export const $$ = (selector) => [...document.querySelectorAll(selector)];
export function esc(value) {
  return String(value ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
}
export function icon(name) {
  return `<svg class="ico" aria-hidden="true"><use href="/static/assets/icons.svg#${name}"/></svg>`;
}
export async function api(path, body) {
  const form = body instanceof FormData;
  const res = await fetch(
    "/api/" + path,
    body === undefined
      ? {}
      : {
          method: "POST",
          headers: {
            "X-Workspace": "local",
            ...(form ? {} : { "Content-Type": "application/json" }),
          },
          body: form ? body : JSON.stringify(body),
        },
  );
  const data = await res
    .json()
    .catch(() => ({ detail: "Unexpected server response." }));
  if (!res.ok)
    throw new Error(
      Array.isArray(data.detail)
        ? data.detail.map((e) => e.msg).join(" ")
        : data.detail,
    );
  return data;
}
export function error(e) {
  const box = $("#error");
  box.hidden = !e;
  box.textContent = e?.message || "";
  if (e) box.scrollIntoView({ block: "nearest" });
}
export function modal(title, body, footer = "") {
  const dialog = $("dialog");
  dialog.innerHTML = `<div class="dialogtitle"><h2>${esc(title)}</h2><button class="plain" aria-label="Close" id="close">${icon("x")}</button></div><div class="dialogbody">${body}</div>${footer ? `<footer>${footer}</footer>` : ""}`;
  $("#close").onclick = () => dialog.close();
  if (!dialog.open) dialog.showModal();
  $(".dialogbody").scrollTop = 0;
}
export function pager(page, count, size) {
  const end = Math.max(1, Math.ceil(count / size));
  return `<span>${count ? (page - 1) * size + 1 : 0}–${Math.min(page * size, count)} of ${count} ${count === 1 ? "row" : "rows"}</span><div class="flex"><button aria-label="Previous page" class="square" id="prev" ${page === 1 ? "disabled" : ""}>${icon("chevron-left")}</button> <span>Page ${page} of ${end}</span><button aria-label="Next page" class="square" id="next" ${page >= end ? "disabled" : ""}>${icon("chevron-right")}</button></div>`;
}
