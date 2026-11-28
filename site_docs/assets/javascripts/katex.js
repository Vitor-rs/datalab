/* Renderiza equacoes LaTeX (KaTeX) apenas em delimitadores seguros (sem `$` simples). */
document$.subscribe(function (event) {
  if (typeof renderMathInElement === "undefined") {
    return;
  }
  var target = (event && event.body) || document.body;
  if (!target) {
    return;
  }
  renderMathInElement(target, {
    delimiters: [
      { left: "$$", right: "$$", display: true },
      { left: "\\(", right: "\\)", display: false },
      { left: "\\[", right: "\\]", display: true },
    ],
    throwOnError: false,
  });
});
