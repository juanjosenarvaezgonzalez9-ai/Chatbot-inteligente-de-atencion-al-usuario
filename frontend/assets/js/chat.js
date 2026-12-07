/**
 * Controlador de la interfaz de Chatbot, Búsqueda Inteligente y Conversaciones.
 */

document.addEventListener("DOMContentLoaded", async () => {
  const pageAlert = document.getElementById("pageAlert");
  const newConversationBtn = document.getElementById("newConversationBtn");
  const conversationStatusFilter = document.getElementById("conversationStatusFilter");
  const conversationsList = document.getElementById("conversationsList");

  const quickSearchForm = document.getElementById("quickSearchForm");
  const quickSearchInput = document.getElementById("quickSearchInput");
  const quickSearchBtn = document.getElementById("quickSearchBtn");
  const recentSearchesSection = document.getElementById("recentSearchesSection");
  const recentSearchesList = document.getElementById("recentSearchesList");
  const clearRecentSearchesBtn = document.getElementById("clearRecentSearchesBtn");
  const searchResultsList = document.getElementById("searchResultsList");

  const RECENT_SEARCHES_KEY = "helpdesk_recent_searches";

  const chatHeaderTitle = document.getElementById("chatHeaderTitle");
  const chatStatusBadge = document.getElementById("chatStatusBadge");
  const closeConversationBtn = document.getElementById("closeConversationBtn");
  const chatMessagesBox = document.getElementById("chatMessagesBox");
  const suggestionsContainer = document.getElementById("suggestionsContainer");
  const suggestionsList = document.getElementById("suggestionsList");
  const closedConversationNotice = document.getElementById("closedConversationNotice");
  const chatForm = document.getElementById("chatForm");
  const chatMessageInput = document.getElementById("chatMessageInput");
  const sendMessageBtn = document.getElementById("sendMessageBtn");
  const chatImageInput = document.getElementById("chatImageInput");
  const attachImageBtn = document.getElementById("attachImageBtn");
  const chatImagePreviewBar = document.getElementById("chatImagePreviewBar");
  const chatImagePreviewThumb = document.getElementById("chatImagePreviewThumb");
  const chatImagePreviewName = document.getElementById("chatImagePreviewName");
  const clearChatImageBtn = document.getElementById("clearChatImageBtn");

  let pendingImage = null;

  let currentUser = null;
  let activeConversation = null;

  function showAlert(message, type = "danger") {
    pageAlert.className = `alert alert-${type}`;
    pageAlert.textContent = message;
  }

  function hideAlert() {
    pageAlert.className = "alert d-none";
    pageAlert.textContent = "";
  }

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

  renderAdminNav("navActions", "chat", currentUser);

  const chatHistoryPanel = document.getElementById("chatHistoryPanel");
  if (chatHistoryPanel && typeof mountSidebarSection === "function") {
    mountSidebarSection(chatHistoryPanel);
  }

  function formatTimestamp(isoString) {
    if (!isoString) {
      return "";
    }
    const hasTimezone = /(?:Z|[+-]\d{2}:\d{2})$/i.test(isoString);
    const date = new Date(hasTimezone ? isoString : `${isoString}Z`);
    if (Number.isNaN(date.getTime())) {
      return "";
    }
    return date.toLocaleString("es-CO", {
      day: "2-digit",
      month: "2-digit",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  }

  function renderWelcomeBubble() {
    chatMessagesBox.replaceChildren();
    const bubble = document.createElement("div");
    bubble.className = "chat-bubble chat-bubble-bot";

    const text = document.createElement("p");
    text.className = "mb-1";
    text.textContent =
      "Soy el asistente de HelpDesk AI. Escribe tu consulta y te ayudaré de inmediato.";

    const meta = document.createElement("div");
    meta.className = "small text-muted";
    meta.textContent = "HelpDesk AI · Asistente inteligente con Gemini";

    bubble.append(text, meta);
    chatMessagesBox.appendChild(bubble);
  }

  function appendMessageBubble(msg) {
    const isUser = msg.sender_type === "usuario";
    const bubble = document.createElement("div");
    bubble.className = isUser
      ? "chat-bubble chat-bubble-user"
      : "chat-bubble chat-bubble-bot";

    const content = document.createElement("p");
    content.className = "mb-1 preserve-lines";
    content.textContent = msg.content;
    bubble.appendChild(content);

    const meta = document.createElement("div");
    meta.className = isUser ? "small text-white-50" : "small text-muted";

    const parts = [isUser ? "Tú" : "HelpDesk AI"];
    const timeLabel = formatTimestamp(msg.created_at);
    if (timeLabel) {
      parts.push(timeLabel);
    }
    if (!isUser && typeof msg.confidence_score === "number") {
      parts.push(`Confianza: ${Math.round(msg.confidence_score * 100)}%`);
    }
    if (!isUser && msg.matched_question_title) {
      parts.push(`FAQ: ${msg.matched_question_title}`);
    }
    meta.textContent = parts.join(" · ");

    bubble.appendChild(meta);
    chatMessagesBox.appendChild(bubble);
  }

  function renderSuggestions(suggestions) {
    suggestionsList.replaceChildren();
    if (!suggestions || !suggestions.length) {
      suggestionsContainer.classList.add("d-none");
      return;
    }

    suggestions.forEach((item) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "btn btn-outline-primary btn-sm";
      btn.textContent = `${item.title} (${Math.round(item.confidence_score * 100)}%)`;
      btn.addEventListener("click", () => sendMessageToChatbot(item.title));
      suggestionsList.appendChild(btn);
    });
    suggestionsContainer.classList.remove("d-none");
  }

  function updateChatHeaderState() {
    if (!activeConversation) {
      chatHeaderTitle.textContent = "HelpDesk AI";
      chatStatusBadge.className = "badge text-bg-secondary mt-1 d-none";
      chatStatusBadge.textContent = "";
      closeConversationBtn.classList.add("d-none");
      closedConversationNotice.classList.add("d-none");
      chatMessageInput.disabled = false;
      sendMessageBtn.disabled = false;
      return;
    }

    chatHeaderTitle.textContent = activeConversation.title;
    const isOpen = activeConversation.status === "abierta";

    chatStatusBadge.className = isOpen
      ? "badge text-bg-success mt-1"
      : "badge text-bg-secondary mt-1";
    chatStatusBadge.textContent = isOpen ? "Abierta" : "Cerrada";

    if (isOpen) {
      closeConversationBtn.classList.remove("d-none");
      closedConversationNotice.classList.add("d-none");
      chatMessageInput.disabled = false;
      sendMessageBtn.disabled = false;
    } else {
      closeConversationBtn.classList.add("d-none");
      closedConversationNotice.classList.remove("d-none");
      chatMessageInput.disabled = true;
      sendMessageBtn.disabled = true;
    }
  }

  function resetToNewConversation() {
    activeConversation = null;
    updateChatHeaderState();
    renderWelcomeBubble();
    renderSuggestions([]);
    highlightActiveConversation();
    if (typeof closeSidebar === "function") {
      closeSidebar();
    }
    chatMessageInput.focus();
  }

  function highlightActiveConversation() {
    const items = conversationsList.querySelectorAll("[data-conversation-id]");
    items.forEach((item) => {
      const id = Number(item.dataset.conversationId);
      if (activeConversation && id === activeConversation.id) {
        item.classList.add("active");
      } else {
        item.classList.remove("active");
      }
    });
  }

  function renderConversationsList(conversations) {
    conversationsList.replaceChildren();

    if (!conversations.length) {
      const empty = document.createElement("p");
      empty.className = "text-muted small mb-0";
      empty.textContent = "Aún no tienes conversaciones registradas.";
      conversationsList.appendChild(empty);
      return;
    }

    conversations.forEach((conv) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.dataset.conversationId = String(conv.id);
      btn.className =
        "list-group-item list-group-item-action d-flex justify-content-between align-items-start gap-2";
      if (activeConversation && activeConversation.id === conv.id) {
        btn.classList.add("active");
      }

      const info = document.createElement("div");
      info.className = "text-start overflow-hidden";

      const title = document.createElement("div");
      title.className = "fw-medium small text-truncate";
      title.textContent = conv.title;

      const meta = document.createElement("div");
      meta.className = "small opacity-75";
      const ownerPrefix =
        currentUser.role === "administrador" && conv.user_id !== currentUser.id
          ? `${conv.user_name || "Usuario"} · `
          : "";
      meta.textContent = `${ownerPrefix}${conv.messages_count} mensajes`;

      info.append(title, meta);

      const badge = document.createElement("span");
      badge.className =
        conv.status === "abierta"
          ? "badge text-bg-success flex-shrink-0"
          : "badge text-bg-secondary flex-shrink-0";
      badge.textContent = conv.status === "abierta" ? "Abierta" : "Cerrada";

      btn.append(info, badge);
      btn.addEventListener("click", () => openConversation(conv.id));
      conversationsList.appendChild(btn);
    });
  }

  async function loadConversations() {
    const params = new URLSearchParams();
    if (conversationStatusFilter.value) {
      params.set("status", conversationStatusFilter.value);
    }
    const query = params.toString() ? `?${params.toString()}` : "";

    try {
      const resp = await apiRequest(`/conversations${query}`, { method: "GET" });
      renderConversationsList(resp.data?.conversations || []);
    } catch (error) {
      showAlert(error.message);
    }
  }

  async function openConversation(conversationId) {
    hideAlert();
    try {
      const resp = await apiRequest(`/conversations/${conversationId}`, { method: "GET" });
      activeConversation = resp.data?.conversation;
      updateChatHeaderState();
      renderSuggestions([]);

      chatMessagesBox.replaceChildren();
      const messages = activeConversation.messages || [];
      if (!messages.length) {
        renderWelcomeBubble();
      } else {
        messages.forEach(appendMessageBubble);
      }
      chatMessagesBox.scrollTop = chatMessagesBox.scrollHeight;
      highlightActiveConversation();
      if (typeof closeSidebar === "function") {
        closeSidebar();
      }
    } catch (error) {
      showAlert(error.message);
    }
  }

  function clearPendingImage() {
    pendingImage = null;
    if (chatImageInput) {
      chatImageInput.value = "";
    }
    if (chatImagePreviewBar) {
      chatImagePreviewBar.classList.add("d-none");
      chatImagePreviewBar.classList.remove("d-flex");
    }
    if (chatImagePreviewThumb) {
      chatImagePreviewThumb.src = "";
    }
  }

  if (attachImageBtn && chatImageInput) {
    attachImageBtn.addEventListener("click", () => chatImageInput.click());
    chatImageInput.addEventListener("change", () => {
      const file = chatImageInput.files && chatImageInput.files[0];
      if (!file) {
        return;
      }
      if (file.size > 5 * 1024 * 1024) {
        showAlert("La imagen no puede superar 5 MB.");
        clearPendingImage();
        return;
      }
      const reader = new FileReader();
      reader.onload = () => {
        pendingImage = {
          dataUrl: String(reader.result || ""),
          mimeType: file.type || "image/png",
          name: file.name,
        };
        if (chatImagePreviewThumb) {
          chatImagePreviewThumb.src = pendingImage.dataUrl;
        }
        if (chatImagePreviewName) {
          chatImagePreviewName.textContent = file.name;
        }
        if (chatImagePreviewBar) {
          chatImagePreviewBar.classList.remove("d-none");
          chatImagePreviewBar.classList.add("d-flex");
        }
      };
      reader.readAsDataURL(file);
    });
  }

  if (clearChatImageBtn) {
    clearChatImageBtn.addEventListener("click", clearPendingImage);
  }

  async function sendMessageToChatbot(rawMessage) {
    const message = rawMessage.trim();
    if (!pendingImage && message.length < 2) {
      showAlert("Escribe una consulta de al menos 2 caracteres o adjunta una imagen.");
      return;
    }

    hideAlert();
    sendMessageBtn.disabled = true;
    chatMessageInput.disabled = true;

    const payload = { message };
    if (pendingImage) {
      payload.image_base64 = pendingImage.dataUrl;
      payload.image_mime_type = pendingImage.mimeType;
    }
    if (activeConversation) {
      payload.conversation_id = activeConversation.id;
    }

    const sentImagePreview = pendingImage ? pendingImage.dataUrl : null;

    try {
      const isNew = !activeConversation;
      const resp = await apiRequest("/chatbot/ask", {
        method: "POST",
        body: JSON.stringify(payload),
      });

      const data = resp.data;
      activeConversation = data.conversation;
      updateChatHeaderState();

      if (isNew) {
        chatMessagesBox.replaceChildren();
      }
      if (sentImagePreview) {
        const imgBubble = document.createElement("div");
        imgBubble.className = "chat-bubble chat-bubble-user";
        const imgEl = document.createElement("img");
        imgEl.src = sentImagePreview;
        imgEl.alt = "Imagen enviada al asistente";
        imgEl.style.maxWidth = "220px";
        imgEl.style.borderRadius = "0.75rem";
        imgEl.className = "d-block mb-1";
        imgBubble.appendChild(imgEl);
        chatMessagesBox.appendChild(imgBubble);
      }
      appendMessageBubble(data.user_message);
      appendMessageBubble(data.bot_message);
      renderSuggestions(data.suggestions || []);

      clearPendingImage();
      chatMessageInput.value = "";
      chatMessagesBox.scrollTop = chatMessagesBox.scrollHeight;
      await loadConversations();
    } catch (error) {
      showAlert(error.message);
      updateChatHeaderState();
    } finally {
      if (!activeConversation || activeConversation.status === "abierta") {
        chatMessageInput.disabled = false;
        sendMessageBtn.disabled = false;
        chatMessageInput.focus();
      }
    }
  }

  function renderSearchResults(results) {
    searchResultsList.replaceChildren();

    if (!results.length) {
      const empty = document.createElement("p");
      empty.className = "text-muted small mb-0";
      empty.textContent = "No se encontraron coincidencias relevantes.";
      searchResultsList.appendChild(empty);
      return;
    }

    results.forEach((item) => {
      const card = document.createElement("div");
      card.className = "knowledge-item-card p-2";

      const header = document.createElement("div");
      header.className = "d-flex justify-content-between align-items-start gap-2 mb-1";

      const title = document.createElement("div");
      title.className = "fw-semibold small";
      title.textContent = item.title;

      const scoreBadge = document.createElement("span");
      scoreBadge.className = "badge text-bg-info flex-shrink-0";
      scoreBadge.textContent = `${Math.round(item.confidence_score * 100)}%`;

      header.append(title, scoreBadge);

      const preview = document.createElement("p");
      preview.className = "small text-muted mb-2 preserve-lines";
      preview.textContent =
        item.answer.length > 130 ? `${item.answer.slice(0, 127)}...` : item.answer;

      const askBtn = document.createElement("button");
      askBtn.type = "button";
      askBtn.className = "btn btn-outline-primary btn-sm w-100";
      askBtn.textContent = "Consultar en el chat";
      askBtn.addEventListener("click", () => {
        if (activeConversation && activeConversation.status === "cerrada") {
          resetToNewConversation();
        }
        sendMessageToChatbot(item.title);
      });

      card.append(header, preview, askBtn);
      searchResultsList.appendChild(card);
    });
  }

  chatForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    await sendMessageToChatbot(chatMessageInput.value);
  });

  newConversationBtn.addEventListener("click", () => {
    hideAlert();
    resetToNewConversation();
  });

  conversationStatusFilter.addEventListener("change", loadConversations);

  closeConversationBtn.addEventListener("click", async () => {
    if (!activeConversation) {
      return;
    }
    hideAlert();
    closeConversationBtn.disabled = true;
    try {
      const resp = await apiRequest(`/conversations/${activeConversation.id}/close`, {
        method: "PATCH",
      });
      activeConversation = resp.data?.conversation;
      updateChatHeaderState();
      showAlert(resp.message, "success");
      await loadConversations();
    } catch (error) {
      showAlert(error.message);
    } finally {
      closeConversationBtn.disabled = false;
    }
  });

  function getRecentSearches() {
    try {
      const raw = localStorage.getItem(RECENT_SEARCHES_KEY);
      const parsed = raw ? JSON.parse(raw) : [];
      return Array.isArray(parsed) ? parsed : [];
    } catch {
      return [];
    }
  }

  function renderRecentSearches() {
    if (!recentSearchesSection || !recentSearchesList) {
      return;
    }
    const items = getRecentSearches();
    recentSearchesList.replaceChildren();
    if (!items.length) {
      recentSearchesSection.classList.add("d-none");
      return;
    }

    items.forEach((term) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "btn btn-outline-secondary btn-sm py-0 px-2 rounded-pill";
      btn.textContent = term;
      btn.addEventListener("click", () => {
        if (quickSearchInput) {
          quickSearchInput.value = term;
        }
        runQuickSearch(term);
      });
      recentSearchesList.appendChild(btn);
    });
    recentSearchesSection.classList.remove("d-none");
  }

  function saveRecentSearch(term) {
    const cleaned = term.trim();
    if (cleaned.length < 2) {
      return;
    }
    const filtered = getRecentSearches().filter(
      (item) => item.toLowerCase() !== cleaned.toLowerCase()
    );
    const updated = [cleaned, ...filtered].slice(0, 8);
    localStorage.setItem(RECENT_SEARCHES_KEY, JSON.stringify(updated));
    renderRecentSearches();
  }

  async function runQuickSearch(query) {
    if (!quickSearchBtn || !searchResultsList) {
      return;
    }
    hideAlert();
    quickSearchBtn.disabled = true;
    try {
      const resp = await apiRequest(
        `/chatbot/search?q=${encodeURIComponent(query)}&limit=5`,
        { method: "GET" }
      );
      saveRecentSearch(query);
      renderSearchResults(resp.data?.results || []);
    } catch (error) {
      showAlert(error.message);
    } finally {
      quickSearchBtn.disabled = false;
    }
  }

  if (clearRecentSearchesBtn) {
    clearRecentSearchesBtn.addEventListener("click", () => {
      localStorage.removeItem(RECENT_SEARCHES_KEY);
      renderRecentSearches();
    });
  }

  if (quickSearchForm && quickSearchInput && quickSearchBtn && searchResultsList) {
    quickSearchForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      const query = quickSearchInput.value.trim();
      if (query.length < 2) {
        showAlert("Ingresa al menos 2 caracteres para buscar.");
        return;
      }
      await runQuickSearch(query);
    });
  }

  renderRecentSearches();
  resetToNewConversation();
  await loadConversations();
});
