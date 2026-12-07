/**
 * Helper compartido para construir el menú lateral (sidebar) según sesión y rol,
 * manteniendo la barra superior limpia sin botones amontonados.
 */

function _setSidebarOpen(isOpen) {
  const sidebar = document.getElementById("hdSidebar");
  const backdrop = document.getElementById("hdSidebarBackdrop");
  const trigger = document.getElementById("hdMenuTrigger");
  if (!sidebar || !backdrop) {
    return;
  }

  sidebar.classList.toggle("is-open", isOpen);
  backdrop.classList.toggle("is-open", isOpen);
  document.body.classList.toggle("hd-sidebar-lock", isOpen);
  sidebar.setAttribute("aria-hidden", isOpen ? "false" : "true");
  if (trigger) {
    trigger.setAttribute("aria-expanded", isOpen ? "true" : "false");
  }
}

function closeSidebar() {
  _setSidebarOpen(false);
}

function mountSidebarSection(sectionElement) {
  const sidebar = document.getElementById("hdSidebar");
  if (!sidebar || !sectionElement) {
    return;
  }
  const footer = sidebar.querySelector(".hd-sidebar-footer");
  sectionElement.classList.remove("d-none");
  if (footer) {
    sidebar.insertBefore(sectionElement, footer);
  } else {
    sidebar.appendChild(sectionElement);
  }
}

function _ensureMenuTrigger() {
  let trigger = document.getElementById("hdMenuTrigger");
  if (trigger) {
    return trigger;
  }

  const navContainer = document.querySelector(".navbar > .container, .navbar > .container-fluid");
  if (!navContainer) {
    return null;
  }

  trigger = document.createElement("button");
  trigger.id = "hdMenuTrigger";
  trigger.type = "button";
  trigger.className = "hd-menu-trigger";
  trigger.setAttribute("aria-label", "Abrir menú lateral");
  trigger.setAttribute("aria-controls", "hdSidebar");
  trigger.setAttribute("aria-expanded", "false");
  trigger.title = "Abrir menú lateral";
  trigger.textContent = "☰";
  trigger.addEventListener("click", () => {
    const sidebar = document.getElementById("hdSidebar");
    const currentlyOpen = sidebar ? sidebar.classList.contains("is-open") : false;
    _setSidebarOpen(!currentlyOpen);
  });

  navContainer.prepend(trigger);
  return trigger;
}

function _ensureSidebarShell() {
  let backdrop = document.getElementById("hdSidebarBackdrop");
  if (!backdrop) {
    backdrop = document.createElement("div");
    backdrop.id = "hdSidebarBackdrop";
    backdrop.className = "hd-sidebar-backdrop";
    backdrop.addEventListener("click", () => _setSidebarOpen(false));
    document.body.appendChild(backdrop);
  }

  let sidebar = document.getElementById("hdSidebar");
  if (!sidebar) {
    sidebar = document.createElement("aside");
    sidebar.id = "hdSidebar";
    sidebar.className = "hd-sidebar";
    sidebar.setAttribute("aria-label", "Menú de navegación lateral");
    sidebar.setAttribute("aria-hidden", "true");
    document.body.appendChild(sidebar);

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && sidebar.classList.contains("is-open")) {
        _setSidebarOpen(false);
      }
    });
  }

  return sidebar;
}

