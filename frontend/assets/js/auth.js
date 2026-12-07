/**
 * Controlador de inicio de sesión y registro de usuarios.
 */

document.addEventListener("DOMContentLoaded", async () => {
  const alertBox = document.getElementById("authAlert");
  const loginForm = document.getElementById("loginForm");
  const registerForm = document.getElementById("registerForm");
  const loginBtn = document.getElementById("loginSubmitBtn");
  const registerBtn = document.getElementById("registerSubmitBtn");

  const openForgotPasswordBtn = document.getElementById("openForgotPasswordBtn");
  const forgotPasswordPanel = document.getElementById("forgotPasswordPanel");
  const forgotPasswordForm = document.getElementById("forgotPasswordForm");
  const forgotEmail = document.getElementById("forgotEmail");
  const forgotSubmitBtn = document.getElementById("forgotSubmitBtn");
  const cancelForgotBtn = document.getElementById("cancelForgotBtn");
  const forgotPreviewBox = document.getElementById("forgotPreviewBox");

  const resetPasswordPanel = document.getElementById("resetPasswordPanel");
  const resetPasswordForm = document.getElementById("resetPasswordForm");
  const resetNewPassword = document.getElementById("resetNewPassword");
  const resetSubmitBtn = document.getElementById("resetSubmitBtn");

  const urlParams = new URLSearchParams(window.location.search);
  let activeResetToken = urlParams.get("reset_token") || "";

  if (activeResetToken && resetPasswordPanel) {
    resetPasswordPanel.classList.remove("d-none");
  }

  function hideAlert() {
    alertBox.className = "alert d-none";
    alertBox.textContent = "";
  }

  if (openForgotPasswordBtn && forgotPasswordPanel) {
    openForgotPasswordBtn.addEventListener("click", () => {
      hideAlert();
      forgotPasswordPanel.classList.toggle("d-none");
      if (forgotEmail && !forgotPasswordPanel.classList.contains("d-none")) {
        forgotEmail.focus();
      }
    });
  }

  if (cancelForgotBtn && forgotPasswordPanel) {
    cancelForgotBtn.addEventListener("click", () => {
      forgotPasswordPanel.classList.add("d-none");
    });
  }

  if (forgotPasswordForm) {
    forgotPasswordForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      hideAlert();
      if (forgotPreviewBox) {
        forgotPreviewBox.classList.add("d-none");
        forgotPreviewBox.replaceChildren();
      }
      forgotSubmitBtn.disabled = true;

      try {
        const resp = await apiRequest("/auth/forgot-password", {
          method: "POST",
          body: JSON.stringify({
            email: forgotEmail.value.trim(),
          }),
        });
        showAlert(resp.message, "success");
        if (resp.data?.reset_token && resetPasswordPanel) {
          activeResetToken = resp.data.reset_token;
          resetPasswordPanel.classList.remove("d-none");
          if (resetNewPassword) {
            resetNewPassword.focus();
          }
        }
        if (resp.data?.reset_link && forgotPreviewBox) {
          const msgText = document.createElement("div");
          msgText.className = "mb-2";
          msgText.textContent =
            "Modo local (sin servidor SMTP configurado): usa este enlace directo para restablecer tu contraseña:";
          const linkEl = document.createElement("a");
          linkEl.href = resp.data.reset_link;
          linkEl.className = "fw-semibold text-break";
          linkEl.textContent = resp.data.reset_link;
          forgotPreviewBox.append(msgText, linkEl);
          forgotPreviewBox.classList.remove("d-none");
        }
      } catch (error) {
        showAlert(error.message);
      } finally {
        forgotSubmitBtn.disabled = false;
      }
    });
  }

  if (resetPasswordForm) {
    resetPasswordForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      hideAlert();
      resetSubmitBtn.disabled = true;

      try {
        const resp = await apiRequest("/auth/reset-password", {
          method: "POST",
          body: JSON.stringify({
            token: activeResetToken,
            new_password: resetNewPassword.value,
          }),
        });
        showAlert(resp.message, "success");
        resetPasswordPanel.classList.add("d-none");
        resetNewPassword.value = "";
        activeResetToken = "";
        window.history.replaceState({}, document.title, "/pages/auth.html");
      } catch (error) {
        showAlert(error.message);
      } finally {
        resetSubmitBtn.disabled = false;
      }
    });
  }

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
