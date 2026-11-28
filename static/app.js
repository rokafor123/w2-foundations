"use strict";

(() => {
  const SEVERITY_LABELS = {
    low: "Low",
    medium: "Medium",
    high: "High",
    critical: "Critical",
  };

  const STATUS_LABELS = {
    open: "Open",
    in_progress: "In Progress",
    remediated: "Remediated",
    accepted_risk: "Accepted Risk",
  };

  const state = {
    assets: [],
    vulnerabilities: [],
    pendingDeleteId: null,
  };

  const el = {
    healthBadge: document.getElementById("health-indicator"),
    healthText: document.getElementById("health-text"),
    refreshBtn: document.getElementById("refresh-all-btn"),
    notification: document.getElementById("notification"),
    notificationText: document.getElementById("notification-text"),
    notificationClose: document.getElementById("notification-close"),
    statAssets: document.getElementById("stat-assets"),
    statVulns: document.getElementById("stat-vulns"),
    statActive: document.getElementById("stat-active"),
    statHighCrit: document.getElementById("stat-high-crit"),
    statRemediated: document.getElementById("stat-remediated"),
    filterSeverity: document.getElementById("filter-severity"),
    filterStatus: document.getElementById("filter-status"),
    clearFiltersBtn: document.getElementById("clear-filters-btn"),
    vulnCountLabel: document.getElementById("vuln-count-label"),
    vulnTableBody: document.getElementById("vuln-table-body"),
    assetCountLabel: document.getElementById("asset-count-label"),
    assetTableBody: document.getElementById("asset-table-body"),
    vulnForm: document.getElementById("vuln-form"),
    vulnFormHeading: document.getElementById("vuln-form-heading"),
    vulnFormSubtitle: document.getElementById("vuln-form-subtitle"),
    vulnEditId: document.getElementById("vuln-edit-id"),
    vulnAssetId: document.getElementById("vuln-asset-id"),
    vulnTitle: document.getElementById("vuln-title"),
    vulnSeverity: document.getElementById("vuln-severity"),
    vulnStatus: document.getElementById("vuln-status"),
    vulnDescription: document.getElementById("vuln-description"),
    vulnNotes: document.getElementById("vuln-notes"),
    vulnSubmitBtn: document.getElementById("vuln-submit-btn"),
    cancelEditBtn: document.getElementById("cancel-edit-btn"),
    assetForm: document.getElementById("asset-form"),
    assetName: document.getElementById("asset-name"),
    assetType: document.getElementById("asset-type"),
    assetEnvironment: document.getElementById("asset-environment"),
    assetOwner: document.getElementById("asset-owner"),
    assetSubmitBtn: document.getElementById("asset-submit-btn"),
    deleteModal: document.getElementById("delete-modal"),
    deleteModalMessage: document.getElementById("delete-modal-message"),
    deleteCancelBtn: document.getElementById("delete-cancel-btn"),
    deleteConfirmBtn: document.getElementById("delete-confirm-btn"),
  };

  function showNotification(message, type) {
    el.notificationText.textContent = message;
    el.notification.classList.remove("hidden", "notification-success", "notification-error");
    el.notification.classList.add(type === "error" ? "notification-error" : "notification-success");
  }

  function hideNotification() {
    el.notification.classList.add("hidden");
  }

  async function apiRequest(url, options = {}) {
    const config = { ...options };
    if (config.body && !config.headers) {
      config.headers = { "Content-Type": "application/json" };
    }
    const response = await fetch(url, config);
    let data = null;
    try {
      data = await response.json();
    } catch (_err) {
      data = null;
    }
    if (!response.ok) {
      const errorMsg = (data && data.error) || `Request failed with status ${response.status}.`;
      const error = new Error(errorMsg);
      error.status = response.status;
      error.data = data;
      throw error;
    }
    return data;
  }

  function formatTimestamp(isoString) {
    if (!isoString) {
      return "--";
    }
    const parsed = new Date(isoString);
    if (Number.isNaN(parsed.getTime())) {
      return isoString;
    }
    return parsed.toLocaleString();
  }

  function createTextCell(text, className = "") {
    const td = document.createElement("td");
    if (className) {
      td.className = className;
    }
    td.textContent = text;
    return td;
  }

  function createBadge(text, className) {
    const span = document.createElement("span");
    span.className = `badge ${className}`;
    span.textContent = text;
    return span;
  }

  async function loadHealth() {
    el.healthBadge.classList.remove("health-ok", "health-error");
    el.healthBadge.classList.add("health-checking");
    el.healthText.textContent = "Checking DB...";
    try {
      const data = await apiRequest("/health");
      el.healthBadge.classList.remove("health-checking", "health-error");
      el.healthBadge.classList.add("health-ok");
      el.healthText.textContent = `DB: ${data.database || "connected"}`;
    } catch (err) {
      el.healthBadge.classList.remove("health-checking", "health-ok");
      el.healthBadge.classList.add("health-error");
      el.healthText.textContent = "DB: unreachable";
      if (err.status !== 503) {
        showNotification(err.message, "error");
      }
    }
  }

  function renderAssetOptions() {
    const previousValue = el.vulnAssetId.value;
    el.vulnAssetId.replaceChildren();

    const placeholder = document.createElement("option");
    placeholder.value = "";
    placeholder.textContent = state.assets.length
      ? "Select an asset..."
      : "Register an asset first";
    el.vulnAssetId.appendChild(placeholder);

    for (const asset of state.assets) {
      const option = document.createElement("option");
      option.value = String(asset.id);
      option.textContent = `${asset.name} (${asset.environment})`;
      el.vulnAssetId.appendChild(option);
    }

    if (previousValue && state.assets.some((a) => String(a.id) === previousValue)) {
      el.vulnAssetId.value = previousValue;
    }
  }

  function renderAssetsTable() {
    el.assetTableBody.replaceChildren();
    el.assetCountLabel.textContent = `${state.assets.length} registered asset(s)`;

    if (!state.assets.length) {
      const tr = document.createElement("tr");
      const td = createTextCell("No assets registered yet.", "empty-cell");
      td.colSpan = 6;
      tr.appendChild(td);
      el.assetTableBody.appendChild(tr);
      return;
    }

    for (const asset of state.assets) {
      const tr = document.createElement("tr");
      tr.appendChild(createTextCell(String(asset.id), "nowrap"));
      tr.appendChild(createTextCell(asset.name, "vuln-title"));
      tr.appendChild(createTextCell(asset.asset_type));
      tr.appendChild(createTextCell(asset.environment));
      tr.appendChild(createTextCell(asset.owner_team));
      tr.appendChild(createTextCell(formatTimestamp(asset.created_at), "nowrap"));
      el.assetTableBody.appendChild(tr);
    }
  }

  function renderSummaryCards(allVulns) {
    el.statAssets.textContent = String(state.assets.length);
    el.statVulns.textContent = String(allVulns.length);

    let activeCount = 0;
    let highCritCount = 0;
    let remediatedCount = 0;

    for (const vuln of allVulns) {
      if (vuln.status === "open" || vuln.status === "in_progress") {
        activeCount += 1;
      }
      if (vuln.severity === "high" || vuln.severity === "critical") {
        highCritCount += 1;
      }
      if (vuln.status === "remediated") {
        remediatedCount += 1;
      }
    }

    el.statActive.textContent = String(activeCount);
    el.statHighCrit.textContent = String(highCritCount);
    el.statRemediated.textContent = String(remediatedCount);
  }

  function renderVulnerabilitiesTable(vulns) {
    el.vulnTableBody.replaceChildren();
    el.vulnCountLabel.textContent = `Showing ${vulns.length} record(s)`;

    if (!vulns.length) {
      const tr = document.createElement("tr");
      const td = createTextCell("No vulnerabilities match the current filters.", "empty-cell");
      td.colSpan = 8;
      tr.appendChild(td);
      el.vulnTableBody.appendChild(tr);
      return;
    }

    for (const vuln of vulns) {
      const tr = document.createElement("tr");
      tr.appendChild(createTextCell(String(vuln.id), "nowrap"));

      const titleCell = document.createElement("td");
      const titleDiv = document.createElement("div");
      titleDiv.className = "vuln-title";
      titleDiv.textContent = vuln.title;
      const descDiv = document.createElement("div");
      descDiv.className = "vuln-desc";
      descDiv.textContent = vuln.description;
      titleCell.append(titleDiv, descDiv);
      tr.appendChild(titleCell);

      tr.appendChild(createTextCell(vuln.asset_name || `Asset #${vuln.asset_id}`));

      const severityCell = document.createElement("td");
      const sevLabel = SEVERITY_LABELS[vuln.severity] || vuln.severity;
      severityCell.appendChild(createBadge(sevLabel, `severity-${vuln.severity}`));
      tr.appendChild(severityCell);

      const statusCell = document.createElement("td");
      const statusLabel = STATUS_LABELS[vuln.status] || vuln.status;
      statusCell.appendChild(createBadge(statusLabel, `status-${vuln.status}`));
      tr.appendChild(statusCell);

      tr.appendChild(createTextCell(vuln.remediation_notes || "--", "notes-cell"));
      tr.appendChild(createTextCell(formatTimestamp(vuln.updated_at), "nowrap"));

      const actionsCell = document.createElement("td");
      const actionGroup = document.createElement("div");
      actionGroup.className = "action-group";

      const editBtn = document.createElement("button");
      editBtn.type = "button";
      editBtn.className = "btn btn-secondary btn-sm";
      editBtn.textContent = "Edit";
      editBtn.addEventListener("click", () => startEditVulnerability(vuln));

      const deleteBtn = document.createElement("button");
      deleteBtn.type = "button";
      deleteBtn.className = "btn btn-danger btn-sm";
      deleteBtn.textContent = "Delete";
      deleteBtn.addEventListener("click", () => openDeleteModal(vuln));

      actionGroup.append(editBtn, deleteBtn);
      actionsCell.appendChild(actionGroup);
      tr.appendChild(actionsCell);

      el.vulnTableBody.appendChild(tr);
    }
  }

  async function loadAssets() {
    const data = await apiRequest("/assets");
    state.assets = Array.isArray(data.assets) ? data.assets : [];
    renderAssetOptions();
    renderAssetsTable();
  }

  async function loadVulnerabilities() {
    const params = new URLSearchParams();
    if (el.filterStatus.value) {
      params.set("status", el.filterStatus.value);
    }
    if (el.filterSeverity.value) {
      params.set("severity", el.filterSeverity.value);
    }
    const query = params.toString();
    const filteredUrl = query ? `/vulnerabilities?${query}` : "/vulnerabilities";

    const [filteredData, allData] = await Promise.all([
      apiRequest(filteredUrl),
      query ? apiRequest("/vulnerabilities") : Promise.resolve(null),
    ]);

    const filteredVulns = Array.isArray(filteredData.vulnerabilities)
      ? filteredData.vulnerabilities
      : [];
    const allVulns = allData && Array.isArray(allData.vulnerabilities)
      ? allData.vulnerabilities
      : filteredVulns;

    state.vulnerabilities = filteredVulns;
    renderVulnerabilitiesTable(filteredVulns);
    renderSummaryCards(allVulns);
  }

  async function refreshDashboard() {
    el.refreshBtn.disabled = true;
    try {
      await loadHealth();
      await loadAssets();
      await loadVulnerabilities();
    } catch (err) {
      showNotification(err.message || "Failed to load dashboard data.", "error");
    } finally {
      el.refreshBtn.disabled = false;
    }
  }

  function resetVulnerabilityForm() {
    el.vulnForm.reset();
    el.vulnEditId.value = "";
    el.vulnSeverity.value = "medium";
    el.vulnStatus.value = "open";
    el.vulnFormHeading.textContent = "Log Vulnerability";
    el.vulnFormSubtitle.textContent = "Record a new finding against a registered asset.";
    el.vulnSubmitBtn.textContent = "Create Vulnerability";
    el.cancelEditBtn.classList.add("hidden");
  }

  function startEditVulnerability(vuln) {
    el.vulnEditId.value = String(vuln.id);
    el.vulnAssetId.value = String(vuln.asset_id);
    el.vulnTitle.value = vuln.title;
    el.vulnSeverity.value = vuln.severity;
    el.vulnStatus.value = vuln.status;
    el.vulnDescription.value = vuln.description;
    el.vulnNotes.value = vuln.remediation_notes || "";
    el.vulnFormHeading.textContent = `Edit Vulnerability #${vuln.id}`;
    el.vulnFormSubtitle.textContent = "Update severity, remediation status, or notes.";
    el.vulnSubmitBtn.textContent = "Save Changes";
    el.cancelEditBtn.classList.remove("hidden");
    el.vulnForm.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  function openDeleteModal(vuln) {
    state.pendingDeleteId = vuln.id;
    el.deleteModalMessage.textContent = `Delete vulnerability #${vuln.id} ("${vuln.title}")? This action cannot be undone.`;
    el.deleteModal.classList.remove("hidden");
    el.deleteConfirmBtn.focus();
  }

  function closeDeleteModal() {
    state.pendingDeleteId = null;
    el.deleteModal.classList.add("hidden");
  }

  async function handleVulnerabilitySubmit(event) {
    event.preventDefault();
    const assetId = Number.parseInt(el.vulnAssetId.value, 10);
    const title = el.vulnTitle.value.trim();
    const description = el.vulnDescription.value.trim();
    const severity = el.vulnSeverity.value;
    const status = el.vulnStatus.value;
    const remediationNotes = el.vulnNotes.value.trim();

    if (!Number.isInteger(assetId) || assetId <= 0) {
      showNotification("Please select a target asset.", "error");
      el.vulnAssetId.focus();
      return;
    }
    if (!title) {
      showNotification("Vulnerability title is required.", "error");
      el.vulnTitle.focus();
      return;
    }
    if (!description) {
      showNotification("Vulnerability description is required.", "error");
      el.vulnDescription.focus();
      return;
    }

    const payload = {
      asset_id: assetId,
      title,
      description,
      severity,
      status,
      remediation_notes: remediationNotes,
    };

    const editId = el.vulnEditId.value;
    el.vulnSubmitBtn.disabled = true;
    try {
      if (editId) {
        await apiRequest(`/vulnerabilities/${editId}`, {
          method: "PATCH",
          body: JSON.stringify(payload),
        });
        showNotification(`Updated vulnerability #${editId}.`, "success");
      } else {
        const created = await apiRequest("/vulnerabilities", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        const newId = created && created.vulnerability ? created.vulnerability.id : "";
        showNotification(`Created vulnerability${newId ? ` #${newId}` : ""}.`, "success");
      }
      resetVulnerabilityForm();
      await loadVulnerabilities();
    } catch (err) {
      showNotification(err.message || "Failed to save vulnerability.", "error");
    } finally {
      el.vulnSubmitBtn.disabled = false;
    }
  }

  async function handleAssetSubmit(event) {
    event.preventDefault();
    const name = el.assetName.value.trim();
    const assetType = el.assetType.value.trim();
    const environment = el.assetEnvironment.value.trim();
    const ownerTeam = el.assetOwner.value.trim();

    if (!name || !assetType || !environment || !ownerTeam) {
      showNotification("All asset fields are required.", "error");
      return;
    }

    el.assetSubmitBtn.disabled = true;
    try {
      const created = await apiRequest("/assets", {
        method: "POST",
        body: JSON.stringify({
          name,
          asset_type: assetType,
          environment,
          owner_team: ownerTeam,
        }),
      });
      el.assetForm.reset();
      await loadAssets();
      await loadVulnerabilities();
      const createdName = created && created.asset ? created.asset.name : name;
      showNotification(`Registered asset "${createdName}".`, "success");
    } catch (err) {
      showNotification(err.message || "Failed to register asset.", "error");
    } finally {
      el.assetSubmitBtn.disabled = false;
    }
  }

  async function handleDeleteConfirm() {
    const vulnId = state.pendingDeleteId;
    if (!vulnId) {
      return;
    }
    el.deleteConfirmBtn.disabled = true;
    try {
      await apiRequest(`/vulnerabilities/${vulnId}`, { method: "DELETE" });
      if (el.vulnEditId.value === String(vulnId)) {
        resetVulnerabilityForm();
      }
      closeDeleteModal();
      await loadVulnerabilities();
      showNotification(`Deleted vulnerability #${vulnId}.`, "success");
    } catch (err) {
      closeDeleteModal();
      showNotification(err.message || "Failed to delete vulnerability.", "error");
    } finally {
      el.deleteConfirmBtn.disabled = false;
    }
  }

  function handleFilterChange() {
    loadVulnerabilities().catch((err) => {
      showNotification(err.message || "Failed to filter vulnerabilities.", "error");
    });
  }

  el.refreshBtn.addEventListener("click", refreshDashboard);
  el.notificationClose.addEventListener("click", hideNotification);
  el.filterSeverity.addEventListener("change", handleFilterChange);
  el.filterStatus.addEventListener("change", handleFilterChange);
  el.clearFiltersBtn.addEventListener("click", () => {
    el.filterSeverity.value = "";
    el.filterStatus.value = "";
    handleFilterChange();
  });
  el.vulnForm.addEventListener("submit", handleVulnerabilitySubmit);
  el.cancelEditBtn.addEventListener("click", resetVulnerabilityForm);
  el.assetForm.addEventListener("submit", handleAssetSubmit);
  el.deleteCancelBtn.addEventListener("click", closeDeleteModal);
  el.deleteConfirmBtn.addEventListener("click", handleDeleteConfirm);
  el.deleteModal.addEventListener("click", (event) => {
    if (event.target === el.deleteModal) {
      closeDeleteModal();
    }
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !el.deleteModal.classList.contains("hidden")) {
      closeDeleteModal();
    }
  });

  refreshDashboard();
})();
