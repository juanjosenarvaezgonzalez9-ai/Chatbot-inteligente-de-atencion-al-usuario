/**
 * Helper compartido para construir la barra de navegación según sesión y rol.
 */

function renderAdminNav(containerId, activeKey, user, onLogout = null) {
  const container = document.getElementById(containerId);
  if (!container) {
    return;
  }

  container.replaceChildren();

  if (!user) {
    const loginLink = document.createElement("a");
    loginLink.href = "/pages/auth.html";
    loginLink.className = "btn btn-light btn-sm text-primary fw-semibold";
    loginLink.textContent = "Iniciar sesión";
    container.appendChild(loginLink);
    return;
  }

  const userBadge = document.createElement("span");
  userBadge.className = "badge text-bg-light text-primary";
  userBadge.textContent = `${user.full_name} (${user.role})`;
  container.appendChild(userBadge);

  const navItems = [
    { key: "home", label: "Inicio", href: "/", adminOnly: false },
    { key: "chat", label: "Chatbot", href: "/pages/chat.html", adminOnly: false },
    { key: "dashboard", label: "Dashboard", href: "/pages/dashboard.html", adminOnly: true },
    { key: "knowledge", label: "Base de Conocimiento", href: "/pages/knowledge.html", adminOnly: true },
    { key: "categories", label: "Categorías", href: "/pages/categories.html", adminOnly: true },
    { key: "users", label: "Usuarios", href: "/pages/users.html", adminOnly: true },
  ];

  navItems.forEach((item) => {
    if (item.adminOnly && user.role !== "administrador") {
      return;
    }
    const link = document.createElement("a");
    link.href = item.href;
    link.className =
      activeKey === item.key
        ? "btn btn-light btn-sm text-primary fw-semibold"
        : "btn btn-outline-light btn-sm";
    link.textContent = item.label;
    container.appendChild(link);
  });

  const logoutBtn = document.createElement("button");
  logoutBtn.type = "button";
  logoutBtn.className = "btn btn-outline-light btn-sm";
  logoutBtn.textContent = "Cerrar sesión";
  logoutBtn.addEventListener("click", () => {
    clearSession();
    if (typeof onLogout === "function") {
      onLogout();
      return;
    }
    window.location.href = "/pages/auth.html";
  });
  container.appendChild(logoutBtn);
}
