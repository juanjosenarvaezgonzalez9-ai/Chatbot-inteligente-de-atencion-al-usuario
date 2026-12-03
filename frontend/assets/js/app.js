/**
 * Controlador de la vista principal de HelpDesk AI.
 */

document.addEventListener("DOMContentLoaded", async () => {
  const checkButton = document.getElementById("checkHealthBtn");
  const resultBox = document.getElementById("healthResult");
  const statusMessage = document.getElementById("statusMessage");
  const navAuthActions = document.getElementById("navAuthActions");
  const sessionInfo = document.getElementById("sessionInfo");
  const sessionButtons = document.getElementById("sessionButtons");

  function renderGuestSession() {
    renderAdminNav("navAuthActions", "home", null);

    if (sessionInfo) {
      sessionInfo.textContent =
        "No has iniciado sesión. Inicia sesión o regístrate para acceder al sistema.";
    }

    if (sessionButtons) {
      sessionButtons.replaceChildren();
      const authLink = document.createElement("a");
      authLink.href = "/pages/auth.html";
      authLink.className = "btn btn-outline-primary btn-sm";
      authLink.textContent = "Ir a iniciar sesión / registrarse";
      sessionButtons.appendChild(authLink);
    }
  }

  function renderAuthenticatedSession(user) {
    renderAdminNav("navAuthActions", "home", user, renderGuestSession);

    if (sessionInfo) {
      sessionInfo.textContent = `Sesión iniciada como ${user.full_name} (${user.email}) — Rol: ${user.role}.`;
    }

    if (sessionButtons) {
      sessionButtons.replaceChildren();

      const chatBtn = document.createElement("a");
      chatBtn.href = "/pages/chat.html";
      chatBtn.className = "btn btn-primary btn-sm";
      chatBtn.textContent = "Abrir Chatbot";
      sessionButtons.appendChild(chatBtn);

      if (user.role === "administrador") {
        const dashboardBtn = document.createElement("a");
        dashboardBtn.href = "/pages/dashboard.html";
        dashboardBtn.className = "btn btn-outline-primary btn-sm";
        dashboardBtn.textContent = "Abrir Dashboard";
        sessionButtons.appendChild(dashboardBtn);

        const knowledgeBtn = document.createElement("a");
        knowledgeBtn.href = "/pages/knowledge.html";
        knowledgeBtn.className = "btn btn-outline-primary btn-sm";
        knowledgeBtn.textContent = "Abrir base de conocimiento";
        sessionButtons.appendChild(knowledgeBtn);

        const categoriesBtn = document.createElement("a");
        categoriesBtn.href = "/pages/categories.html";
        categoriesBtn.className = "btn btn-outline-primary btn-sm";
        categoriesBtn.textContent = "Abrir gestión de categorías";
        sessionButtons.appendChild(categoriesBtn);

        const manageBtn = document.createElement("a");
        manageBtn.href = "/pages/users.html";
        manageBtn.className = "btn btn-outline-primary btn-sm";
        manageBtn.textContent = "Abrir gestión de usuarios";
        sessionButtons.appendChild(manageBtn);
      }

      const logoutBtn = document.createElement("button");
      logoutBtn.type = "button";
      logoutBtn.className = "btn btn-outline-danger btn-sm";
      logoutBtn.textContent = "Cerrar sesión";
      logoutBtn.addEventListener("click", () => {
        clearSession();
        renderGuestSession();
      });
      sessionButtons.appendChild(logoutBtn);
    }
  }

  if (getToken()) {
    try {
      const meResponse = await apiRequest("/auth/me", { method: "GET" });
      const user = meResponse.data?.user;
      if (user) {
        saveSession(getToken(), user);
        renderAuthenticatedSession(user);
      } else {
        clearSession();
        renderGuestSession();
      }
    } catch {
      clearSession();
      renderGuestSession();
    }
  } else {
    renderGuestSession();
  }

  if (!checkButton || !resultBox || !statusMessage) {
    return;
  }

  checkButton.addEventListener("click", async () => {
    checkButton.disabled = true;
    statusMessage.textContent = "Consultando estado del servidor...";
    resultBox.className = "alert d-none mb-0";

    try {
      const response = await apiRequest("/health", { method: "GET" });
      const info = response.data || {};
      resultBox.className = "alert alert-success mb-0";
      resultBox.textContent = `${response.message}: ${info.service} (v${info.version}) — estado "${info.status}".`;
      statusMessage.textContent = "Conexión verificada correctamente.";
    } catch (error) {
      resultBox.className = "alert alert-danger mb-0";
      resultBox.textContent = `Error al conectar con el servidor: ${error.message}`;
      statusMessage.textContent = "No fue posible establecer conexión con la API.";
    } finally {
      checkButton.disabled = false;
    }
  });
});
