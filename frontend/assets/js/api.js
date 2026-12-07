/**
 * Cliente HTTP y utilidades de sesión JWT para HelpDesk AI.
 */

const API_BASE_URL = "/api";
const TOKEN_STORAGE_KEY = "helpdesk_token";
const USER_STORAGE_KEY = "helpdesk_user";
const THEME_STORAGE_KEY = "helpdesk_theme";
const SETTINGS_STORAGE_KEY = "helpdesk_settings";

const DEFAULT_USER_SETTINGS = {
  fontSize: "normal",
  showSplash: true,
  reducedMotion: false,
  showTimestamps: true,
};

function getUserSettings() {
  try {
    const raw = localStorage.getItem(SETTINGS_STORAGE_KEY);
    if (!raw) {
      return { ...DEFAULT_USER_SETTINGS };
    }
    return { ...DEFAULT_USER_SETTINGS, ...JSON.parse(raw) };
  } catch {
    return { ...DEFAULT_USER_SETTINGS };
  }
}

function applyUserSettings(settings) {
  const merged = { ...DEFAULT_USER_SETTINGS, ...(settings || {}) };
  localStorage.setItem(SETTINGS_STORAGE_KEY, JSON.stringify(merged));

  const sizeMap = {
    normal: "100%",
    large: "108%",
    xlarge: "116%",
  };
  document.documentElement.style.fontSize = sizeMap[merged.fontSize] || "100%";
  document.documentElement.classList.toggle("hd-reduced-motion", Boolean(merged.reducedMotion));
  document.documentElement.classList.toggle("hd-hide-timestamps", !merged.showTimestamps);
  return merged;
}

function resetUserSettings() {
  applyTheme("light");
  return applyUserSettings({ ...DEFAULT_USER_SETTINGS });
}

function getTheme() {
  const saved = localStorage.getItem(THEME_STORAGE_KEY);
  return saved === "dark" ? "dark" : "light";
}

function updateThemeButtons(theme) {
  const isDark = theme === "dark";
  document.querySelectorAll("[data-theme-toggle]").forEach((btn) => {
    btn.textContent = isDark ? "☀ Fondo blanco" : "🌙 Fondo negro";
    btn.setAttribute(
      "aria-label",
      isDark ? "Cambiar a fondo blanco" : "Cambiar a fondo negro"
    );
    btn.title = isDark ? "Cambiar a fondo blanco" : "Cambiar a fondo negro";
  });
}

function applyTheme(theme) {
  const normalized = theme === "dark" ? "dark" : "light";
  document.documentElement.setAttribute("data-theme", normalized);
  document.documentElement.setAttribute("data-bs-theme", normalized);
  localStorage.setItem(THEME_STORAGE_KEY, normalized);
  updateThemeButtons(normalized);
}

function toggleTheme() {
  applyTheme(getTheme() === "dark" ? "light" : "dark");
}

function createThemeToggleButton() {
  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = "btn btn-sm hd-theme-toggle";
  btn.setAttribute("data-theme-toggle", "true");
  btn.addEventListener("click", toggleTheme);
  const isDark = getTheme() === "dark";
  btn.textContent = isDark ? "☀ Fondo blanco" : "🌙 Fondo negro";
  btn.setAttribute(
    "aria-label",
    isDark ? "Cambiar a fondo blanco" : "Cambiar a fondo negro"
  );
  return btn;
}

function ensureBrandFavicon() {
  if (!document.querySelector('link[rel="icon"]')) {
    const link = document.createElement("link");
    link.rel = "icon";
    link.type = "image/svg+xml";
    link.href = "/assets/img/logo.svg";
    document.head.appendChild(link);
  }
}

function redirectToHomeOnReload() {
  try {
    const path = window.location.pathname;
    if (path === "/" || path === "/index.html") {
      return;
    }
    const navEntries = performance.getEntriesByType("navigation");
    const isReload =
      navEntries && navEntries.length > 0
        ? navEntries[0].type === "reload"
        : performance.navigation && performance.navigation.type === 1;
    if (isReload) {
      window.location.replace("/");
    }
  } catch {
    // Ignorar si el navegador no soporta Navigation Timing
  }
}

redirectToHomeOnReload();
applyTheme(getTheme());
applyUserSettings(getUserSettings());

document.addEventListener("DOMContentLoaded", () => {
  ensureBrandFavicon();
  updateThemeButtons(getTheme());
});

function saveSession(token, user) {
  localStorage.setItem(TOKEN_STORAGE_KEY, token);
  localStorage.setItem(USER_STORAGE_KEY, JSON.stringify(user));
}

function getToken() {
  return localStorage.getItem(TOKEN_STORAGE_KEY);
}

function getStoredUser() {
  const raw = localStorage.getItem(USER_STORAGE_KEY);
  if (!raw) {
    return null;
  }
  try {
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

function clearSession() {
  localStorage.removeItem(TOKEN_STORAGE_KEY);
  localStorage.removeItem(USER_STORAGE_KEY);
}

async function apiRequest(endpoint, options = {}) {
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };

  const token = getToken();
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers,
  });

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    const errorMessage = data?.message || "No se pudo completar la solicitud.";
    const error = new Error(errorMessage);
    error.status = response.status;
    error.details = data?.details || null;
    throw error;
  }

  return data;
}
