/* Habilita ordenacao por clique em tabelas Markdown (excluindo ilhas marimo). */
document$.subscribe(function () {
  if (typeof Tablesort === "undefined") {
    return;
  }
  var tables = document.querySelectorAll("article table:not([class])");
  tables.forEach(function (table) {
    if (!table.closest("marimo-island")) {
      new Tablesort(table);
    }
  });
});
