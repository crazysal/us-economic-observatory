"use strict";
(() => {
  const $ = (id) => document.getElementById(id);
  const make = (tag, cls, text) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  };
  const append = (node, ...children) => { node.append(...children); return node; };
  const link = (href, label, cls) => {
    const a = make("a", cls, label);
    a.href = href;
    return a;
  };
  const metricLink = (id, label) => {
    const a = link("#metric-" + id, label, "metric-jump");
    a.dataset.metric = id;
    return a;
  };
  const pct = (v) => v === null ? "—" : (v > 0 ? "+" : v < 0 ? "−" : "") +
    Math.abs(v).toLocaleString("en-US", {minimumFractionDigits: 1, maximumFractionDigits: 1}) + "%";
  const date = (iso) => new Date(iso + "T12:00:00Z").toLocaleDateString("en-US", {year:"numeric", month:"short", timeZone:"UTC"});
  const period = (ob, metric) => metric.period_basis === "CY" ? String(ob.year) : date(ob.period_start);
  const titleCase = (s) => s ? s[0].toUpperCase() + s.slice(1).replaceAll("_", " ") : "Unavailable";

  try {
    const b = JSON.parse($("evidence-data").textContent);
    if (b.schema_version !== 1) throw new Error("Unsupported publication schema");
    const metrics = b.metrics, obs = b.observations, sources = b.sources;
    const order = ["ahe", "cpi", "real_ahe", "food_cpi", "house_hpi", "median_income"];
    const names = {
      ahe: "Nominal hourly pay", cpi: "Overall prices", real_ahe: "Real hourly pay",
      food_cpi: "Grocery prices", house_hpi: "House prices", median_income: "Median household income",
    };
    const colors = {ahe:"", cpi:"price", real_ahe:"real", food_cpi:"price", house_hpi:"home"};
    for (const m of order) if (!metrics[m]) throw new Error("Missing intended metric " + m);
    document.querySelectorAll("a[data-source]").forEach(a => { a.href = metrics[a.dataset.source].method_url; });
    const rows = (id) => Object.values(obs).filter(o => o.metric_id === id).sort((x,y) => x.year-y.year);
    const latest = (id) => rows(id).filter(o => o.disposition === "allow").at(-1);
    const prev = (id) => obs[id + ":" + (latest(id).year - 1)];
    const getComp = (id, field) => latest(id).comparisons[field];
    const yr = latest("ahe").year;
    const start = b.comparison_anchors[0];
    let baseline = start, selected = "ahe", selectedOb = latest(selected).id;
    const unit = (m) => m.series_unit || m.unit;
    function level(m, x, exact = false) {
      if (x === null) return "—";
      const currency = m.unit.includes("USD");
      let places = exact ? 8 : currency ? (m.metric_id === "median_income" ? 0 : 2) : 2;
      return (currency ? "$" : "") + x.toLocaleString("en-US", {
        maximumFractionDigits: places,
        minimumFractionDigits: exact || m.metric_id === "median_income" ? 0 : places
      });
    }
    const timeLabel = (id) => period(latest(id), metrics[id]);
    const preliminary = (id) => latest(id).status === "preliminary" ? " · preliminary" : "";
    const rangeLabel = (id, anchor) => {
      const o = latest(id), a = obs[id + ":" + anchor];
      return period(a,metrics[id]) + "–" + period(o,metrics[id]);
    };

    // Chart values are precomputed, reviewed comparisons. The only arithmetic here is
    // converting data coordinates to visual bar widths, rounding labels and formatting.
    function bars(host, specs, max) {
      host.replaceChildren();
      for (const spec of specs) {
        const m = metrics[spec.id], o = latest(spec.id);
        const c = o.comparisons["from_" + baseline];
        if (c.disposition !== "allow" || c.value === null || c.value < 0 || c.value > max)
          throw new Error("Unsupported comparison for this reviewed chart: " + spec.id);
        const row = make("div", "bar-row");
        const label = append(make("div", "bar-label"), metricLink(spec.id, spec.label || names[spec.id]), make("strong", "", pct(c.value)));
        const track = make("div", "bar-track");
        const fill = make("div", "bar-fill " + colors[spec.id]);
        fill.style.setProperty("--bar-width", (c.value / max * 100) + "%");
        track.setAttribute("aria-hidden","true");
        track.append(fill);
        row.append(label, track, make("div", "bar-meta", spec.meta || rangeLabel(spec.id,baseline) +
          preliminary(spec.id) + (spec.id === "real_ahe" ? " · derived proxy" : "")));
        host.append(row);
      }
      const axis = make("div", "axis");
      axis.setAttribute("aria-hidden","true");
      for (let i=0;i<=4;i++) axis.append(make("span","",(i*max/4)+"%"));
      host.append(axis);
    }

    function renderBaseline() {
      $("pay-period").textContent = "November " + baseline + " to November " + yr + " · change from baseline";
      $("food-period").textContent = "November " + baseline + "–" + yr;
      $("housing-period").textContent = "Separate matched-year windows, " + baseline + "–" + yr;
      bars($("pay-bars"), [{id:"ahe"},{id:"cpi"},{id:"real_ahe"}],40);
      bars($("food-bars"), [{id:"food_cpi"},{id:"cpi"},{id:"ahe"}],40);
      bars($("housing-bars"), [{id:"house_hpi"},{id:"ahe"}],80);
      // Use the two explicitly reviewed anchor interpretations; do not invent an index.
      $("housing-interpretation").textContent = baseline === 2019
        ? "Over the longer window, house-price growth was much greater than nominal pay growth."
        : "Since 2022, house-price growth was slightly below nominal pay growth. The earlier gap is not the same as today's change.";
    }
    for (const anchor of b.comparison_anchors) {
      const label = make("label"), input = make("input"), span = make("span","",String(anchor));
      input.type = "radio"; input.name = "baseline"; input.value = String(anchor); input.checked = anchor === baseline;
      input.addEventListener("change",() => { baseline = anchor; renderBaseline(); });
      label.append(input,span); $("baselines").append(label);
    }
    $("edition-label").textContent = "Evidence " + b.release_id;
    $("hero-period").textContent = start + "–" + yr;
    $("hero-recent").textContent = pct(getComp("real_ahe","yoy").value);
    $("hero-recent-period").textContent = "(" + rangeLabel("real_ahe",yr-1) + ")";
    $("real-definition").textContent = metrics.real_ahe.scope + " AHE ÷ CPI × 100; national proxy, not a personal cost-of-living estimate.";
    $("recent-explainer").textContent = "Nominal hourly earnings increased, but overall prices rose more over the same period. Adjusting for inflation, the hourly earnings proxy fell.";
    $("recent-note").textContent = rangeLabel("ahe",yr-1) + " · U.S., seasonally adjusted; sources: BLS CES and CPI-U. Latest earnings are preliminary. The inflation-adjusted figure is derived from both series, not a subtraction of the two growth rates.";
    for (const id of ["ahe","cpi","real_ahe"]) {
      const stat = make("div","recent-stat");
      stat.append(metricLink(id,names[id]),make("strong",colors[id],pct(getComp(id,"yoy").value)),make("small","",id === "real_ahe" ? "Inflation-adjusted proxy" : id === "cpi" ? "All-items CPI-U" : "Private payroll average"));
      $("recent-grid").append(stat);
    }
    const income = latest("median_income"), incomePrev = prev("median_income"), im = metrics.median_income;
    $("income-copy").textContent = "Real median household income increased in " + income.year + " compared with " + incomePrev.year + ". That is evidence of improvement on one measure, even while more recent real hourly pay weakened.";
    const incNums = make("div","income-numbers");
    for (const o of [incomePrev,income]) {
      if (o === income) incNums.append(make("span","income-arrow","→"));
      incNums.append(append(make("div","income-number"),make("small","",String(o.year)),make("strong","",level(im,o.value))));
    }
    $("income-visual").append(make("h3","","Real median household income"),incNums,
      append(make("p","income-change",pct(income.comparisons.yoy.value)+" "),make("span","","year over year")),
      append(make("p","chart-source","U.S. annual household money income, 2025 USD. Source: "),link(im.method_url,"U.S. Census Bureau")));
    renderBaseline();

    for (const id of order) {
      const option = make("option","",metrics[id].label);
      option.value = id; $("metric-select").append(option);
    }
    function formatStatus(o) {
      if (o.disposition !== "allow") return titleCase(o.disposition === "blocked" ? "withheld" : o.disposition);
      return titleCase(o.status);
    }
    function showObservation(ob) {
      selectedOb = ob.id;
      document.querySelectorAll(".status-button").forEach(btn => btn.setAttribute("aria-pressed",String(btn.dataset.id === ob.id)));
      const host = $("observation-detail"), m = metrics[ob.metric_id];
      host.replaceChildren(make("h4","",m.label+" · "+period(ob,m)));
      if (ob.disposition !== "allow") {
        host.append(make("p","",ob.reason));
        return;
      }
      host.append(make("p","",level(m,ob.value,true) + " " + unit(m) + " · " + formatStatus(ob)),
        make("p","","Observation period: "+ob.period_start+" to "+ob.period_end+" · vintage "+b.release_id));
      const ul = make("ul");
      for (const ref of ob.source_refs) {
        const s = sources[ref];
        const li = make("li");
        li.append(link(s.url,s.publisher + " ("+s.series_code+")"), document.createTextNode(" · release "+s.release_date+" · "+s.locator));
        ul.append(li);
      }
      host.append(ul);
      const details = make("details"), summary = make("summary","","Trace exact research lineage");
      details.append(summary,make("p","","Qualified observations: "),
        make("code","",ob.observation_refs.join("; ")),
        make("p","","Canonical observation IDs: "),make("code","",ob.canonical_refs.join("; ")),
        make("p","","Operation: "+ob.operation+"; parent status: "+ob.parent_status),
        make("p","","Historical research includes mirror provenance; only verified original federal levels are used here."));
      for (const ref of ob.source_refs) {
        details.append(append(make("p"),link(sources[ref].research_url,ref)));
      }
      host.append(details);
    }

    function renderExplorer() {
      const m = metrics[selected], field = $("comparison-select").value, all = rows(selected);
      $("metric-select").value = selected;
      const desc = $("metric-description");
      desc.replaceChildren(make("h3","",m.label),
        make("p","",m.scope + " " + m.seasonal_adjustment + " · " + (m.price_basis === "not applicable" ? unit(m) : m.price_basis)),
        append(make("p"),link(m.method_url,"Original source or method"),document.createTextNode(" · "+m.method_locator)));
      $("table-unit").textContent = "(" + unit(m) + ")";
      $("table-caption").textContent = "Selected " + (m.period_basis === "CY" ? "calendar years" : m.period_basis === "NOV" ? "November observations" : "September observations") + " · United States · " + b.release_id + ". Bars show levels relative to zero and the largest eligible level; not inflation rates.";
      $("comparison-heading").textContent = field === "yoy" ? "Year over year" : "Since "+field.slice(-4);
      const tbody = $("indicator-table").tBodies[0];
      tbody.replaceChildren();
      const max = Math.max(...all.filter(o => o.disposition === "allow").map(o => o.value));
      for (const ob of all) {
        const tr = make("tr"), th = make("th","",period(ob,m)); th.scope = "row";
        const val = make("td");
        if (ob.disposition === "allow") {
          const track = make("div","level-track"), fill = make("i");
          fill.style.setProperty("--bar-width",ob.value/max*100+"%"); track.append(fill);
          track.setAttribute("aria-hidden","true");
          val.append(append(make("div","level-wrap"),make("span","",level(m,ob.value)),track));
        } else val.append(make("span","missing-text","—"));
        const c = ob.comparisons[field], comp = make("td","",pct(c.value));
        if (c.value === null) comp.append(make("small","missing-text",c.disposition === "withheld" ? "Withheld" : "Unavailable"));
        else if (c.status === "preliminary") comp.append(make("small","warning-text","Preliminary"));
        const status = make("td");
        const btn = make("button","status-button"+(ob.status === "preliminary" ? " warning-text" : ""),formatStatus(ob));
        btn.type="button"; btn.dataset.id = ob.id;
        btn.setAttribute("aria-label","View evidence for "+period(ob,m)+": "+formatStatus(ob));
        btn.setAttribute("aria-pressed","false");
        btn.addEventListener("click",() => showObservation(ob));
        status.append(btn);
        tr.append(th,val,comp,status); tbody.append(tr);
      }
      showObservation(obs[selectedOb]?.metric_id === selected ? obs[selectedOb] : latest(selected));
    }
    $("metric-select").addEventListener("change",() => { selected = $("metric-select").value; selectedOb = latest(selected).id; location.hash="metric-"+selected; renderExplorer(); });
    $("comparison-select").addEventListener("change",renderExplorer);
    function route() {
      const hash = location.hash.slice(1);
      if (!hash.startsWith("metric-")) return;
      const id = hash.slice(7);
      if (!metrics[id]) return;
      selected=id; selectedOb=latest(id).id; renderExplorer();
      $("evidence").scrollIntoView();
    }
    window.addEventListener("hashchange",route);
    document.addEventListener("click",e => {
      const a = e.target.closest("a[data-metric]");
      if (a && location.hash === a.hash) { e.preventDefault(); route(); }
    });
    function download(name, contents, type) {
      const url = URL.createObjectURL(new Blob([contents],{type}));
      const a = make("a"); a.href=url;a.download=name;document.body.append(a);a.click();a.remove();
      setTimeout(()=>URL.revokeObjectURL(url),5000);
    }
    const csvCell = (v) => '"' + String(v ?? "").replaceAll('"','""') + '"';
    $("download-csv").addEventListener("click",() => {
      const m = metrics[selected];
      const header = ["release_id","metric_id","geography","period_start","period_end","value","unit","status","parent_status",
        "yoy_pct","yoy_disposition","from_2019_pct","from_2019_disposition","from_2022_pct","from_2022_disposition",
        "source_refs","observation_refs","publisher_urls","definition_version","seasonal_adjustment","price_basis"];
      const lines = [header];
      for (const ob of rows(selected).filter(o=>o.disposition==="allow")) {
        lines.push([b.release_id,selected,m.geography,ob.period_start,ob.period_end,ob.value,unit(m),ob.status,ob.parent_status,
          ob.comparisons.yoy.value,ob.comparisons.yoy.disposition,
          ob.comparisons.from_2019.value,ob.comparisons.from_2019.disposition,
          ob.comparisons.from_2022.value,ob.comparisons.from_2022.disposition,
          ob.source_refs.join(";"),ob.observation_refs.join(";"),ob.source_refs.map(r=>sources[r].url).join(";"),
          m.definition_version,m.seasonal_adjustment,m.price_basis]);
      }
      download(b.release_id+"-"+selected+".csv",lines.map(r=>r.map(csvCell).join(",")).join("\r\n")+"\r\n","text/csv;charset=utf-8");
    });
    $("download-json").addEventListener("click",() => download(b.release_id+"-worker-household.json",JSON.stringify(b,null,2),"application/json"));

    $("coverage-summary").textContent = b.coverage.allow+" reviewed numeric observations across "+Object.keys(metrics).length+
      " indicators. All other candidate observations are withheld, reference-only or unavailable; no estimates fill the gaps.";
    for (const row of b.omissions) {
      $("omissions").append(make("li","",row.label+": "+row.reason));
    }
    const pairs = [["ahe","BLS — earnings"],["cpi","BLS — consumer prices"],["food_cpi","BLS — food at home"],["house_hpi","FHFA — purchase-only HPI"],["median_income","U.S. Census Bureau — household income"]];
    for (const [id,label] of pairs) $("publishers").append(append(make("li"),link(metrics[id].method_url,label)));
    $("method-cutoff").textContent = "Evidence vintage "+b.release_id+" · cutoff "+b.cutoff.slice(0,10)+" (Pacific). Historical research and original agency releases remain linked; this is a prototype, not a final publication.";
    renderExplorer();
    $("experience").hidden = false;
    route();
  } catch (error) {
    $("load-error").hidden = false;
    console.error(error);
  }
})();
