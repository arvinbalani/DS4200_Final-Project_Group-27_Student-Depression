// Renders every Altair/Vega-Lite chart on the page.
// Any element with data-spec="charts/your_chart.json" is picked up automatically,
// so adding a figure never requires editing this file.

document.querySelectorAll("[data-spec]").forEach(async (el) => {
  const path = el.dataset.spec;
  try {
    const res = await fetch(path);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const spec = await res.json();
    await vegaEmbed(el, spec, { actions: false, renderer: "svg" });
  } catch (err) {
    el.innerHTML =
      `<p class="chart-error">Chart failed to load from <code>${path}</code> (${err.message}). ` +
      `If you opened index.html directly, run <code>python -m http.server</code> in the repo folder ` +
      `and open http://localhost:8000 instead.</p>`;
    console.error(err);
  }
});
