const state = { templates: [], reports: [], settings: {}, editingTemplateId: null, currentReportId: null, logoData: null };
const $ = id => document.getElementById(id);
const esc = value => String(value ?? "").replace(/[&<>"']/g, ch => ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;" }[ch]));
const dateFmt = value => value ? new Date(value).toLocaleString(undefined, { dateStyle:"medium", timeStyle:"short" }) : "—";

function toast(message, type = "success") {
  const el = document.createElement("div"); el.className = `toast ${type}`; el.textContent = message;
  $("toastRegion").appendChild(el); setTimeout(() => el.remove(), 3800);
}
function setConnection(ok, text) {
  const el = document.querySelector(".connection"); el.classList.toggle("online", ok); $("connectionText").textContent = text;
}
function showPage(name) {
  document.querySelectorAll(".page").forEach(p => p.classList.remove("active"));
  const page = $(`page-${name}`); if (page) page.classList.add("active");
  document.querySelectorAll(".nav-item").forEach(b => b.classList.toggle("active", b.dataset.page === name));
  const labels = { dashboard:"Overview", templates:"Report templates", reports:"Reports", settings:"Laboratory profile", create:"Create report", "template-editor":"Template editor", preview:"Report preview" };
  $("breadcrumbCurrent").textContent = labels[name] || name;
  $("sidebar").classList.remove("open");
  if (name === "dashboard") loadDashboard();
  if (name === "templates") renderTemplates();
  if (name === "reports") renderReports();
  if (name === "settings") loadSettings();
  if (name === "create") prepareCreate();
}
function go(name) { showPage(name); }
document.querySelectorAll("[data-page]").forEach(b => b.addEventListener("click", () => go(b.dataset.page)));
document.querySelectorAll("[data-go]").forEach(b => b.addEventListener("click", () => go(b.dataset.go)));
$("mobileMenu").addEventListener("click", () => $("sidebar").classList.toggle("open"));
$("refreshBtn").addEventListener("click", refreshAll);
$("newReportBtn").addEventListener("click", () => go("create"));
$("quickCreate").addEventListener("click", () => go("create"));
$("reportsNewBtn").addEventListener("click", () => go("create"));
$("cancelCreate").addEventListener("click", () => go("dashboard"));
$("backToReports").addEventListener("click", () => go("reports"));
$("downloadPdf").addEventListener("click", () => {
  if (state.currentReportId) window.open(api.pdfUrl(state.currentReportId), "_blank", "noopener");
});
$("addTemplateBtn").addEventListener("click", () => openTemplateEditor());
$("cancelTemplate").addEventListener("click", () => go("templates"));
$("formatJson").addEventListener("click", () => {
  try { $("templateJson").value = JSON.stringify(JSON.parse($("templateJson").value), null, 2); }
  catch (e) { toast(`Invalid JSON: ${e.message}`, "error"); }
});
$("saveTemplate").addEventListener("click", saveTemplate);
$("templateSearch").addEventListener("input", renderTemplates);
$("reportSearch").addEventListener("input", renderReports);
$("reportTemplate").addEventListener("change", renderDynamicFields);
$("reportForm").addEventListener("submit", submitReport);
$("saveSettings").addEventListener("click", saveSettings);
$("logoFile").addEventListener("change", handleLogo);
$("removeLogo").addEventListener("click", () => { state.logoData = null; renderLogo(); });
["labName","labTagline"].forEach(id => $(id).addEventListener("input", updateBrandPreview));

