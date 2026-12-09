// Peer-redesign UI layer (2026-12-10): dropzone microcopy + mobile sticky
// download bar. Pure presentation — no encoding logic lives here.
import { trackDownload } from "./analytics";

export function initPeerUi(): void {
  document.querySelectorAll<HTMLElement>(".dropzone, .transparent-dropzone").forEach((dz) => {
    if (dz.parentElement?.querySelector(".dropzone-micro")) return;
    const micro = document.createElement("p");
    micro.className = "dropzone-micro";
    micro.textContent = "Up to 20 MB per file · 0 bytes uploaded — converted locally in this tab · paste an image with Ctrl+V";
    dz.insertAdjacentElement("afterend", micro);
  });

  // Mobile sticky download bar: mirrors the in-page download/ZIP action.
  const bar = document.createElement("div");
  bar.className = "sticky-download-bar";
  bar.hidden = true;
  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = "primary-button";
  btn.textContent = "Download";
  bar.append(btn);
  document.body.append(bar);
  let target: HTMLButtonElement | null = null;
  btn.addEventListener("click", () => { if (target) target.click(); });

  const refresh = (): void => {
    const zip = document.querySelector<HTMLButtonElement>("#webpPageZip:not([hidden])");
    const single = document.querySelector<HTMLButtonElement>(".webp-output-row .webp-output-actions button, #transparentDownload:not([disabled]), #bgZip:not([hidden])");
    target = zip && !zip.hidden ? zip : single;
    if (!target) { if (!bar.hidden) bar.hidden = true; return; }
    const results = document.querySelectorAll(".webp-output-row.is-ready, .webp-output-row.is-substituted").length;
    const label = zip && !zip.hidden ? `Download ZIP (${results} files)` : (target.textContent?.trim() || "Download");
    // Guard every write: this refresh runs from a body-wide MutationObserver,
    // so an unconditional textContent/hidden write re-triggers itself forever.
    if (btn.textContent !== label) btn.textContent = label;
    if (bar.hidden) bar.hidden = false;
  };
  new MutationObserver(refresh).observe(document.body, { subtree: true, attributes: true, childList: true, attributeFilter: ["hidden", "disabled", "class"] });
  refresh();
}
