// Expand/Collapse All controls
(function () {
  const root = document.getElementById('main-article');
  const expandAll = document.getElementById('expand-all');
  const collapseAll = document.getElementById('collapse-all');

  function setAll(open) {
    root.querySelectorAll('details').forEach(d => { d.open = open; });
  }

  expandAll.addEventListener('click', () => setAll(true));
  collapseAll.addEventListener('click', () => setAll(false));

  // Optional: start in "overview" like Org-mode (top level closed, keep nested default closed)
  // Close all, then open only the top-level article sections if you prefer.
  // setAll(false);
})();