async function refreshAll() {
  try {
    const [templates, reports] = await Promise.all([api.templates(), api.reports()]);
    state.templates = templates; state.reports = reports; setConnection(true, "API connected");
    loadDashboard();
    if ($("page-templates").classList.contains("active")) renderTemplates();
    if ($("page-reports").classList.contains("active")) renderReports();
  } catch (e) { setConnection(false, "API unavailable"); toast(e.message, "error"); }
}
async function loadDashboard() {
  try {
    const [templates, reports] = await Promise.all([api.templates(), api.reports()]);
    state.templates = templates; state.reports = reports;
    $("statReports").textContent = reports.length;
    $("statTemplates").textContent = templates.filter(t => t.active !== false).length;
    $("statCategories").textContent = new Set(templates.map(t => t.category)).size;
    $("reportCount").textContent = reports.length;
    const recent = reports.slice(0, 6);
    $("recentReports").innerHTML = recent.length ? reportTable(recent, true) : emptyTable("No reports yet. Create your first report to see it here.");
    setConnection(true, "API connected");
  } catch (e) { setConnection(false, "API unavailable"); $("recentReports").innerHTML = `<div class="empty-state">${esc(e.message)}</div>`; }
}
function reportTable(reports, compact = false) {
  return `<table class="data-table"><thead><tr><th>Patient / Report no.</th><th>Investigation</th><th>Reported</th><th>Status</th><th></th></tr></thead><tbody>${reports.map(r => `<tr><td class="patient-cell"><strong>${esc(r.patient?.name || "—")}</strong><small>${esc(r.report_number || "")}</small></td><td>${esc(r.template_name || r.template_id)}</td><td>${esc(dateFmt(r.reported_at))}</td><td><span class="status-pill">Generated</span></td><td><button class="table-action" data-open-report="${esc(r.report_id)}">View PDF</button></td></tr>`).join("")}</tbody></table>`;
}
function emptyTable(message) { return `<div class="empty-state">${esc(message)}</div>`; }
function renderReports() {
  const query = ($("reportSearch").value || "").toLowerCase();
  const rows = state.reports.filter(r => [r.patient?.name, r.report_number, r.template_name].join(" ").toLowerCase().includes(query));
  $("reportsCountLabel").textContent = `${rows.length} report${rows.length === 1 ? "" : "s"}`;
  $("allReports").innerHTML = rows.length ? reportTable(rows) : emptyTable("No matching reports found.");
  bindReportButtons();
}
function bindReportButtons() {
  document.querySelectorAll("[data-open-report]").forEach(b => b.addEventListener("click", () => openReport(b.dataset.openReport)));
}
function renderTemplates() {
  const query = ($("templateSearch").value || "").toLowerCase();
  const list = state.templates.filter(t => [t.name,t.category,t.template_id].join(" ").toLowerCase().includes(query));
  $("templateCountLabel").textContent = `${list.length} template${list.length === 1 ? "" : "s"}`;
  $("templateGrid").innerHTML = list.length ? list.map(t => {
    const count = (t.sections || []).reduce((n,s) => n + (s.fields || []).length, 0);
    return `<article class="template-card"><div class="template-card-top"><div class="template-symbol">▧</div><span class="category-tag">${esc(t.category)}</span></div><h3>${esc(t.name)}</h3><p>${esc(t.description || "Reusable diagnostic report format.")}</p><div class="template-meta"><small>${count} fields · v${t.version || 1}</small><div class="template-actions"><button class="small-action" data-edit-template="${esc(t.template_id)}">Edit JSON</button><button class="small-action primary" data-use-template="${esc(t.template_id)}">Use template</button></div></div></article>`;
  }).join("") : emptyTable("No templates found. Add a template to get started.");
  document.querySelectorAll("[data-edit-template]").forEach(b => b.addEventListener("click", () => editTemplate(b.dataset.editTemplate)));
  document.querySelectorAll("[data-use-template]").forEach(b => b.addEventListener("click", () => { go("create"); $("reportTemplate").value = b.dataset.useTemplate; renderDynamicFields(); }));
}
function openTemplateEditor(template = null) {
  state.editingTemplateId = template?.template_id || null;
  $("templateEditorTitle").textContent = template ? "Edit template" : "New template";
  $("tplId").disabled = !!template;
  $("tplId").value = template?.template_id || "";
  $("tplName").value = template?.name || "";
  $("tplCategory").value = template?.category || "";
  $("tplVersion").value = template?.version || 1;
  $("tplDescription").value = template?.description || "";
  const example = { sections: [{ title: "Investigation", fields: [{ id: "result_value", label: "Result", type: "text", required: true }] }] };
  $("templateJson").value = JSON.stringify(template ? { sections: template.sections } : example, null, 2);
  go("template-editor");
}
async function editTemplate(id) {
  try { const t = await api.template(id); openTemplateEditor(t); }
  catch (e) { toast(e.message, "error"); }
}
async function saveTemplate() {
  let sections;
  try { sections = JSON.parse($("templateJson").value).sections; }
  catch (e) { toast(`Invalid JSON: ${e.message}`, "error"); return; }
  const payload = { template_id: $("tplId").value.trim(), name: $("tplName").value.trim(), category: $("tplCategory").value.trim(), version: Number($("tplVersion").value || 1), description: $("tplDescription").value.trim() || null, active: true, sections };
  if (!payload.template_id || !payload.name || !payload.category) { toast("Complete template ID, name and category.", "error"); return; }
  const btn = $("saveTemplate"); btn.disabled = true; btn.textContent = "Saving…";
  try {
    if (state.editingTemplateId) await api.updateTemplate(state.editingTemplateId, payload);
    else await api.createTemplate(payload);
    toast("Template saved successfully."); await refreshAll(); go("templates");
  } catch (e) { toast(e.message, "error"); }
  finally { btn.disabled = false; btn.textContent = "Save template"; }
}
function prepareCreate() {
  $("reportTemplate").innerHTML = `<option value="">Select a report template</option>` + state.templates.filter(t => t.active !== false).map(t => `<option value="${esc(t.template_id)}">${esc(t.name)} — ${esc(t.category)}</option>`).join("");
  $("dynamicFields").innerHTML = `<div class="empty-inline">Select a report template to load its investigation fields.</div>`;
  $("reportForm").reset();
  if (window.preselectedTemplate) { $("reportTemplate").value = window.preselectedTemplate; window.preselectedTemplate = null; renderDynamicFields(); }
}
function renderDynamicFields() {
  const template = state.templates.find(t => t.template_id === $("reportTemplate").value);
  if (!template) { $("dynamicFields").innerHTML = `<div class="empty-inline">Select a report template to load its investigation fields.</div>`; return; }
  $("dynamicFields").innerHTML = (template.sections || []).map((section, si) => `<div class="dynamic-section"><h3>${esc(section.title || `Section ${si+1}`)}</h3><div class="dynamic-fields-grid">${(section.fields || []).map(field => dynamicField(field)).join("")}</div></div>`).join("");
}
function dynamicField(field) {
  const required = field.required ? "required" : "";
  const label = `<span>${esc(field.label)} ${field.required ? "<em>*</em>" : ""}</span>`;
  const hint = field.reference_range ? `<small class="field-hint">Reference: ${esc(field.reference_range.text || [field.reference_range.min, field.reference_range.max].filter(x => x !== undefined).join(" – ") || "See lab range")} ${esc(field.unit || "")}</small>` : "";
  let control = "";
  if (field.type === "number") control = `<input type="number" step="any" id="result_${esc(field.id)}" data-result-id="${esc(field.id)}" ${required} placeholder="Enter result">`;
  else if (field.type === "textarea") control = `<textarea id="result_${esc(field.id)}" data-result-id="${esc(field.id)}" rows="2" ${required} placeholder="Enter result"></textarea>`;
  else if (field.type === "boolean") control = `<select id="result_${esc(field.id)}" data-result-id="${esc(field.id)}" ${required}><option value="">Select result</option><option value="true">Yes / Positive</option><option value="false">No / Negative</option></select>`;
  else if (field.type === "select") control = `<select id="result_${esc(field.id)}" data-result-id="${esc(field.id)}" ${required}><option value="">Select result</option>${(field.options || []).map(o => `<option value="${esc(o)}">${esc(o)}</option>`).join("")}</select>`;
  else control = `<input type="text" id="result_${esc(field.id)}" data-result-id="${esc(field.id)}" ${required} placeholder="Enter result">`;
  return `<label class="field">${label}${control}${hint}${field.unit && field.type !== "number" ? `<small class="field-hint">Unit: ${esc(field.unit)}</small>` : ""}</label>`;
}
async function submitReport(event) {
  event.preventDefault();
  const templateId = $("reportTemplate").value;
  if (!templateId) { toast("Select a report template.", "error"); return; }
  const results = {};
  document.querySelectorAll("[data-result-id]").forEach(el => {
    if (el.value === "") return;
    const field = findField(templateId, el.dataset.resultId);
    let value = el.value;
    if (field?.type === "number") value = Number(value);
    if (field?.type === "boolean") value = value === "true";
    results[el.dataset.resultId] = value;
  });
  const collected = $("collectedAt").value ? new Date($("collectedAt").value).toISOString() : null;
  const payload = {
    template_id: templateId,
    patient: { name: $("patientName").value.trim(), age: $("patientAge").value.trim() || null, sex: $("patientSex").value || null, patient_id: $("patientId").value.trim() || null, contact: $("patientContact").value.trim() || null, referring_doctor: $("referringDoctor").value.trim() || null },
    results, sample_type: $("sampleType").value.trim() || null, collected_at: collected,
    verified_by: $("verifiedBy").value.trim() || null, remarks: $("remarks").value.trim() || null
  };
  const btn = $("generateBtn"); btn.disabled = true; btn.textContent = "Generating…";
  try {
    const report = await api.createReport(payload);
    state.currentReportId = report.report_id;
    $("previewReportMeta").textContent = `${report.report_number} · ${report.patient.name} · ${report.template_name}`;
    $("pdfFrame").src = `${api.pdfUrl(report.report_id)}?t=${Date.now()}`;
    go("preview");
    toast("Report generated. Review the PDF before issuing.");
    await refreshAll();
  } catch (e) { toast(e.message, "error"); }
  finally { btn.disabled = false; btn.innerHTML = 'Generate report <span>→</span>'; }
}
function findField(templateId, fieldId) {
  const t = state.templates.find(x => x.template_id === templateId);
  for (const s of (t?.sections || [])) for (const f of (s.fields || [])) if (f.id === fieldId) return f;
  return null;
}
async function openReport(id) {
  try {
    const report = await api.report(id); state.currentReportId = id;
    $("previewReportMeta").textContent = `${report.report_number} · ${report.patient.name} · ${report.template_name}`;
    $("pdfFrame").src = `${api.pdfUrl(id)}?t=${Date.now()}`; go("preview");
  } catch (e) { toast(e.message, "error"); }
}
async function loadSettings() {
  try {
    state.settings = await api.settings();
    $("labName").value = state.settings.lab_name || "";
    $("labTagline").value = state.settings.tagline || "";
    $("labAddress").value = state.settings.address || "";
    $("labPhone").value = state.settings.phone || "";
    $("labEmail").value = state.settings.email || "";
    $("labRegistration").value = state.settings.registration_number || "";
    $("labFooter").value = state.settings.footer_note || "";
    $("signatoryName").value = state.settings.signatory_name || "";
    $("signatoryQualification").value = state.settings.signatory_qualification || "";
    state.logoData = state.settings.logo_data_uri || null; renderLogo(); updateBrandPreview();
  } catch (e) { toast(e.message, "error"); }
}
async function saveSettings() {
  const payload = {
    lab_name: $("labName").value.trim(), tagline: $("labTagline").value.trim(),
    address: $("labAddress").value.trim(), phone: $("labPhone").value.trim(),
    email: $("labEmail").value.trim(), registration_number: $("labRegistration").value.trim(),
    logo_data_uri: state.logoData, footer_note: $("labFooter").value.trim(),
    signatory_name: $("signatoryName").value.trim(), signatory_qualification: $("signatoryQualification").value.trim()
  };
  if (!payload.lab_name) { toast("Laboratory name is required.", "error"); return; }
  try { state.settings = await api.updateSettings(payload); toast("Laboratory profile saved."); }
  catch (e) { toast(e.message, "error"); }
}
function handleLogo(event) {
  const file = event.target.files?.[0]; if (!file) return;
  if (!["image/png","image/jpeg"].includes(file.type)) { toast("Choose a PNG or JPG image.", "error"); return; }
  if (file.size > 1024 * 1024) { toast("Logo must be smaller than 1 MB.", "error"); return; }
  const reader = new FileReader();
  reader.onload = () => { state.logoData = reader.result; renderLogo(); };
  reader.readAsDataURL(file);
}
function renderLogo() {
  const content = state.logoData ? `<img src="${state.logoData}" alt="Laboratory logo">` : `<span>✚</span>`;
  $("logoPreview").innerHTML = content; $("miniLogo").innerHTML = content;
}
function updateBrandPreview() {
  $("previewLabName").textContent = $("labName").value || "ABC Diagnostic Centre";
  $("previewTagline").textContent = $("labTagline").value || "Pathology & Diagnostic Laboratory";
}
async function init() {
  try {
    const [templates, reports] = await Promise.all([api.templates(), api.reports()]);
    state.templates = templates; state.reports = reports; setConnection(true, "API connected");
  } catch (e) { setConnection(false, "API unavailable"); }
  loadDashboard();
}
init();
