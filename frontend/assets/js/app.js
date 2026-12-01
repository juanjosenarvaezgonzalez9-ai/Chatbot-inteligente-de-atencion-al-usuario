/**
 * Controlador de la vista inicial de HelpDesk AI.
 */

document.addEventListener("DOMContentLoaded", () => {
  const checkButton = document.getElementById("checkHealthBtn");
  const resultBox = document.getElementById("healthResult");
  const statusMessage = document.getElementById("statusMessage");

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
