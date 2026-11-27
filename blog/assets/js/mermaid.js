async function renderDiagrams() {
  const blocks = document.querySelectorAll('.article-body--markdown pre > code.language-mermaid');
  const { default: mermaid } = await import('https://cdn.jsdelivr.net/npm/mermaid@12.4.0/dist/mermaid.esm.min.mjs');
  mermaid.initialize({
    startOnLoad: false,
    theme: 'dark',
    securityLevel: 'strict',
    suppressErrorRendering: true,
  });
  await document.fonts.ready;

  for (const [index, code] of blocks.entries()) {
    try {
      const { svg } = await mermaid.render(`blog-mermaid-${index + 1}`, code.textContent);
      const diagram = document.createElement('div');
      diagram.className = 'markdown-mermaid';
      diagram.innerHTML = svg;
      code.parentElement.replaceWith(diagram);
    } catch {
      // Keep this code block visible and continue with the remaining diagrams.
    }
  }
}

renderDiagrams().catch(() => {
  // If Mermaid cannot load, the article already contains the original code.
});
