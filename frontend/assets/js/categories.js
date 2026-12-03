/**
 * Controlador del módulo administrativo de Categorías.
 */

document.addEventListener("DOMContentLoaded", async () => {
  const pageAlert = document.getElementById("pageAlert");
  const adminSection = document.getElementById("adminSection");
  const userBadge = document.getElementById("currentUserBadge");
  const logoutBtn = document.getElementById("logoutBtn");
  const categoriesTableBody = document.getElementById("categoriesTableBody");
  const filterForm = document.getElementById("filterForm");
  const clearFiltersBtn = document.getElementById("clearFiltersBtn");
  const newCategoryBtn = document.getElementById("newCategoryBtn");

  const categoryModalElement = document.getElementById("categoryModal");
  const categoryModal = new bootstrap.Modal(categoryModalElement);
  const categoryModalTitle = document.getElementById("categoryModalTitle");
  const modalAlert = document.getElementById("modalAlert");
  const categoryForm = document.getElementById("categoryForm");
  const saveCategoryBtn = document.getElementById("saveCategoryBtn");

  const categoryIdInput = document.getElementById("categoryIdInput");
  const nameInput = document.getElementById("categoryNameInput");
  const descriptionInput = document.getElementById("categoryDescriptionInput");
  const activeInput = document.getElementById("categoryActiveInput");

  let currentUser = null;

  function showPageAlert(message, type = "danger") {
    pageAlert.className = `alert alert-${type}`;
    pageAlert.textContent = message;
  }

  function showModalAlert(message, type = "danger") {
    modalAlert.className = `alert alert-${type}`;
    modalAlert.textContent = message;
  }

  logoutBtn?.addEventListener("click", () => {
    clearSession();
    window.location.href = "/pages/auth.html";
  });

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

  userBadge.textContent = `${currentUser.full_name} (${currentUser.role})`;
  userBadge.classList.remove("d-none");

  if (currentUser.role !== "administrador") {
    showPageAlert(
      "No tienes permisos de administrador para gestionar categorías.",
      "warning"
    );
    return;
  }

  adminSection.classList.remove("d-none");

  function buildStatusBadge(isActive) {
    const badge = document.createElement("span");
    badge.className = isActive ? "badge text-bg-success" : "badge text-bg-danger";
    badge.textContent = isActive ? "Activa" : "Inactiva";
    return badge;
  }

  function renderCategories(categories) {
    categoriesTableBody.replaceChildren();

    if (!categories.length) {
      const row = document.createElement("tr");
      const cell = document.createElement("td");
      cell.colSpan = 5;
      cell.className = "text-center text-muted py-4";
      cell.textContent = "No se encontraron categorías con los criterios aplicados.";
      row.appendChild(cell);
      categoriesTableBody.appendChild(row);
      return;
    }

    categories.forEach((category) => {
      const row = document.createElement("tr");

      const idCell = document.createElement("td");
      idCell.textContent = String(category.id);

      const nameCell = document.createElement("td");
      nameCell.className = "fw-medium";
      nameCell.textContent = category.name;

      const descriptionCell = document.createElement("td");
      descriptionCell.className = "text-muted small";
      descriptionCell.textContent = category.description || "Sin descripción";

      const statusCell = document.createElement("td");
      statusCell.appendChild(buildStatusBadge(category.is_active));

      const actionsCell = document.createElement("td");
      actionsCell.className = "text-end";

      const actionsGroup = document.createElement("div");
      actionsGroup.className = "btn-group btn-group-sm";

      const editBtn = document.createElement("button");
      editBtn.type = "button";
      editBtn.className = "btn btn-outline-primary";
      editBtn.textContent = "Editar";
      editBtn.addEventListener("click", () => openEditModal(category));

      const toggleBtn = document.createElement("button");
      toggleBtn.type = "button";
      if (category.is_active) {
        toggleBtn.className = "btn btn-outline-danger";
        toggleBtn.textContent = "Desactivar";
        toggleBtn.addEventListener("click", () => handleDeactivate(category));
      } else {
        toggleBtn.className = "btn btn-outline-success";
        toggleBtn.textContent = "Reactivar";
        toggleBtn.addEventListener("click", () => handleReactivate(category));
      }

      actionsGroup.append(editBtn, toggleBtn);
      actionsCell.appendChild(actionsGroup);

      row.append(idCell, nameCell, descriptionCell, statusCell, actionsCell);
      categoriesTableBody.appendChild(row);
    });
  }

  async function loadCategories() {
    const params = new URLSearchParams();
    const search = document.getElementById("searchInput").value.trim();
    const isActive = document.getElementById("statusFilter").value;

    if (search) params.set("search", search);
    if (isActive) params.set("is_active", isActive);

    const query = params.toString() ? `?${params.toString()}` : "";

    try {
      const response = await apiRequest(`/categories${query}`, { method: "GET" });
      renderCategories(response.data?.categories || []);
    } catch (error) {
      showPageAlert(error.message);
    }
  }

  function openCreateModal() {
    categoryForm.reset();
    categoryIdInput.value = "";
    categoryModalTitle.textContent = "Nueva categoría";
    activeInput.checked = true;
    modalAlert.className = "alert d-none";
    categoryModal.show();
  }

  function openEditModal(category) {
    categoryForm.reset();
    categoryIdInput.value = String(category.id);
    categoryModalTitle.textContent = `Editar categoría #${category.id}`;
    nameInput.value = category.name;
    descriptionInput.value = category.description || "";
    activeInput.checked = Boolean(category.is_active);
    modalAlert.className = "alert d-none";
    categoryModal.show();
  }

  async function handleDeactivate(category) {
    try {
      const response = await apiRequest(`/categories/${category.id}`, { method: "DELETE" });
      showPageAlert(response.message, "success");
      await loadCategories();
    } catch (error) {
      showPageAlert(error.message);
    }
  }

  async function handleReactivate(category) {
    try {
      const response = await apiRequest(`/categories/${category.id}`, {
        method: "PUT",
        body: JSON.stringify({ is_active: true }),
      });
      showPageAlert(response.message, "success");
      await loadCategories();
    } catch (error) {
      showPageAlert(error.message);
    }
  }

  newCategoryBtn.addEventListener("click", openCreateModal);

  filterForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    await loadCategories();
  });

  clearFiltersBtn.addEventListener("click", async () => {
    filterForm.reset();
    await loadCategories();
  });

  categoryForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const editingId = categoryIdInput.value;
    const payload = {
      name: nameInput.value.trim(),
      description: descriptionInput.value.trim(),
      is_active: activeInput.checked,
    };

    saveCategoryBtn.disabled = true;
    modalAlert.className = "alert d-none";

    try {
      let response;
      if (editingId) {
        response = await apiRequest(`/categories/${editingId}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
      } else {
        response = await apiRequest("/categories", {
          method: "POST",
          body: JSON.stringify(payload),
        });
      }

      categoryModal.hide();
      showPageAlert(response.message, "success");
      await loadCategories();
    } catch (error) {
      showModalAlert(error.message);
    } finally {
      saveCategoryBtn.disabled = false;
    }
  });

  await loadCategories();
});
