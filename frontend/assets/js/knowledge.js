/**
 * Controlador del módulo administrativo de Base de Conocimiento:
 * Preguntas frecuentes, Preguntas alternativas y Respuestas.
 */

document.addEventListener("DOMContentLoaded", async () => {
  const pageAlert = document.getElementById("pageAlert");
  const adminSection = document.getElementById("adminSection");
  const questionsTableBody = document.getElementById("questionsTableBody");
  const filterForm = document.getElementById("filterForm");
  const clearFiltersBtn = document.getElementById("clearFiltersBtn");
  const searchInput = document.getElementById("searchInput");
  const categoryFilter = document.getElementById("categoryFilter");
  const statusFilter = document.getElementById("statusFilter");
  const newQuestionBtn = document.getElementById("newQuestionBtn");

  // Modal pregunta
  const questionModal = new bootstrap.Modal(document.getElementById("questionModal"));
  const questionModalTitle = document.getElementById("questionModalTitle");
  const questionModalAlert = document.getElementById("questionModalAlert");
  const questionForm = document.getElementById("questionForm");
  const questionIdInput = document.getElementById("questionIdInput");
  const questionCategoryInput = document.getElementById("questionCategoryInput");
  const questionTitleInput = document.getElementById("questionTitleInput");
  const questionKeywordsInput = document.getElementById("questionKeywordsInput");
  const questionActiveInput = document.getElementById("questionActiveInput");
  const saveQuestionBtn = document.getElementById("saveQuestionBtn");

  // Modal alternativas y respuestas
  const detailsModal = new bootstrap.Modal(document.getElementById("detailsModal"));
  const detailsQuestionSubtitle = document.getElementById("detailsQuestionSubtitle");
  const detailsModalAlert = document.getElementById("detailsModalAlert");
  const altCountBadge = document.getElementById("altCountBadge");
  const ansCountBadge = document.getElementById("ansCountBadge");

  const alternativeForm = document.getElementById("alternativeForm");
  const editingAlternativeId = document.getElementById("editingAlternativeId");
  const alternativeFormLabel = document.getElementById("alternativeFormLabel");
  const alternativeTextInput = document.getElementById("alternativeTextInput");
  const saveAlternativeBtn = document.getElementById("saveAlternativeBtn");
  const cancelAlternativeEditBtn = document.getElementById("cancelAlternativeEditBtn");
  const alternativesList = document.getElementById("alternativesList");

  const answerForm = document.getElementById("answerForm");
  const editingAnswerId = document.getElementById("editingAnswerId");
  const answerFormLabel = document.getElementById("answerFormLabel");
  const answerContentInput = document.getElementById("answerContentInput");
  const answerPrimaryInput = document.getElementById("answerPrimaryInput");
  const answerActiveInput = document.getElementById("answerActiveInput");
  const saveAnswerBtn = document.getElementById("saveAnswerBtn");
  const cancelAnswerEditBtn = document.getElementById("cancelAnswerEditBtn");
  const answersList = document.getElementById("answersList");

  let currentUser = null;
  let categoriesCache = [];
  let activeDetailsQuestionId = null;

  function showAlert(box, message, type = "danger") {
    box.className = `alert alert-${type}`;
    box.textContent = message;
  }

  function hideAlert(box) {
    box.className = "alert d-none";
    box.textContent = "";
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

  renderAdminNav("navActions", "knowledge", currentUser);

  if (currentUser.role !== "administrador") {
    showAlert(
      pageAlert,
      "No tienes permisos de administrador para gestionar la base de conocimiento.",
      "warning"
    );
    return;
  }

  adminSection.classList.remove("d-none");

  async function loadCategories() {
    const response = await apiRequest("/categories", { method: "GET" });
    categoriesCache = response.data?.categories || [];

    const selectedFilter = categoryFilter.value;
    categoryFilter.replaceChildren();
    const allOpt = document.createElement("option");
    allOpt.value = "";
    allOpt.textContent = "Todas";
    categoryFilter.appendChild(allOpt);

    categoriesCache.forEach((cat) => {
      const opt = document.createElement("option");
      opt.value = String(cat.id);
      opt.textContent = cat.is_active ? cat.name : `${cat.name} (Inactiva)`;
      categoryFilter.appendChild(opt);
    });
    categoryFilter.value = selectedFilter;

    populateQuestionCategorySelect();
  }

  function populateQuestionCategorySelect(selectedId = "") {
    questionCategoryInput.replaceChildren();
    const placeholder = document.createElement("option");
    placeholder.value = "";
    placeholder.textContent = "Selecciona una categoría activa...";
    questionCategoryInput.appendChild(placeholder);

    categoriesCache
      .filter((cat) => cat.is_active || String(cat.id) === String(selectedId))
      .forEach((cat) => {
        const opt = document.createElement("option");
        opt.value = String(cat.id);
        opt.textContent = cat.is_active ? cat.name : `${cat.name} (Inactiva — actual)`;
        questionCategoryInput.appendChild(opt);
      });

    if (selectedId) {
      questionCategoryInput.value = String(selectedId);
    }
  }

  function buildStatusBadge(isActive) {
    const badge = document.createElement("span");
    badge.className = isActive ? "badge text-bg-success" : "badge text-bg-danger";
    badge.textContent = isActive ? "Activa" : "Inactiva";
    return badge;
  }

  function renderQuestions(questions) {
    questionsTableBody.replaceChildren();

    if (!questions.length) {
      const row = document.createElement("tr");
      const cell = document.createElement("td");
      cell.colSpan = 6;
      cell.className = "text-center text-muted py-4";
      cell.textContent = "No se encontraron preguntas frecuentes registradas.";
      row.appendChild(cell);
      questionsTableBody.appendChild(row);
      return;
    }

    questions.forEach((q) => {
      const row = document.createElement("tr");

      const idCell = document.createElement("td");
      idCell.textContent = String(q.id);

      const titleCell = document.createElement("td");
      const titleDiv = document.createElement("div");
      titleDiv.className = "fw-medium";
      titleDiv.textContent = q.title;
      titleCell.appendChild(titleDiv);

      if (q.keywords_list && q.keywords_list.length) {
        const kwWrap = document.createElement("div");
        kwWrap.className = "d-flex flex-wrap gap-1 mt-1";
        q.keywords_list.forEach((kw) => {
          const badge = document.createElement("span");
          badge.className = "badge text-bg-light border text-secondary keyword-badge";
          badge.textContent = kw;
          kwWrap.appendChild(badge);
        });
        titleCell.appendChild(kwWrap);
      }

      const catCell = document.createElement("td");
      catCell.textContent = q.category_name || "—";

      const coverageCell = document.createElement("td");
      const altBadge = document.createElement("span");
      altBadge.className = "badge text-bg-info me-1";
      altBadge.textContent = `${q.alternatives_count} alt.`;
      const ansBadge = document.createElement("span");
      ansBadge.className = q.answers_count > 0 ? "badge text-bg-primary" : "badge text-bg-warning";
      ansBadge.textContent = `${q.answers_count} resp.`;
      coverageCell.append(altBadge, ansBadge);

      const statusCell = document.createElement("td");
      statusCell.appendChild(buildStatusBadge(q.is_active));

      const actionsCell = document.createElement("td");
      actionsCell.className = "text-end";
      const group = document.createElement("div");
      group.className = "btn-group btn-group-sm";

      const detailsBtn = document.createElement("button");
      detailsBtn.type = "button";
      detailsBtn.className = "btn btn-outline-dark";
      detailsBtn.textContent = "Alt. / Resp.";
      detailsBtn.addEventListener("click", () => openDetailsModal(q.id));

      const editBtn = document.createElement("button");
      editBtn.type = "button";
      editBtn.className = "btn btn-outline-primary";
      editBtn.textContent = "Editar";
      editBtn.addEventListener("click", () => openEditQuestionModal(q));

      const toggleBtn = document.createElement("button");
      toggleBtn.type = "button";
      if (q.is_active) {
        toggleBtn.className = "btn btn-outline-danger";
        toggleBtn.textContent = "Desactivar";
        toggleBtn.addEventListener("click", () => toggleQuestionActive(q, false));
      } else {
        toggleBtn.className = "btn btn-outline-success";
        toggleBtn.textContent = "Reactivar";
        toggleBtn.addEventListener("click", () => toggleQuestionActive(q, true));
      }

      group.append(detailsBtn, editBtn, toggleBtn);
      actionsCell.appendChild(group);

      row.append(idCell, titleCell, catCell, coverageCell, statusCell, actionsCell);
      questionsTableBody.appendChild(row);
    });
  }

  async function loadQuestions() {
    const params = new URLSearchParams();
    if (searchInput.value.trim()) params.set("search", searchInput.value.trim());
    if (categoryFilter.value) params.set("category_id", categoryFilter.value);
    if (statusFilter.value) params.set("is_active", statusFilter.value);

    const query = params.toString() ? `?${params.toString()}` : "";

    try {
      const response = await apiRequest(`/questions${query}`, { method: "GET" });
      renderQuestions(response.data?.questions || []);
    } catch (error) {
      showAlert(pageAlert, error.message);
    }
  }

  function openCreateQuestionModal() {
    questionForm.reset();
    questionIdInput.value = "";
    questionModalTitle.textContent = "Nueva pregunta frecuente";
    populateQuestionCategorySelect("");
    questionActiveInput.checked = true;
    hideAlert(questionModalAlert);
    questionModal.show();
  }

  function openEditQuestionModal(q) {
    questionForm.reset();
    questionIdInput.value = String(q.id);
    questionModalTitle.textContent = `Editar pregunta #${q.id}`;
    populateQuestionCategorySelect(q.category_id);
    questionTitleInput.value = q.title;
    questionKeywordsInput.value = q.keywords || "";
    questionActiveInput.checked = Boolean(q.is_active);
    hideAlert(questionModalAlert);
    questionModal.show();
  }

  async function toggleQuestionActive(question, activeState) {
    try {
      const response = activeState
        ? await apiRequest(`/questions/${question.id}`, {
            method: "PUT",
            body: JSON.stringify({ is_active: true }),
          })
        : await apiRequest(`/questions/${question.id}`, { method: "DELETE" });

      showAlert(pageAlert, response.message, "success");
      await loadQuestions();
    } catch (error) {
      showAlert(pageAlert, error.message);
    }
  }

  function resetAlternativeForm() {
    editingAlternativeId.value = "";
    alternativeTextInput.value = "";
    alternativeFormLabel.textContent = "Agregar pregunta alternativa";
    saveAlternativeBtn.textContent = "Agregar";
    cancelAlternativeEditBtn.classList.add("d-none");
  }

  function resetAnswerForm() {
    editingAnswerId.value = "";
    answerContentInput.value = "";
    answerPrimaryInput.checked = true;
    answerActiveInput.checked = true;
    answerFormLabel.textContent = "Agregar respuesta";
    saveAnswerBtn.textContent = "Guardar respuesta";
    cancelAnswerEditBtn.classList.add("d-none");
  }

  function renderAlternativesList(alternatives) {
    alternativesList.replaceChildren();
    altCountBadge.textContent = String(alternatives.length);

    if (!alternatives.length) {
      const empty = document.createElement("p");
      empty.className = "text-muted small mb-0";
      empty.textContent = "Aún no hay preguntas alternativas registradas.";
      alternativesList.appendChild(empty);
      return;
    }

    alternatives.forEach((alt) => {
      const item = document.createElement("div");
      item.className =
        "knowledge-item-card p-2 px-3 d-flex justify-content-between align-items-center gap-2";

      const textSpan = document.createElement("span");
      textSpan.textContent = alt.text;

      const btnGroup = document.createElement("div");
      btnGroup.className = "btn-group btn-group-sm flex-shrink-0";

      const editBtn = document.createElement("button");
      editBtn.type = "button";
      editBtn.className = "btn btn-outline-primary";
      editBtn.textContent = "Editar";
      editBtn.addEventListener("click", () => {
        editingAlternativeId.value = String(alt.id);
        alternativeTextInput.value = alt.text;
        alternativeFormLabel.textContent = `Editando alternativa #${alt.id}`;
        saveAlternativeBtn.textContent = "Actualizar";
        cancelAlternativeEditBtn.classList.remove("d-none");
        alternativeTextInput.focus();
      });

      const deleteBtn = document.createElement("button");
      deleteBtn.type = "button";
      deleteBtn.className = "btn btn-outline-danger";
      deleteBtn.textContent = "Eliminar";
      deleteBtn.addEventListener("click", async () => {
        try {
          const resp = await apiRequest(`/alternatives/${alt.id}`, { method: "DELETE" });
          showAlert(detailsModalAlert, resp.message, "success");
          resetAlternativeForm();
          await refreshDetailsAndTable();
        } catch (error) {
          showAlert(detailsModalAlert, error.message);
        }
      });

      btnGroup.append(editBtn, deleteBtn);
      item.append(textSpan, btnGroup);
      alternativesList.appendChild(item);
    });
  }

  function renderAnswersList(answers) {
    answersList.replaceChildren();
    ansCountBadge.textContent = String(answers.length);

    if (!answers.length) {
      const empty = document.createElement("p");
      empty.className = "text-muted small mb-0";
      empty.textContent = "Aún no hay respuestas registradas para esta pregunta.";
      answersList.appendChild(empty);
      return;
    }

    answers.forEach((ans) => {
      const card = document.createElement("div");
      card.className = "knowledge-item-card p-3";

      const header = document.createElement("div");
      header.className = "d-flex flex-wrap justify-content-between align-items-center gap-2 mb-2";

      const badges = document.createElement("div");
      badges.className = "d-flex gap-1";
      if (ans.is_primary) {
        const primaryBadge = document.createElement("span");
        primaryBadge.className = "badge text-bg-primary";
        primaryBadge.textContent = "Principal";
        badges.appendChild(primaryBadge);
      }
      badges.appendChild(buildStatusBadge(ans.is_active));

      const btnGroup = document.createElement("div");
      btnGroup.className = "btn-group btn-group-sm";

      const editBtn = document.createElement("button");
      editBtn.type = "button";
      editBtn.className = "btn btn-outline-primary";
      editBtn.textContent = "Editar";
      editBtn.addEventListener("click", () => {
        editingAnswerId.value = String(ans.id);
        answerContentInput.value = ans.content;
        answerPrimaryInput.checked = Boolean(ans.is_primary);
        answerActiveInput.checked = Boolean(ans.is_active);
        answerFormLabel.textContent = `Editando respuesta #${ans.id}`;
        saveAnswerBtn.textContent = "Actualizar respuesta";
        cancelAnswerEditBtn.classList.remove("d-none");
        answerContentInput.focus();
      });
      btnGroup.appendChild(editBtn);

      if (ans.is_active && !ans.is_primary) {
        const setPrimaryBtn = document.createElement("button");
        setPrimaryBtn.type = "button";
        setPrimaryBtn.className = "btn btn-outline-info";
        setPrimaryBtn.textContent = "Marcar principal";
        setPrimaryBtn.addEventListener("click", async () => {
          try {
            const resp = await apiRequest(`/answers/${ans.id}`, {
              method: "PUT",
              body: JSON.stringify({ is_primary: true }),
            });
            showAlert(detailsModalAlert, resp.message, "success");
            await refreshDetailsAndTable();
          } catch (error) {
            showAlert(detailsModalAlert, error.message);
          }
        });
        btnGroup.appendChild(setPrimaryBtn);
      }

      const toggleBtn = document.createElement("button");
      toggleBtn.type = "button";
      if (ans.is_active) {
        toggleBtn.className = "btn btn-outline-danger";
        toggleBtn.textContent = "Desactivar";
        toggleBtn.addEventListener("click", async () => {
          try {
            const resp = await apiRequest(`/answers/${ans.id}`, { method: "DELETE" });
            showAlert(detailsModalAlert, resp.message, "success");
            resetAnswerForm();
            await refreshDetailsAndTable();
          } catch (error) {
            showAlert(detailsModalAlert, error.message);
          }
        });
      } else {
        toggleBtn.className = "btn btn-outline-success";
        toggleBtn.textContent = "Reactivar";
        toggleBtn.addEventListener("click", async () => {
          try {
            const resp = await apiRequest(`/answers/${ans.id}`, {
              method: "PUT",
              body: JSON.stringify({ is_active: true }),
            });
            showAlert(detailsModalAlert, resp.message, "success");
            await refreshDetailsAndTable();
          } catch (error) {
            showAlert(detailsModalAlert, error.message);
          }
        });
      }
      btnGroup.appendChild(toggleBtn);

      header.append(badges, btnGroup);

      const contentP = document.createElement("p");
      contentP.className = "mb-0 small preserve-lines";
      contentP.textContent = ans.content;

      card.append(header, contentP);
      answersList.appendChild(card);
    });
  }

  async function refreshDetailsAndTable() {
    if (!activeDetailsQuestionId) {
      return;
    }
    const resp = await apiRequest(`/questions/${activeDetailsQuestionId}`, { method: "GET" });
    const question = resp.data?.question;
    detailsQuestionSubtitle.textContent = `${question.title} (${question.category_name || "Sin categoría"})`;
    renderAlternativesList(question.alternatives || []);
    renderAnswersList(question.answers || []);
    await loadQuestions();
  }

  async function openDetailsModal(questionId) {
    activeDetailsQuestionId = questionId;
    hideAlert(detailsModalAlert);
    resetAlternativeForm();
    resetAnswerForm();

    try {
      const resp = await apiRequest(`/questions/${questionId}`, { method: "GET" });
      const question = resp.data?.question;
      detailsQuestionSubtitle.textContent = `${question.title} (${question.category_name || "Sin categoría"})`;
      renderAlternativesList(question.alternatives || []);
      renderAnswersList(question.answers || []);
      detailsModal.show();
    } catch (error) {
      showAlert(pageAlert, error.message);
    }
  }

  answerActiveInput.addEventListener("change", () => {
    if (!answerActiveInput.checked) {
      answerPrimaryInput.checked = false;
    }
  });

  answerPrimaryInput.addEventListener("change", () => {
    if (answerPrimaryInput.checked) {
      answerActiveInput.checked = true;
    }
  });

  newQuestionBtn.addEventListener("click", openCreateQuestionModal);
  cancelAlternativeEditBtn.addEventListener("click", resetAlternativeForm);
  cancelAnswerEditBtn.addEventListener("click", resetAnswerForm);

  filterForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    await loadQuestions();
  });

  clearFiltersBtn.addEventListener("click", async () => {
    filterForm.reset();
    await loadQuestions();
  });

  questionForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const editingId = questionIdInput.value;
    const categoryId = Number(questionCategoryInput.value);
    const title = questionTitleInput.value.trim();

    if (!categoryId) {
      showAlert(questionModalAlert, "Debes seleccionar una categoría activa.");
      return;
    }
    if (title.length < 3) {
      showAlert(questionModalAlert, "El título de la pregunta debe tener al menos 3 caracteres.");
      return;
    }

    const payload = {
      category_id: categoryId,
      title,
      keywords: questionKeywordsInput.value.trim(),
      is_active: questionActiveInput.checked,
    };

    saveQuestionBtn.disabled = true;
    hideAlert(questionModalAlert);

    try {
      const response = editingId
        ? await apiRequest(`/questions/${editingId}`, {
            method: "PUT",
            body: JSON.stringify(payload),
          })
        : await apiRequest("/questions", {
            method: "POST",
            body: JSON.stringify(payload),
          });

      questionModal.hide();
      showAlert(pageAlert, response.message, "success");
      await loadQuestions();
    } catch (error) {
      showAlert(questionModalAlert, error.message);
    } finally {
      saveQuestionBtn.disabled = false;
    }
  });

  alternativeForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const text = alternativeTextInput.value.trim();
    if (text.length < 3) {
      showAlert(detailsModalAlert, "La pregunta alternativa debe tener al menos 3 caracteres.");
      return;
    }

    saveAlternativeBtn.disabled = true;
    hideAlert(detailsModalAlert);

    try {
      const altId = editingAlternativeId.value;
      const response = altId
        ? await apiRequest(`/alternatives/${altId}`, {
            method: "PUT",
            body: JSON.stringify({ text }),
          })
        : await apiRequest(`/questions/${activeDetailsQuestionId}/alternatives`, {
            method: "POST",
            body: JSON.stringify({ text }),
          });

      showAlert(detailsModalAlert, response.message, "success");
      resetAlternativeForm();
      await refreshDetailsAndTable();
    } catch (error) {
      showAlert(detailsModalAlert, error.message);
    } finally {
      saveAlternativeBtn.disabled = false;
    }
  });

  answerForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const content = answerContentInput.value.trim();
    if (content.length < 3) {
      showAlert(detailsModalAlert, "La respuesta debe tener al menos 3 caracteres.");
      return;
    }

    const payload = {
      content,
      is_primary: answerPrimaryInput.checked,
      is_active: answerActiveInput.checked,
    };

    saveAnswerBtn.disabled = true;
    hideAlert(detailsModalAlert);

    try {
      const ansId = editingAnswerId.value;
      const response = ansId
        ? await apiRequest(`/answers/${ansId}`, {
            method: "PUT",
            body: JSON.stringify(payload),
          })
        : await apiRequest(`/questions/${activeDetailsQuestionId}/answers`, {
            method: "POST",
            body: JSON.stringify(payload),
          });

      showAlert(detailsModalAlert, response.message, "success");
      resetAnswerForm();
      await refreshDetailsAndTable();
    } catch (error) {
      showAlert(detailsModalAlert, error.message);
    } finally {
      saveAnswerBtn.disabled = false;
    }
  });

  await loadCategories();
  await loadQuestions();
});