function renderAdminNav(containerId, activeKey, user, onLogout = null) {
  // Limpia la barra superior; en Inicio deja únicamente el botón "Acceder a mi cuenta"
  const topContainer = document.getElementById(containerId);
  if (topContainer) {
    topContainer.replaceChildren();
    if (activeKey === "home") {
      if (!user) {
        const accountLink = document.createElement("a");
        accountLink.href = "/pages/auth.html";
        accountLink.className = "btn btn-primary btn-sm fw-semibold hd-nav-pill";
        accountLink.textContent = "Acceder a mi cuenta";
        topContainer.appendChild(accountLink);
      } else {
        const statusChip = document.createElement("a");
        statusChip.href = "/pages/chat.html";
        statusChip.className = "badge hd-user-chip text-decoration-none d-inline-flex align-items-center gap-2";
        statusChip.title = `Sesión activa como ${user.full_name} (${user.email})`;

        const dot = document.createElement("span");
        dot.className = "hd-status-dot";
        dot.setAttribute("aria-hidden", "true");

        const label = document.createElement("span");
        label.textContent = `Sesión activa: ${user.full_name} · ${user.role}`;

        statusChip.append(dot, label);
        topContainer.appendChild(statusChip);
      }
    }
  }

  _ensureMenuTrigger();
  const sidebar = _ensureSidebarShell();
  sidebar.replaceChildren();

  // Encabezado del menú lateral
  const header = document.createElement("div");
  header.className = "hd-sidebar-header";

  const brand = document.createElement("a");
  brand.href = "/";
  brand.className = "hd-sidebar-brand";

  const logoImg = document.createElement("img");
  logoImg.src = "/assets/img/logo.svg";
  logoImg.alt = "Logo HelpDesk AI";
  logoImg.width = 34;
  logoImg.height = 34;

  const brandText = document.createElement("span");
  brandText.textContent = "HelpDesk AI";

  brand.append(logoImg, brandText);

  const closeBtn = document.createElement("button");
  closeBtn.type = "button";
  closeBtn.className = "hd-sidebar-close";
  closeBtn.setAttribute("aria-label", "Cerrar menú lateral");
  closeBtn.textContent = "✕";
  closeBtn.addEventListener("click", () => _setSidebarOpen(false));

  header.append(brand, closeBtn);
  sidebar.appendChild(header);

  // Tarjeta de usuario
  const userCard = document.createElement("div");
  userCard.className = "hd-sidebar-user";

  const avatar = document.createElement("div");
  avatar.className = "hd-sidebar-avatar";
  avatar.textContent = user?.full_name
    ? user.full_name.trim().charAt(0).toUpperCase()
    : "?";

  const userMeta = document.createElement("div");
  userMeta.className = "hd-sidebar-user-meta";

  const userName = document.createElement("div");
  userName.className = "hd-sidebar-user-name";
  userName.textContent = user ? user.full_name : "Invitado";

  const userRole = document.createElement("span");
  userRole.className = "hd-sidebar-user-role";
  userRole.textContent = user ? user.role : "Sin sesión";

  userMeta.append(userName, userRole);
  userCard.append(avatar, userMeta);
  sidebar.appendChild(userCard);

  // Enlaces de navegación verticales
  const nav = document.createElement("nav");
  nav.className = "hd-sidebar-nav";

  if (!user) {
    const guestLinks = [
      { key: "home", label: "Inicio", icon: "🏠", href: "/" },
      { key: "auth", label: "Iniciar sesión", icon: "🔑", href: "/pages/auth.html" },
    ];
    guestLinks.forEach((item) => {
      const link = document.createElement("a");
      link.href = item.href;
      link.className =
        activeKey === item.key ? "hd-sidebar-link is-active" : "hd-sidebar-link";
      const iconSpan = document.createElement("span");
      iconSpan.className = "hd-sidebar-icon";
      iconSpan.textContent = item.icon;
      const labelSpan = document.createElement("span");
      labelSpan.textContent = item.label;
      link.append(iconSpan, labelSpan);
      nav.appendChild(link);
    });
  } else {
    const navItems = [
      { key: "home", label: "Inicio", icon: "🏠", href: "/", adminOnly: false },
      { key: "chat", label: "Chatbot", icon: "💬", href: "/pages/chat.html", adminOnly: false },
      { key: "dashboard", label: "Dashboard", icon: "📊", href: "/pages/dashboard.html", adminOnly: true },
      { key: "knowledge", label: "Base de Conocimiento", icon: "📚", href: "/pages/knowledge.html", adminOnly: true },
      { key: "categories", label: "Categorías", icon: "🏷️", href: "/pages/categories.html", adminOnly: true },
      { key: "users", label: "Usuarios", icon: "👥", href: "/pages/users.html", adminOnly: true },
    ];

    navItems.forEach((item) => {
      if (item.adminOnly && user.role !== "administrador") {
        return;
      }
      if (item.key === "chat" && activeKey === "chat") {
        return;
      }
      const link = document.createElement("a");
      link.href = item.href;
      link.className =
        activeKey === item.key ? "hd-sidebar-link is-active" : "hd-sidebar-link";
      const iconSpan = document.createElement("span");
      iconSpan.className = "hd-sidebar-icon";
      iconSpan.textContent = item.icon;
      const labelSpan = document.createElement("span");
      labelSpan.textContent = item.label;
      link.append(iconSpan, labelSpan);
      nav.appendChild(link);
    });
  }

  sidebar.appendChild(nav);

  // Pie del menú lateral: cambio de tema + cerrar sesión
  const footer = document.createElement("div");
  footer.className = "hd-sidebar-footer";

  if (typeof createThemeToggleButton === "function") {
    const themeBtn = createThemeToggleButton();
    themeBtn.className = "btn btn-sm hd-sidebar-action hd-sidebar-theme-btn";
    footer.appendChild(themeBtn);
  }

  if (user) {
    const logoutBtn = document.createElement("button");
    logoutBtn.type = "button";
    logoutBtn.className = "btn btn-sm hd-sidebar-action hd-sidebar-logout-btn";
    logoutBtn.textContent = "Cerrar sesión";
    logoutBtn.addEventListener("click", () => {
      clearSession();
      _setSidebarOpen(false);
      if (typeof onLogout === "function") {
        onLogout();
        return;
      }
      window.location.href = "/pages/auth.html";
    });
    footer.appendChild(logoutBtn);
  }

  sidebar.appendChild(footer);
}
