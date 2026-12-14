/**
 * Controlador de inicio de sesión y registro de usuarios.
 */

document.addEventListener("DOMContentLoaded", async () => {
  const alertBox = document.getElementById("authAlert");
  const loginForm = document.getElementById("loginForm");
  const registerForm = document.getElementById("registerForm");
  const loginBtn = document.getElementById("loginSubmitBtn");
  const registerBtn = document.getElementById("registerSubmitBtn");

  function showAlert(message, type = "danger") {
    alertBox.className = `alert alert-${type}`;
    alertBox.textContent = message;
  }

  function redirectByRole(user) {
    if (user?.role === "administrador") {
      window.location.href = "/pages/dashboard.html";
      return;
    }
    window.location.href = "/pages/chat.html";
  }

  if (getToken()) {
    try {
      const meResponse = await apiRequest("/auth/me", { method: "GET" });
      const user = meResponse.data?.user;
      if (user) {
        saveSession(getToken(), user);
        redirectByRole(user);
        return;
      }
    } catch {
      clearSession();
    }
  }

  loginForm?.addEventListener("submit", async (event) => {
    event.preventDefault();
    const email = document.getElementById("loginEmail").value.trim();
    const password = document.getElementById("loginPassword").value;

    if (!email || !password) {
      showAlert("Completa tu correo electrónico y contraseña.");
      return;
    }

    loginBtn.disabled = true;
    alertBox.className = "alert d-none";

    try {
      const response = await apiRequest("/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password }),
      });

      const { access_token: token, user } = response.data;
      saveSession(token, user);
      showAlert(response.message, "success");
      redirectByRole(user);
    } catch (error) {
      showAlert(error.message);
    } finally {
      loginBtn.disabled = false;
    }
  });

  registerForm?.addEventListener("submit", async (event) => {
    event.preventDefault();
    const fullName = document.getElementById("registerName").value.trim();
    const email = document.getElementById("registerEmail").value.trim();
    const password = document.getElementById("registerPassword").value;

    if (!fullName || !email || !password) {
      showAlert("Todos los campos de registro son obligatorios.");
      return;
    }

    registerBtn.disabled = true;
    alertBox.className = "alert d-none";

    try {
      const response = await apiRequest("/auth/register", {
        method: "POST",
        body: JSON.stringify({
          full_name: fullName,
          email,
          password,
        }),
      });

      const { access_token: token, user } = response.data;
      saveSession(token, user);
      showAlert(response.message, "success");
      redirectByRole(user);
    } catch (error) {
      showAlert(error.message);
    } finally {
      registerBtn.disabled = false;
    }
  });
});
