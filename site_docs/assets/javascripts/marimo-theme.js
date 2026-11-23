/* Sincroniza a paleta claro/escuro do Material for MkDocs com `@marimo-team/islands`. */
(function () {
  function syncMarimoTheme() {
    var body = document.body;
    if (!body) {
      return;
    }
    var isDark = body.getAttribute("data-md-color-scheme") === "slate";
    document.documentElement.classList.toggle("dark", isDark);
    document.documentElement.classList.toggle("dark-theme", isDark);
  }

  function init() {
    syncMarimoTheme();
    if (!document.body || typeof MutationObserver === "undefined") {
      return;
    }
    var observer = new MutationObserver(syncMarimoTheme);
    observer.observe(document.body, {
      attributes: true,
      attributeFilter: ["data-md-color-scheme"],
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
