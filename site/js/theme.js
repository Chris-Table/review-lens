/* Loaded in <head> so a saved theme applies before the page paints. */
(function () {
  "use strict";
  const root = document.documentElement;
  try {
    const saved = localStorage.getItem("reviewlens-theme");
    if (saved === "light" || saved === "dark") root.setAttribute("data-theme", saved);
  } catch (error) {
    /* Storage can be blocked; the system theme still applies. */
  }

  document.addEventListener("DOMContentLoaded", function () {
    const button = document.getElementById("theme-toggle");
    if (!button) return;
    const media = window.matchMedia("(prefers-color-scheme: dark)");
    const current = () => root.getAttribute("data-theme") || (media.matches ? "dark" : "light");
    const label = () => {
      button.textContent = current() === "dark" ? "Switch to light theme" : "Switch to dark theme";
    };
    button.addEventListener("click", function () {
      const next = current() === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try {
        localStorage.setItem("reviewlens-theme", next);
      } catch (error) {
        /* Not saved; applies to this page only. */
      }
      label();
    });
    if (media.addEventListener) media.addEventListener("change", label);
    button.hidden = false;
    label();
  });
})();
