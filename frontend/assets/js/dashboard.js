/**
 * Controlador del Dashboard de Estadísticas para administradores.
 */

document.addEventListener("DOMContentLoaded", async () => {
  const pageAlert = document.getElementById("pageAlert");
  const adminSection = document.getElementById("adminSection");
  const refreshBtn = document.getElementById("refreshDashboardBtn");

  const kpiUsersTotal = document.getElementById("kpiUsersTotal");
  const kpiUsersDetail = document.getElementById("kpiUsersDetail");
  const kpiQuestionsActive = document.getElementById("kpiQuestionsActive");
  const kpiKnowledgeDetail = document.getElementById("kpiKnowledgeDetail");
  const kpiConversationsTotal = document.getElementById("kpiConversationsTotal");
  const kpiConversationsDetail = document.getElementById("kpiConversationsDetail");
  const kpiMatchRate = document.getElementById("kpiMatchRate");
  const kpiMessagesDetail = document.getElementById("kpiMessagesDetail");

  const topQuestionsBody = document.getElementById("topQuestionsBody");
  const categoriesBreakdown = document.getElementById("categoriesBreakdown");

  let currentUser = null;

  function showAlert(message, type = "danger") {
    pageAlert.className = `alert alert-${type}`;
    pageAlert.textContent = message;
  }

  function hideAlert() {
    pageAlert.className = "alert d-none";
    pageAlert.textContent = "";
  }

  if (!getToken()) {
    window.location.href = "/pages/auth.html";
    return;
  }

  try {
    const meResponse = await apiRequest("/auth/me", { method: "GET" });
    currentUser = meResponse.data?.user;
    saveSession(getToken(), currentUser);
  } catch {
    clearSession();
    window.location.href = "/pages/auth.html";
    return;
  }

  renderAdminNav("navActions", "dashboard", currentUser);

  if (currentUser.role !== "administrador") {
    showAlert(
      "No tienes permisos de administrador para visualizar el dashboard de estadísticas.",
      "warning"
    );
    return;
  }

  adminSection.classList.remove("d-none");

  function renderTopQuestions(items) {
    topQuestionsBody.replaceChildren();

    if (!items.length) {
      const row = document.createElement("tr");
      const cell = document.createElement("td");
      cell.colSpan = 4;
      cell.className = "text-center text-muted py-4";
      cell.textContent = "Aún no hay consultas acertadas registradas.";
      row.appendChild(cell);
      topQuestionsBody.appendChild(row);
      return;
    }

    items.forEach((item, index) => {
      const row = document.createElement("tr");

      const rankCell = document.createElement("td");
      rankCell.className = "fw-bold text-muted";
      rankCell.textContent = String(index + 1);

      const titleCell = document.createElement("td");
      titleCell.className = "fw-medium";
      titleCell.textContent = item.title;

      const catCell = document.createElement("td");
      catCell.className = "text-muted small";
      catCell.textContent = item.category_name || "—";

      const hitsCell = document.createElement("td");
      hitsCell.className = "text-end";
      const badge = document.createElement("span");
      badge.className = "badge text-bg-primary";
      badge.textContent = String(item.hits);
      hitsCell.appendChild(badge);

      row.append(rankCell, titleCell, catCell, hitsCell);
      topQuestionsBody.appendChild(row);
    });
  }

  function renderCategoriesBreakdown(items) {
    categoriesBreakdown.replaceChildren();

    if (!items.length) {
      const empty = document.createElement("p");
      empty.className = "text-muted small mb-0";
      empty.textContent = "Aún no hay categorías creadas.";
      categoriesBreakdown.appendChild(empty);
      return;
    }

    const totalQuestions = items.reduce((acc, row) => acc + row.total_questions, 0);

    items.forEach((item) => {
      const wrapper = document.createElement("div");

      const header = document.createElement("div");
      header.className = "d-flex justify-content-between small mb-1";

      const nameSpan = document.createElement("span");
      nameSpan.className = "fw-medium";
      nameSpan.textContent = item.category_name;

      const countSpan = document.createElement("span");
      countSpan.className = "text-muted";
      countSpan.textContent = `${item.total_questions} preguntas`;

      header.append(nameSpan, countSpan);

      const progress = document.createElement("div");
      progress.className = "progress";
      progress.style.height = "8px";

      const bar = document.createElement("div");
      bar.className = "progress-bar";
      const pct = totalQuestions > 0 ? Math.round((item.total_questions / totalQuestions) * 100) : 0;
      bar.style.width = `${pct}%`;
      bar.setAttribute("aria-valuenow", String(pct));
      bar.setAttribute("aria-valuemin", "0");
      bar.setAttribute("aria-valuemax", "100");

      progress.appendChild(bar);
      wrapper.append(header, progress);
      categoriesBreakdown.appendChild(wrapper);
    });
  }

  async function loadStats() {
    hideAlert();
    refreshBtn.disabled = true;

    try {
      const resp = await apiRequest("/dashboard/stats", { method: "GET" });
      const stats = resp.data;

      kpiUsersTotal.textContent = String(stats.users.total);
      kpiUsersDetail.textContent = `${stats.users.active} activos · ${stats.users.admins} admin · ${stats.users.regular_users} usuarios`;

      kpiQuestionsActive.textContent = String(stats.knowledge_base.questions_active);
      kpiKnowledgeDetail.textContent = `${stats.knowledge_base.categories_active} categorías activas · ${stats.knowledge_base.alternatives_total} alt. · ${stats.knowledge_base.answers_active} resp.`;

      kpiConversationsTotal.textContent = String(stats.conversations.total);
      kpiConversationsDetail.textContent = `${stats.conversations.open} abiertas · ${stats.conversations.closed} cerradas · ${stats.messages.total} mensajes`;

      kpiMatchRate.textContent = `${stats.messages.match_rate}%`;
      const avgPct = Math.round((stats.messages.average_confidence || 0) * 100);
      kpiMessagesDetail.textContent = `${stats.messages.matched_responses} aciertos / ${stats.messages.from_bot} resp. · Confianza prom.: ${avgPct}%`;

      renderTopQuestions(stats.top_questions || []);
      renderCategoriesBreakdown(stats.questions_by_category || []);
    } catch (error) {
      showAlert(error.message);
    } finally {
      refreshBtn.disabled = false;
    }
  }

  refreshBtn.addEventListener("click", loadStats);

  await loadStats();
});
