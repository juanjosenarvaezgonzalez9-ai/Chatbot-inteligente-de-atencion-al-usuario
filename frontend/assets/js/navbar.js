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

function openSettingsModal(user) {
  _setSidebarOpen(false);
  let backdrop = document.getElementById("hdSettingsBackdrop");
  if (backdrop) {
    backdrop.remove();
  }

  const settings = typeof getUserSettings === "function" ? getUserSettings() : {};
  const currentTheme = typeof getTheme === "function" ? getTheme() : "light";

  backdrop = document.createElement("div");
  backdrop.id = "hdSettingsBackdrop";
  backdrop.className = "hd-settings-backdrop";
  backdrop.setAttribute("role", "dialog");
  backdrop.setAttribute("aria-modal", "true");
  backdrop.setAttribute("aria-label", "Configuración de HelpDesk AI");

  const panel = document.createElement("div");
  panel.className = "hd-settings-modal";

  const closeModal = () => {
    backdrop.remove();
    document.removeEventListener("keydown", onEsc);
  };
  const onEsc = (event) => {
    if (event.key === "Escape") {
      closeModal();
    }
  };
  document.addEventListener("keydown", onEsc);
  backdrop.addEventListener("click", (event) => {
    if (event.target === backdrop) {
      closeModal();
    }
  });

  // Encabezado
  const header = document.createElement("div");
  header.className = "hd-settings-header";

  const titleWrap = document.createElement("div");
  const title = document.createElement("h2");
  title.className = "h5 fw-bold mb-0";
  title.textContent = "⚙ Configuración";
  const subtitle = document.createElement("div");
  subtitle.className = "small text-muted";
  subtitle.textContent = "Administra la apariencia, accesibilidad y preferencias del sistema";
  titleWrap.append(title, subtitle);

  const closeBtn = document.createElement("button");
  closeBtn.type = "button";
  closeBtn.className = "hd-sidebar-close";
  closeBtn.setAttribute("aria-label", "Cerrar configuración");
  closeBtn.textContent = "✕";
  closeBtn.addEventListener("click", closeModal);

  header.append(titleWrap, closeBtn);

  // Pestañas de Configuración: General | Modificaciones | Correo
  const tabsNav = document.createElement("div");
  tabsNav.className = "nav nav-pills nav-fill gap-2 px-3 pt-3";
  tabsNav.setAttribute("role", "tablist");

  const body = document.createElement("div");
  body.className = "hd-settings-body";

  const tabGeneral = document.createElement("div");
  const tabModificaciones = document.createElement("div");
  tabModificaciones.className = "d-none";
  const tabCorreo = document.createElement("div");
  tabCorreo.className = "d-none";

  const tabConfigs = [
    { key: "general", label: "General", pane: tabGeneral },
    { key: "modificaciones", label: "Modificaciones", pane: tabModificaciones },
    { key: "correo", label: "Correo", pane: tabCorreo },
  ];
  const tabButtons = [];

  function activateSettingsTab(activeKey) {
    tabConfigs.forEach((cfg, idx) => {
      const isActive = cfg.key === activeKey;
      cfg.pane.classList.toggle("d-none", !isActive);
      tabButtons[idx].className = `nav-link py-1 px-2 small fw-semibold ${
        isActive ? "active" : ""
      }`;
      tabButtons[idx].setAttribute("aria-selected", isActive ? "true" : "false");
    });
  }

  tabConfigs.forEach((cfg, idx) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `nav-link py-1 px-2 small fw-semibold ${idx === 0 ? "active" : ""}`;
    btn.setAttribute("role", "tab");
    btn.setAttribute("aria-selected", idx === 0 ? "true" : "false");
    btn.textContent = cfg.label;
    btn.addEventListener("click", () => activateSettingsTab(cfg.key));
    tabButtons.push(btn);
    tabsNav.appendChild(btn);
  });

  // --- APARTADO 1: GENERAL ---
  const infoGroup = document.createElement("div");
  infoGroup.className = "hd-settings-group";
  const infoTitle = document.createElement("div");
  infoTitle.className = "hd-settings-group-title";
  infoTitle.textContent = "Información general y seguridad";

  const infoList = document.createElement("div");
  infoList.className = "small d-flex flex-column gap-2";

  const rows = [
    ["Usuario", user ? user.full_name : "Invitado (sin sesión)"],
    ["Rol", user ? user.role : "No autenticado"],
    ["Motor de IA", "Google Gemini"],
    ["Protección activa", "Filtro de seguridad HelpDesk AI"],
  ];
  rows.forEach(([k, v]) => {
    const row = document.createElement("div");
    row.className = "d-flex justify-content-between gap-2";
    const keyEl = document.createElement("span");
    keyEl.className = "text-muted";
    keyEl.textContent = `${k}:`;
    const valEl = document.createElement("span");
    valEl.className = "fw-semibold text-end";
    valEl.textContent = v;
    row.append(keyEl, valEl);
    infoList.appendChild(row);
  });
  infoGroup.append(infoTitle, infoList);
  tabGeneral.appendChild(infoGroup);

  // --- APARTADO 2: MODIFICACIONES ---
  // 1. Apariencia (Tema)
  const themeGroup = document.createElement("div");
  themeGroup.className = "hd-settings-group";
  const themeTitle = document.createElement("div");
  themeTitle.className = "hd-settings-group-title";
  themeTitle.textContent = "Apariencia";

  const themeRow = document.createElement("div");
  themeRow.className = "d-flex gap-2";

  const lightBtn = document.createElement("button");
  lightBtn.type = "button";
  lightBtn.className = `btn btn-sm flex-fill ${currentTheme === "light" ? "btn-primary" : "btn-outline-secondary"}`;
  lightBtn.textContent = "☀ Fondo blanco";

  const darkBtn = document.createElement("button");
  darkBtn.type = "button";
  darkBtn.className = `btn btn-sm flex-fill ${currentTheme === "dark" ? "btn-primary" : "btn-outline-secondary"}`;
  darkBtn.textContent = "🌙 Fondo negro";

  const syncThemeSelection = (theme) => {
    applyTheme(theme);
    lightBtn.className = `btn btn-sm flex-fill ${theme === "light" ? "btn-primary" : "btn-outline-secondary"}`;
    darkBtn.className = `btn btn-sm flex-fill ${theme === "dark" ? "btn-primary" : "btn-outline-secondary"}`;
  };
  lightBtn.addEventListener("click", () => syncThemeSelection("light"));
  darkBtn.addEventListener("click", () => syncThemeSelection("dark"));

  themeRow.append(lightBtn, darkBtn);
  themeGroup.append(themeTitle, themeRow);

  // 2. Tamaño de texto
  const fontGroup = document.createElement("div");
  fontGroup.className = "hd-settings-group";
  const fontTitle = document.createElement("div");
  fontTitle.className = "hd-settings-group-title";
  fontTitle.textContent = "Tamaño de texto";

  const fontRow = document.createElement("div");
  fontRow.className = "d-flex gap-2";
  const fontOptions = [
    { key: "normal", label: "Normal" },
    { key: "large", label: "Grande" },
    { key: "xlarge", label: "Muy grande" },
  ];
  const fontBtns = [];
  fontOptions.forEach((opt) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `btn btn-sm flex-fill ${settings.fontSize === opt.key ? "btn-primary" : "btn-outline-secondary"}`;
    btn.textContent = opt.label;
    btn.addEventListener("click", () => {
      const updated = applyUserSettings({ ...getUserSettings(), fontSize: opt.key });
      fontBtns.forEach((entry) => {
        entry.el.className = `btn btn-sm flex-fill ${updated.fontSize === entry.key ? "btn-primary" : "btn-outline-secondary"}`;
      });
    });
    fontBtns.push({ key: opt.key, el: btn });
    fontRow.appendChild(btn);
  });
  fontGroup.append(fontTitle, fontRow);

  // 3. Preferencias de interfaz y chat
  const prefGroup = document.createElement("div");
  prefGroup.className = "hd-settings-group";
  const prefTitle = document.createElement("div");
  prefTitle.className = "hd-settings-group-title";
  prefTitle.textContent = "Interfaz y chat";

  function buildToggleRow(id, labelText, checked, onChange) {
    const wrapper = document.createElement("div");
    wrapper.className = "form-check form-switch d-flex justify-content-between align-items-center ps-0 py-1";
    const lbl = document.createElement("label");
    lbl.className = "form-check-label small";
    lbl.htmlFor = id;
    lbl.textContent = labelText;

    const input = document.createElement("input");
    input.type = "checkbox";
    input.id = id;
    input.className = "form-check-input ms-3";
    input.checked = Boolean(checked);
    input.addEventListener("change", () => onChange(input.checked));

    wrapper.append(lbl, input);
    return { wrapper, input };
  }

  const splashToggle = buildToggleRow(
    "settingShowSplash",
    "Mostrar pantalla de bienvenida al abrir Inicio",
    settings.showSplash,
    (val) => applyUserSettings({ ...getUserSettings(), showSplash: val })
  );
  const timestampsToggle = buildToggleRow(
    "settingShowTimestamps",
    "Mostrar fecha y hora en los mensajes del chat",
    settings.showTimestamps,
    (val) => applyUserSettings({ ...getUserSettings(), showTimestamps: val })
  );
  const motionToggle = buildToggleRow(
    "settingReducedMotion",
    "Reducir animaciones de la interfaz",
    settings.reducedMotion,
    (val) => applyUserSettings({ ...getUserSettings(), reducedMotion: val })
  );

  prefGroup.append(prefTitle, splashToggle.wrapper, timestampsToggle.wrapper, motionToggle.wrapper);
  tabModificaciones.append(themeGroup, fontGroup, prefGroup);

  // --- APARTADO 3: CORREO ---
  const emailGroup = document.createElement("div");
  emailGroup.className = "hd-settings-group";
  const emailTitle = document.createElement("div");
  emailTitle.className = "hd-settings-group-title";
  emailTitle.textContent = "Correo de la cuenta";

  const emailBox = document.createElement("div");
  emailBox.className = "small d-flex flex-column gap-2";

  const emailValue = document.createElement("div");
  emailValue.className = "fw-semibold fs-6";
  emailValue.textContent = user?.email || "No has iniciado sesión";

  const statusRow = document.createElement("div");
  statusRow.className = "d-flex justify-content-between gap-2";
  const statusKey = document.createElement("span");
  statusKey.className = "text-muted";
  statusKey.textContent = "Estado:";
  const statusVal = document.createElement("span");
  statusVal.className = "fw-semibold text-end";
  statusVal.textContent = user ? "Sesión verificada" : "Sin sesión";
  statusRow.append(statusKey, statusVal);

  emailBox.append(emailValue, statusRow);
  emailGroup.append(emailTitle, emailBox);

  if (!user) {
    const loginHint = document.createElement("a");
    loginHint.href = "/pages/auth.html";
    loginHint.className = "btn btn-primary btn-sm mt-2";
    loginHint.textContent = "Iniciar sesión o registrarse";
    emailGroup.appendChild(loginHint);
  }
  tabCorreo.appendChild(emailGroup);

  body.append(tabGeneral, tabModificaciones, tabCorreo);

  // Pie
  const footer = document.createElement("div");
  footer.className = "hd-settings-footer";

  const resetBtn = document.createElement("button");
  resetBtn.type = "button";
  resetBtn.className = "btn btn-outline-secondary btn-sm";
  resetBtn.textContent = "Restablecer ajustes";
  resetBtn.addEventListener("click", () => {
    const reset = resetUserSettings();
    syncThemeSelection("light");
    fontBtns.forEach((entry) => {
      entry.el.className = `btn btn-sm flex-fill ${reset.fontSize === entry.key ? "btn-primary" : "btn-outline-secondary"}`;
    });
    splashToggle.input.checked = reset.showSplash;
    timestampsToggle.input.checked = reset.showTimestamps;
    motionToggle.input.checked = reset.reducedMotion;
  });

  const doneBtn = document.createElement("button");
  doneBtn.type = "button";
  doneBtn.className = "btn btn-primary btn-sm px-4";
  doneBtn.textContent = "Listo";
  doneBtn.addEventListener("click", closeModal);

  footer.append(resetBtn, doneBtn);
  panel.append(header, tabsNav, body, footer);
  backdrop.appendChild(panel);
  document.body.appendChild(backdrop);
}

