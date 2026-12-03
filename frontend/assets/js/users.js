/**
 * Controlador del módulo administrativo de Usuarios y Roles.
 */

document.addEventListener("DOMContentLoaded", async () => {
  const pageAlert = document.getElementById("pageAlert");
  const adminSection = document.getElementById("adminSection");
  const userBadge = document.getElementById("currentUserBadge");
  const logoutBtn = document.getElementById("logoutBtn");
  const usersTableBody = document.getElementById("usersTableBody");
  const filterForm = document.getElementById("filterForm");
  const clearFiltersBtn = document.getElementById("clearFiltersBtn");
  const newUserBtn = document.getElementById("newUserBtn");

  const userModalElement = document.getElementById("userModal");
  const userModal = new bootstrap.Modal(userModalElement);
  const userModalTitle = document.getElementById("userModalTitle");
  const modalAlert = document.getElementById("modalAlert");
  const userForm = document.getElementById("userForm");
  const saveUserBtn = document.getElementById("saveUserBtn");

  const userIdInput = document.getElementById("userIdInput");
  const fullNameInput = document.getElementById("userFullNameInput");
  const emailInput = document.getElementById("userEmailInput");
  const passwordInput = document.getElementById("userPasswordInput");
  const passwordOptionalNote = document.getElementById("passwordOptionalNote");
  const roleInput = document.getElementById("userRoleInput");
  const activeInput = document.getElementById("userActiveInput");

  let currentUser = null;
  let cachedUsers = [];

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
      "No tienes permisos de administrador para acceder a la gestión de usuarios.",
      "warning"
    );
    return;
  }

  adminSection.classList.remove("d-none");

  function buildRoleBadge(role) {
    const badge = document.createElement("span");
    badge.className = role === "administrador" ? "badge text-bg-dark" : "badge text-bg-secondary";
    badge.textContent = role === "administrador" ? "Administrador" : "Usuario";
    return badge;
  }

  function buildStatusBadge(isActive) {
    const badge = document.createElement("span");
    badge.className = isActive ? "badge text-bg-success" : "badge text-bg-danger";
    badge.textContent = isActive ? "Activo" : "Inactivo";
    return badge;
  }

  function renderUsers(users) {
    usersTableBody.replaceChildren();

    if (!users.length) {
      const row = document.createElement("tr");
      const cell = document.createElement("td");
      cell.colSpan = 6;
      cell.className = "text-center text-muted py-4";
      cell.textContent = "No se encontraron usuarios con los criterios aplicados.";
      row.appendChild(cell);
      usersTableBody.appendChild(row);
      return;
    }

    users.forEach((user) => {
      const row = document.createElement("tr");

      const idCell = document.createElement("td");
      idCell.textContent = String(user.id);

      const nameCell = document.createElement("td");
      nameCell.className = "fw-medium";
      nameCell.textContent = user.full_name;

      const emailCell = document.createElement("td");
      emailCell.textContent = user.email;

      const roleCell = document.createElement("td");
      roleCell.appendChild(buildRoleBadge(user.role));

      const statusCell = document.createElement("td");
      statusCell.appendChild(buildStatusBadge(user.is_active));

      const actionsCell = document.createElement("td");
      actionsCell.className = "text-end";

      const actionsGroup = document.createElement("div");
      actionsGroup.className = "btn-group btn-group-sm";

      const editBtn = document.createElement("button");
      editBtn.type = "button";
      editBtn.className = "btn btn-outline-primary";
      editBtn.textContent = "Editar";
      editBtn.addEventListener("click", () => openEditModal(user));

      const toggleBtn = document.createElement("button");
      toggleBtn.type = "button";
      if (user.is_active) {
        toggleBtn.className = "btn btn-outline-danger";
        toggleBtn.textContent = "Desactivar";
        if (user.id === currentUser.id) {
          toggleBtn.disabled = true;
          toggleBtn.title = "No puedes desactivar tu propia cuenta";
        } else {
          toggleBtn.addEventListener("click", () => handleDeactivate(user));
        }
      } else {
        toggleBtn.className = "btn btn-outline-success";
        toggleBtn.textContent = "Reactivar";
        toggleBtn.addEventListener("click", () => handleReactivate(user));
      }

      actionsGroup.append(editBtn, toggleBtn);
      actionsCell.appendChild(actionsGroup);

      row.append(idCell, nameCell, emailCell, roleCell, statusCell, actionsCell);
      usersTableBody.appendChild(row);
    });
  }

  async function loadUsers() {
    const params = new URLSearchParams();
    const search = document.getElementById("searchInput").value.trim();
    const role = document.getElementById("roleFilter").value;
    const isActive = document.getElementById("statusFilter").value;

    if (search) params.set("search", search);
    if (role) params.set("role", role);
    if (isActive) params.set("is_active", isActive);

    const query = params.toString() ? `?${params.toString()}` : "";

    try {
      const response = await apiRequest(`/users${query}`, { method: "GET" });
      cachedUsers = response.data?.users || [];
      renderUsers(cachedUsers);
    } catch (error) {
      showPageAlert(error.message);
    }
  }

  function openCreateModal() {
    userForm.reset();
    userIdInput.value = "";
    userModalTitle.textContent = "Nuevo usuario";
    passwordOptionalNote.classList.add("d-none");
    passwordInput.required = true;
    roleInput.value = "usuario";
    activeInput.checked = true;
    roleInput.disabled = false;
    activeInput.disabled = false;
    modalAlert.className = "alert d-none";
    userModal.show();
  }

  function openEditModal(user) {
    userForm.reset();
    userIdInput.value = String(user.id);
    userModalTitle.textContent = `Editar usuario #${user.id}`;
    fullNameInput.value = user.full_name;
    emailInput.value = user.email;
    passwordInput.value = "";
    passwordInput.required = false;
    passwordOptionalNote.classList.remove("d-none");
    roleInput.value = user.role;
    activeInput.checked = Boolean(user.is_active);

    const isSelf = user.id === currentUser.id;
    roleInput.disabled = isSelf;
    activeInput.disabled = isSelf;

    modalAlert.className = "alert d-none";
    userModal.show();
  }

  async function handleDeactivate(user) {
    try {
      const response = await apiRequest(`/users/${user.id}`, { method: "DELETE" });
      showPageAlert(response.message, "success");
      await loadUsers();
    } catch (error) {
      showPageAlert(error.message);
    }
  }

  async function handleReactivate(user) {
    try {
      const response = await apiRequest(`/users/${user.id}`, {
        method: "PUT",
        body: JSON.stringify({ is_active: true }),
      });
      showPageAlert(response.message, "success");
      await loadUsers();
    } catch (error) {
      showPageAlert(error.message);
    }
  }

  newUserBtn.addEventListener("click", openCreateModal);

  filterForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    await loadUsers();
  });

  clearFiltersBtn.addEventListener("click", async () => {
    filterForm.reset();
    await loadUsers();
  });

  userForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const editingId = userIdInput.value;
    const payload = {
      full_name: fullNameInput.value.trim(),
      email: emailInput.value.trim(),
      role: roleInput.value,
      is_active: activeInput.checked,
    };

    const passwordValue = passwordInput.value;
    if (!editingId || passwordValue) {
      payload.password = passwordValue;
    }

    saveUserBtn.disabled = true;
    modalAlert.className = "alert d-none";

    try {
      let response;
      if (editingId) {
        response = await apiRequest(`/users/${editingId}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
      } else {
        response = await apiRequest("/users", {
          method: "POST",
          body: JSON.stringify(payload),
        });
      }

      userModal.hide();
      showPageAlert(response.message, "success");
      await loadUsers();
    } catch (error) {
      showModalAlert(error.message);
    } finally {
      saveUserBtn.disabled = false;
    }
  });

  await loadUsers();
});