function navigateWithLoadingScreen(targetUrl, message = "Cargando...") {
  let loader = document.getElementById("hdNavLoader");
  if (loader) {
    loader.remove();
  }

  loader = document.createElement("div");
  loader.id = "hdNavLoader";
  loader.className = "hd-nav-loader";
  loader.setAttribute("role", "status");
  loader.setAttribute("aria-live", "polite");

  const card = document.createElement("div");
  card.className = "hd-nav-loader-card";

  const logo = document.createElement("img");
  logo.src = "/assets/img/logo.svg";
  logo.alt = "Logo HelpDesk AI";
  logo.width = 72;
  logo.height = 72;
  logo.className = "hd-nav-loader-logo";

  const spinner = document.createElement("div");
  spinner.className = "spinner-border text-info my-3";
  spinner.setAttribute("aria-hidden", "true");

  const text = document.createElement("div");
  text.className = "hd-nav-loader-text";
  text.textContent = message;

  card.append(logo, spinner, text);
  loader.appendChild(card);
  document.body.appendChild(loader);

  window.setTimeout(() => {
    window.location.href = targetUrl;
  }, 650);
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
        const statusChip = document.createElement("span");
        statusChip.className = "badge hd-user-chip d-inline-flex align-items-center gap-2";
        statusChip.title = `Sesión activa como ${user.full_name} (${user.email})`;

        const dot = document.createElement("span");
        dot.className = "hd-status-dot";
        dot.setAttribute("aria-hidden", "true");

        const label = document.createElement("span");
        label.textContent = `Sesión activa: ${user.full_name} · ${user.role}`;

        statusChip.append(dot, label);

        const chatLink = document.createElement("a");
        chatLink.href = "/pages/chat.html";
        chatLink.className = "btn btn-primary btn-sm fw-semibold hd-nav-pill";
        chatLink.textContent = "💬 Ir al Chatbot";

        topContainer.append(statusChip, chatLink);
      }
    } else if (activeKey === "chat") {
      const homeBtn = document.createElement("button");
      homeBtn.type = "button";
      homeBtn.className = "btn btn-primary btn-sm fw-semibold hd-nav-pill";
      homeBtn.textContent = "← Volver a inicio";
      homeBtn.addEventListener("click", () => {
        window.location.href = "/";
      });
      topContainer.appendChild(homeBtn);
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

  // Pie del menú lateral: configuración y cerrar sesión
  const footer = document.createElement("div");
  footer.className = "hd-sidebar-footer";

  const settingsBtn = document.createElement("button");
  settingsBtn.type = "button";
  settingsBtn.className = "btn btn-sm hd-sidebar-action hd-sidebar-theme-btn";
  settingsBtn.textContent = "⚙ Configuración";
  settingsBtn.addEventListener("click", () => openSettingsModal(user));
  footer.appendChild(settingsBtn);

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
