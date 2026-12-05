(() => {
  "use strict";

  const PALETTE_STORAGE_KEY = "company_ai_palette";
  const MODE_STORAGE_KEY = "company_ai_mode";

  const THEME_PALETTES = {
    nordic: {
      id: "nordic",
      name: "Nordic Glacier",
      swatchDark: "#38bdf8",
      swatchBase: "#070d14",
      anim: "cursor-glow",
      animLabel: "Cursor FX",
      animDescription: "Interactive cursor glow and ambient glass motion enabled."
    },
    obsidian: {
      id: "obsidian",
      name: "Obsidian Monochrome",
      swatchDark: "#fafafa",
      swatchBase: "#060606",
      anim: "none",
      animLabel: "No FX",
      animDescription: "Zero extra animations for maximum speed and focus."
    },
    slate: {
      id: "slate",
      name: "Slate & Cobalt",
      swatchDark: "#3b82f6",
      swatchBase: "#0b0f19",
      anim: "subtle-motion",
      animLabel: "Subtle",
      animDescription: "Soft ambient backdrop and smooth transitions without cursor FX."
    },
    stone: {
      id: "stone",
      name: "Warm Stone",
      swatchDark: "#f59e0b",
      swatchBase: "#121110",
      anim: "none",
      animLabel: "No FX",
      animDescription: "Zero extra animations for calm, distraction-free reading."
    },
    indigo: {
      id: "indigo",
      name: "Royal Indigo",
      swatchDark: "#6366f1",
      swatchBase: "#090914",
      anim: "cursor-glow",
      animLabel: "Cursor FX",
      animDescription: "Interactive cursor ring and deep ambient glass motion enabled."
    },
    emerald: {
      id: "emerald",
      name: "Emerald & Champagne",
      swatchDark: "#10b981",
      swatchBase: "#06100d",
      anim: "subtle-motion",
      animLabel: "Subtle",
      animDescription: "Soft ambient backdrop and smooth transitions without cursor FX."
    },
    gold: {
      id: "gold",
      name: "Midnight Gold",
      swatchDark: "#d4af37",
      swatchBase: "#08080a",
      anim: "cursor-glow",
      animLabel: "Cursor FX",
      animDescription: "Warm spotlight, precision cursor ring, and subtle glass motion."
    },
    crimson: {
      id: "crimson",
      name: "Crimson & Carbon",
      swatchDark: "#dc2626",
      swatchBase: "#09090b",
      anim: "none",
      animLabel: "No FX",
      animDescription: "Zero extra animations with crisp high-contrast surfaces."
    }
  };

  const ROLE_CONFIG = {
    admin: {
      label: "Admin",
      summary: "Full employee records, salary data, company information, and administrative permissions.",
      prompts: [
        "How many employees are in the company?",
        "Show a summary of employee salaries",
        "Find employees with the role of Manager"
      ]
    },
    hr: {
      label: "HR",
      summary: "Employee details, employee search, salary data, and HR company policies.",
      prompts: [
        "How many employees are in the company?",
        "What is the average employee salary?",
        "Show employees earning more than 80000"
      ]
    },
    manager: {
      label: "Manager",
      summary: "Employee headcount, team/department scope, and permitted company information.",
      prompts: [
        "How many employees are in the company?",
        "What company policies are available?",
        "Show company project information"
      ]
    },
    employee: {
      label: "Employee",
      summary: "Own profile scope and permitted company policies, documents, and assigned projects.",
      prompts: [
        "What company policies are available?",
        "Show company documents",
        "Show assigned project information"
      ]
    }
  };

  const state = {
    user: null,
    isSending: false,
    isLoggingIn: false,
    isResetting: false,
    palette: "nordic",
    mode: "dark",
    isLiteMode: false
  };

  let elements = {};
  let statusResetTimer = null;

  const cursorController = (() => {
    let initialized = false;
    let enabled = false;
    let visible = false;
    let targetX = -200;
    let targetY = -200;
    let ringX = -200;
    let ringY = -200;
    let spotX = -200;
    let spotY = -200;
    let rafId = null;
    let spotlight = null;
    let ring = null;

    const interactiveSelector = "button, a, input, textarea, [role='button'], [role='menuitem']";

    function renderFrame() {
      if (!enabled) {
        rafId = null;
        return;
      }

      const dxRing = targetX - ringX;
      const dyRing = targetY - ringY;
      const dxSpot = targetX - spotX;
      const dySpot = targetY - spotY;

      ringX += dxRing * 0.28;
      ringY += dyRing * 0.28;
      spotX += dxSpot * 0.14;
      spotY += dySpot * 0.14;

      ring.style.transform = `translate3d(${ringX.toFixed(1)}px, ${ringY.toFixed(1)}px, 0)`;
      spotlight.style.transform = `translate3d(${spotX.toFixed(1)}px, ${spotY.toFixed(1)}px, 0)`;

      if (
        Math.abs(dxRing) > 0.1 ||
        Math.abs(dyRing) > 0.1 ||
        Math.abs(dxSpot) > 0.1 ||
        Math.abs(dySpot) > 0.1
      ) {
        rafId = requestAnimationFrame(renderFrame);
      } else {
        rafId = null;
      }
    }

    function scheduleFrame() {
      if (enabled && rafId === null) {
        rafId = requestAnimationFrame(renderFrame);
      }
    }

    function hideCursor() {
      visible = false;
      if (ring) {
        ring.style.opacity = "0";
        ring.classList.remove("cursor-active");
      }
      if (spotlight) {
        spotlight.style.opacity = "0";
      }
      if (rafId !== null) {
        cancelAnimationFrame(rafId);
        rafId = null;
      }
    }

    function setup() {
      if (initialized) return;
      if (!window.matchMedia("(hover: hover) and (pointer: fine)").matches) return;

      spotlight = document.getElementById("cursor-spotlight");
      ring = document.getElementById("cursor-ring");
      if (!spotlight || !ring) return;

      initialized = true;

      document.addEventListener(
        "pointermove",
        (event) => {
          if (!enabled || event.pointerType !== "mouse") return;
          targetX = event.clientX;
          targetY = event.clientY;

          if (!visible) {
            visible = true;
            ringX = targetX;
            ringY = targetY;
            spotX = targetX;
            spotY = targetY;
            ring.style.opacity = "1";
            spotlight.style.opacity = "1";
          }
          scheduleFrame();
        },
        { passive: true }
      );

      document.addEventListener(
        "pointerover",
        (event) => {
          if (!enabled) return;
          if (event.target instanceof Element && event.target.closest(interactiveSelector)) {
            ring.classList.add("cursor-active");
          }
        },
        { passive: true }
      );

      document.addEventListener(
        "pointerout",
        (event) => {
          if (!enabled) return;
          if (event.target instanceof Element && event.target.closest(interactiveSelector)) {
            ring.classList.remove("cursor-active");
          }
        },
        { passive: true }
      );

      document.addEventListener("mouseleave", hideCursor);
      document.addEventListener("visibilitychange", () => {
        if (document.hidden) hideCursor();
      });
    }

    return {
      setEnabled(shouldEnable) {
        setup();
        enabled = Boolean(shouldEnable) && initialized;
        if (!enabled) {
          hideCursor();
        }
      }
    };
  })();

  function detectDevicePerformance() {
    const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const lowMemory = typeof navigator.deviceMemory === "number" && navigator.deviceMemory <= 2;
    const lowCores = typeof navigator.hardwareConcurrency === "number" && navigator.hardwareConcurrency <= 2;

    if (prefersReducedMotion || lowMemory || lowCores) {
      document.documentElement.classList.add("perf-lite");
      return true;
    }
    return false;
  }

  function renderPaletteMenus() {
    const menus = [elements.loginPaletteMenu, elements.headerPaletteMenu].filter(Boolean);
    menus.forEach((menu) => {
      menu.innerHTML = "";
      Object.values(THEME_PALETTES).forEach((palette) => {
        const option = document.createElement("button");
        option.type = "button";
        option.className = "palette-option";
        option.setAttribute("role", "menuitemradio");
        option.setAttribute("aria-checked", String(palette.id === state.palette));
        if (palette.id === state.palette) {
          option.classList.add("is-selected");
        }

        const left = document.createElement("span");
        left.className = "palette-option-left";

        const swatch = document.createElement("span");
        swatch.className = "swatch-pair";
        const firstHalf = document.createElement("span");
        firstHalf.style.backgroundColor = palette.swatchBase;
        const secondHalf = document.createElement("span");
        secondHalf.style.backgroundColor = palette.swatchDark;
        swatch.appendChild(firstHalf);
        swatch.appendChild(secondHalf);

        const name = document.createElement("span");
        name.className = "palette-option-name";
        name.textContent = palette.name;

        left.appendChild(swatch);
        left.appendChild(name);

        const badge = document.createElement("span");
        badge.className = "anim-badge";
        if (palette.anim !== "none") {
          badge.classList.add("is-animated");
        }
        badge.textContent = palette.animLabel;

        option.appendChild(left);
        option.appendChild(badge);

        option.addEventListener("click", () => {
          applyTheme(palette.id, state.mode);
          closeAllMenus();
        });

        menu.appendChild(option);
      });
    });
  }

  function applyTheme(paletteId, modeName) {
    const palette = THEME_PALETTES[paletteId] || THEME_PALETTES.nordic;
    const normalizedMode = modeName === "light" ? "light" : "dark";
    const effectiveAnim = state.isLiteMode ? "none" : palette.anim;

    state.palette = palette.id;
    state.mode = normalizedMode;

    document.documentElement.setAttribute("data-palette", palette.id);
    document.documentElement.setAttribute("data-mode", normalizedMode);
    document.documentElement.setAttribute("data-anim", effectiveAnim);

    try {
      localStorage.setItem(PALETTE_STORAGE_KEY, palette.id);
      localStorage.setItem(MODE_STORAGE_KEY, normalizedMode);
    } catch {
      // Ignore storage errors
    }

    document.querySelectorAll(".palette-current-name").forEach((el) => {
      el.textContent = palette.name;
    });

    const nextModeLabel = normalizedMode === "dark" ? "Light Mode" : "Dark Mode";
    document.querySelectorAll(".mode-label").forEach((el) => {
      el.textContent = nextModeLabel;
    });

    if (elements.sidebarThemeName) {
      elements.sidebarThemeName.textContent = palette.name;
    }
    if (elements.sidebarAnimBadge) {
      elements.sidebarAnimBadge.textContent = state.isLiteMode ? "Lite Mode" : palette.animLabel;
      elements.sidebarAnimBadge.classList.toggle("is-animated", effectiveAnim !== "none");
    }
    if (elements.sidebarAnimDescription) {
      elements.sidebarAnimDescription.textContent = state.isLiteMode
        ? "Low-motion mode active for smooth device performance."
        : palette.animDescription;
    }

    cursorController.setEnabled(effectiveAnim === "cursor-glow");
    renderPaletteMenus();
  }

  function initTheme() {
    let savedPalette = "nordic";
    let savedMode = "dark";
    try {
      const storedPalette = localStorage.getItem(PALETTE_STORAGE_KEY);
      if (storedPalette && THEME_PALETTES[storedPalette]) {
        savedPalette = storedPalette;
      }
      const storedMode = localStorage.getItem(MODE_STORAGE_KEY);
      if (storedMode === "light" || storedMode === "dark") {
        savedMode = storedMode;
      }
    } catch {
      // Default to Nordic Glacier Dark
    }
    applyTheme(savedPalette, savedMode);
  }

  function toggleMode() {
    applyTheme(state.palette, state.mode === "dark" ? "light" : "dark");
  }

  function collectElements() {
    elements = {
      bootScreen: document.getElementById("boot-screen"),
      loginView: document.getElementById("login-view"),
      chatView: document.getElementById("chat-view"),

      loginPaletteBtn: document.getElementById("login-palette-btn"),
      loginPaletteMenu: document.getElementById("login-palette-menu"),
      headerPaletteBtn: document.getElementById("header-palette-btn"),
      headerPaletteMenu: document.getElementById("header-palette-menu"),
      loginModeToggle: document.getElementById("login-mode-toggle"),
      headerModeToggle: document.getElementById("header-mode-toggle"),

      loginForm: document.getElementById("login-form"),
      loginAlert: document.getElementById("login-alert"),
      usernameInput: document.getElementById("username-input"),
      passwordInput: document.getElementById("password-input"),
      usernameError: document.getElementById("username-error"),
      passwordError: document.getElementById("password-error"),
      togglePasswordBtn: document.getElementById("toggle-password-btn"),
      eyeIcon: document.getElementById("eye-icon"),
      loginSubmitBtn: document.getElementById("login-submit-btn"),
      loginBtnSpinner: document.getElementById("login-btn-spinner"),
      loginBtnText: document.getElementById("login-btn-text"),

      sidebar: document.getElementById("sidebar"),
      sidebarBackdrop: document.getElementById("sidebar-backdrop"),
      sidebarToggleBtn: document.getElementById("sidebar-toggle-btn"),
      sidebarCloseBtn: document.getElementById("sidebar-close-btn"),
      newChatBtn: document.getElementById("new-chat-btn"),
      sidebarRoleBadge: document.getElementById("sidebar-role-badge"),
      sidebarRoleSummary: document.getElementById("sidebar-role-summary"),
      sidebarThemeName: document.getElementById("sidebar-theme-name"),
      sidebarAnimBadge: document.getElementById("sidebar-anim-badge"),
      sidebarAnimDescription: document.getElementById("sidebar-anim-description"),
      sidebarUsername: document.getElementById("sidebar-username"),
      sidebarUserRoleText: document.getElementById("sidebar-user-role-text"),
      sidebarLogoutBtn: document.getElementById("sidebar-logout-btn"),

      headerUsername: document.getElementById("header-username"),
      headerRoleBadge: document.getElementById("header-role-badge"),
      accountMenuBtn: document.getElementById("account-menu-btn"),
      accountDropdown: document.getElementById("account-dropdown"),
      dropdownUsername: document.getElementById("dropdown-username"),
      dropdownRoleBadge: document.getElementById("dropdown-role-badge"),
      dropdownPermissionsList: document.getElementById("dropdown-permissions-list"),
      dropdownLogoutBtn: document.getElementById("dropdown-logout-btn"),

      chatScrollArea: document.getElementById("chat-scroll-area"),
      welcomeHeading: document.getElementById("welcome-heading"),
      welcomeDescription: document.getElementById("welcome-description"),
      starterPrompts: document.getElementById("starter-prompts"),
      messageList: document.getElementById("message-list"),
      typingIndicator: document.getElementById("typing-indicator"),

      chatErrorBanner: document.getElementById("chat-error-banner"),
      chatErrorText: document.getElementById("chat-error-text"),
      chatErrorDismiss: document.getElementById("chat-error-dismiss"),
      chatForm: document.getElementById("chat-form"),
      chatInput: document.getElementById("chat-input"),
      sendBtn: document.getElementById("send-btn"),
      composerStatus: document.getElementById("composer-status-text")
    };
  }

  function formatPermissionLabel(permissionKey) {
    return permissionKey
      .replace(/_/g, " ")
      .replace(/\b\w/g, (char) => char.toUpperCase());
  }

  function showView(viewName) {
    if (elements.bootScreen) {
      elements.bootScreen.classList.add("hidden");
    }
    if (viewName === "chat") {
      elements.loginView.classList.add("hidden");
      elements.chatView.classList.remove("hidden");
      elements.chatInput.focus();
    } else {
      elements.chatView.classList.add("hidden");
      elements.loginView.classList.remove("hidden");
      elements.usernameInput.focus();
    }
  }

  function setLoginAlert(message) {
    if (!elements.loginAlert) return;
    if (!message) {
      elements.loginAlert.textContent = "";
      elements.loginAlert.classList.add("hidden");
      return;
    }
    elements.loginAlert.textContent = message;
    elements.loginAlert.classList.remove("hidden");
  }

  function setFieldError(element, message) {
    if (!element) return;
    if (!message) {
      element.textContent = "";
      element.classList.add("hidden");
      return;
    }
    element.textContent = message;
    element.classList.remove("hidden");
  }

  function setLoginLoading(isLoading) {
    state.isLoggingIn = isLoading;
    elements.usernameInput.disabled = isLoading;
    elements.passwordInput.disabled = isLoading;
    elements.togglePasswordBtn.disabled = isLoading;
    elements.loginSubmitBtn.disabled = isLoading;
    elements.loginBtnSpinner.classList.toggle("hidden", !isLoading);
    elements.loginBtnText.textContent = isLoading ? "Signing in..." : "Sign In";
  }

  function setChatError(message) {
    if (!elements.chatErrorBanner) return;
    if (!message) {
      elements.chatErrorText.textContent = "";
      elements.chatErrorBanner.classList.add("hidden");
      return;
    }
    elements.chatErrorText.textContent = message;
    elements.chatErrorBanner.classList.remove("hidden");
  }

  function showTransientStatus(message) {
    if (!elements.composerStatus) return;
    if (statusResetTimer) {
      clearTimeout(statusResetTimer);
    }
    elements.composerStatus.textContent = message;
    statusResetTimer = setTimeout(() => {
      if (elements.composerStatus) {
        elements.composerStatus.textContent = "Role access enforced by server";
      }
    }, 2500);
  }

  function scrollToBottom() {
    elements.chatScrollArea.scrollTop = elements.chatScrollArea.scrollHeight;
  }

  function autoResizeInput() {
    elements.chatInput.style.height = "auto";
    elements.chatInput.style.height = `${Math.min(elements.chatInput.scrollHeight, 160)}px`;
  }

  function updateSendButtonState() {
    const hasText = elements.chatInput.value.trim().length > 0;
    elements.sendBtn.disabled = !hasText || state.isSending;
  }

  function closeAllMenus() {
    if (elements.accountDropdown) {
      elements.accountDropdown.classList.add("hidden");
      elements.accountMenuBtn?.setAttribute("aria-expanded", "false");
    }
    if (elements.loginPaletteMenu) {
      elements.loginPaletteMenu.classList.add("hidden");
      elements.loginPaletteBtn?.setAttribute("aria-expanded", "false");
    }
    if (elements.headerPaletteMenu) {
      elements.headerPaletteMenu.classList.add("hidden");
      elements.headerPaletteBtn?.setAttribute("aria-expanded", "false");
    }
  }

  function toggleMenu(menuEl, triggerBtn) {
    if (!menuEl || !triggerBtn) return;
    const willOpen = menuEl.classList.contains("hidden");
    closeAllMenus();
    if (willOpen) {
      menuEl.classList.remove("hidden");
      triggerBtn.setAttribute("aria-expanded", "true");
    }
  }

  function closeMobileSidebar() {
    elements.chatView.classList.remove("sidebar-open-mobile");
    elements.sidebarBackdrop.classList.add("hidden");
  }

  function toggleSidebar() {
    const isMobile = window.innerWidth <= 768;
    if (isMobile) {
      const opening = !elements.chatView.classList.contains("sidebar-open-mobile");
      elements.chatView.classList.toggle("sidebar-open-mobile", opening);
      elements.sidebarBackdrop.classList.toggle("hidden", !opening);
      elements.sidebarToggleBtn.setAttribute("aria-expanded", String(opening));
    } else {
      const collapsed = elements.chatView.classList.toggle("sidebar-collapsed");
      elements.sidebarToggleBtn.setAttribute("aria-expanded", String(!collapsed));
    }
  }

  function appendMessage(role, content, options = {}) {
    const row = document.createElement("div");
    row.className = `message-row ${role === "user" ? "message-row-user" : "message-row-assistant"}`;

    const bubble = document.createElement("div");
    bubble.className = `message-bubble ${role === "user" ? "message-user" : "message-assistant"}`;

    if (options.accessDenied) {
      bubble.classList.add("message-denied");
    }

    const sender = document.createElement("span");
    sender.className = "message-sender";
    sender.textContent = role === "user" ? (state.user ? state.user.username : "You") : "Company AI";

    const text = document.createElement("p");
    text.className = "message-content";
    text.textContent = content;

    bubble.appendChild(sender);
    bubble.appendChild(text);
    row.appendChild(bubble);
    elements.messageList.appendChild(row);
    scrollToBottom();
  }

  function applyUserContext(user, history = []) {
    state.user = user;
    const roleKey = (user.role || "employee").toLowerCase();
    const roleMeta = ROLE_CONFIG[roleKey] || ROLE_CONFIG.employee;

    elements.headerUsername.textContent = user.username;
    elements.headerRoleBadge.textContent = roleMeta.label;
    elements.sidebarUsername.textContent = user.username;
    elements.sidebarUserRoleText.textContent = roleMeta.label;
    elements.sidebarRoleBadge.textContent = roleMeta.label;
    elements.sidebarRoleSummary.textContent = roleMeta.summary;
    elements.dropdownUsername.textContent = user.username;
    elements.dropdownRoleBadge.textContent = roleMeta.label;

    elements.welcomeHeading.textContent = `Welcome, ${user.username}`;
    elements.welcomeDescription.textContent =
      `Signed in as ${roleMeta.label}. ${roleMeta.summary}`;

    elements.dropdownPermissionsList.innerHTML = "";
    const permissions = Array.isArray(user.permissions) ? user.permissions : [];
    if (permissions.length === 0) {
      const item = document.createElement("li");
      item.textContent = "Standard access";
      elements.dropdownPermissionsList.appendChild(item);
    } else {
      permissions.forEach((perm) => {
        const item = document.createElement("li");
        item.textContent = formatPermissionLabel(perm);
        elements.dropdownPermissionsList.appendChild(item);
      });
    }

    elements.starterPrompts.innerHTML = "";
    roleMeta.prompts.forEach((promptText) => {
      const chip = document.createElement("button");
      chip.type = "button";
      chip.className = "starter-chip";
      chip.textContent = promptText;
      chip.addEventListener("click", () => {
        if (state.isSending) return;
        elements.chatInput.value = promptText;
        autoResizeInput();
        updateSendButtonState();
        submitChatQuery(promptText);
      });
      elements.starterPrompts.appendChild(chip);
    });

    elements.messageList.innerHTML = "";
    if (Array.isArray(history) && history.length > 0) {
      history.forEach((entry) => {
        const isDenied =
          entry.role === "assistant" &&
          typeof entry.content === "string" &&
          entry.content.startsWith("Access denied.");
        appendMessage(entry.role, entry.content, { accessDenied: isDenied });
      });
    }
  }

  function handleSessionExpired(message = "Your session expired. Please sign in again.") {
    state.user = null;
    closeAllMenus();
    closeMobileSidebar();
    elements.messageList.innerHTML = "";
    elements.chatInput.value = "";
    autoResizeInput();
    updateSendButtonState();
    setChatError(null);
    setLoginAlert(message);
    showView("login");
  }

  async function apiRequest(url, options = {}) {
    const headers = { ...(options.headers || {}) };
    if (options.body !== undefined && !headers["Content-Type"]) {
      headers["Content-Type"] = "application/json";
    }

    const response = await fetch(url, {
      credentials: "same-origin",
      ...options,
      headers
    });

    let data = {};
    try {
      data = await response.json();
    } catch {
      data = {};
    }

    return { response, data };
  }

  async function checkExistingSession() {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 3000);

    try {
      const { response, data } = await apiRequest("/api/session", {
        method: "GET",
        signal: controller.signal
      });
      clearTimeout(timeoutId);

      if (response.ok && data.authenticated && data.user) {
        applyUserContext(data.user, data.history || []);
        showView("chat");
        return;
      }
    } catch {
      clearTimeout(timeoutId);
    }

    showView("login");
  }

  async function handleLoginSubmit(event) {
    event.preventDefault();
    if (state.isLoggingIn) return;

    setLoginAlert(null);
    setFieldError(elements.usernameError, null);
    setFieldError(elements.passwordError, null);

    const username = elements.usernameInput.value.trim();
    const password = elements.passwordInput.value;
    let hasError = false;

    if (!username) {
      setFieldError(elements.usernameError, "Please enter your username.");
      hasError = true;
    }

    if (!password) {
      setFieldError(elements.passwordError, "Please enter your password.");
      hasError = true;
    }

    if (hasError) {
      if (!username) elements.usernameInput.focus();
      else elements.passwordInput.focus();
      return;
    }

    setLoginLoading(true);

    try {
      const { response, data } = await apiRequest("/api/login", {
        method: "POST",
        body: JSON.stringify({ username, password })
      });

      if (!response.ok || !data.authenticated) {
        setLoginAlert(data.error || "Unable to sign in. Check your credentials.");
        return;
      }

      elements.loginForm.reset();
      elements.passwordInput.type = "password";
      elements.eyeIcon.src = "/assets/icons/eye.svg";
      elements.togglePasswordBtn.setAttribute("aria-label", "Show password");
      elements.togglePasswordBtn.setAttribute("aria-pressed", "false");

      applyUserContext(data.user, []);
      showView("chat");
    } catch {
      setLoginAlert("Unable to reach the server. Confirm server.py is running.");
    } finally {
      setLoginLoading(false);
    }
  }

  async function submitChatQuery(rawQuery) {
    const query = rawQuery.trim();
    if (!query || state.isSending) return;

    setChatError(null);
    state.isSending = true;
    elements.chatInput.value = "";
    autoResizeInput();
    updateSendButtonState();

    appendMessage("user", query);
    elements.typingIndicator.classList.remove("hidden");
    scrollToBottom();

    try {
      const { response, data } = await apiRequest("/api/chat", {
        method: "POST",
        body: JSON.stringify({ query })
      });

      if (response.status === 401) {
        handleSessionExpired(data.error);
        return;
      }

      if (!response.ok) {
        setChatError(data.error || "Failed to generate a response.");
        return;
      }

      appendMessage("assistant", data.answer || "No response returned.", {
        accessDenied: Boolean(data.access_denied)
      });
    } catch {
      setChatError("Connection error while contacting the backend server.");
    } finally {
      state.isSending = false;
      elements.typingIndicator.classList.add("hidden");
      updateSendButtonState();
      elements.chatInput.focus();
    }
  }

  async function handleNewChat() {
    if (state.isSending || state.isResetting) return;

    closeMobileSidebar();
    setChatError(null);
    state.isResetting = true;
    if (elements.newChatBtn) {
      elements.newChatBtn.disabled = true;
    }

    try {
      const { response, data } = await apiRequest("/api/new-chat", { method: "POST" });

      if (response.status === 401) {
        handleSessionExpired(data.error);
        return;
      }

      if (!response.ok) {
        setChatError(data.error || `Unable to start a new chat (HTTP ${response.status}).`);
        return;
      }

      elements.messageList.innerHTML = "";
      elements.chatInput.value = "";
      autoResizeInput();
      updateSendButtonState();
      elements.chatScrollArea.scrollTop = 0;
      showTransientStatus("New chat started — memory cleared");
      elements.chatInput.focus();
    } catch {
      setChatError("Unable to reach the server to reset conversation memory.");
    } finally {
      state.isResetting = false;
      if (elements.newChatBtn) {
        elements.newChatBtn.disabled = false;
      }
    }
  }

  async function handleLogout() {
    closeAllMenus();
    closeMobileSidebar();

    try {
      await apiRequest("/api/logout", { method: "POST" });
    } catch {
      // Clear local state regardless of network result
    }

    state.user = null;
    elements.messageList.innerHTML = "";
    elements.chatInput.value = "";
    autoResizeInput();
    updateSendButtonState();
    setChatError(null);
    setLoginAlert(null);
    showView("login");
  }

  function bindEvents() {
    elements.loginPaletteBtn?.addEventListener("click", (event) => {
      event.stopPropagation();
      toggleMenu(elements.loginPaletteMenu, elements.loginPaletteBtn);
    });

    elements.headerPaletteBtn?.addEventListener("click", (event) => {
      event.stopPropagation();
      toggleMenu(elements.headerPaletteMenu, elements.headerPaletteBtn);
    });

    elements.loginModeToggle?.addEventListener("click", toggleMode);
    elements.headerModeToggle?.addEventListener("click", toggleMode);

    elements.loginForm?.addEventListener("submit", handleLoginSubmit);

    elements.togglePasswordBtn?.addEventListener("click", () => {
      const isPassword = elements.passwordInput.type === "password";
      elements.passwordInput.type = isPassword ? "text" : "password";
      elements.eyeIcon.src = isPassword ? "/assets/icons/eye-off.svg" : "/assets/icons/eye.svg";
      elements.togglePasswordBtn.setAttribute(
        "aria-label",
        isPassword ? "Hide password" : "Show password"
      );
      elements.togglePasswordBtn.setAttribute("aria-pressed", String(isPassword));
    });

    elements.sidebarToggleBtn?.addEventListener("click", toggleSidebar);
    elements.sidebarCloseBtn?.addEventListener("click", closeMobileSidebar);
    elements.sidebarBackdrop?.addEventListener("click", closeMobileSidebar);

    elements.newChatBtn?.addEventListener("click", handleNewChat);
    elements.sidebarLogoutBtn?.addEventListener("click", handleLogout);
    elements.dropdownLogoutBtn?.addEventListener("click", handleLogout);

    elements.accountMenuBtn?.addEventListener("click", (event) => {
      event.stopPropagation();
      toggleMenu(elements.accountDropdown, elements.accountMenuBtn);
    });

    document.addEventListener("click", (event) => {
      const target = event.target;
      if (!(target instanceof Element)) return;
      if (
        !target.closest(".theme-picker-wrapper") &&
        !target.closest(".account-menu-wrapper")
      ) {
        closeAllMenus();
      }
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") {
        closeAllMenus();
        closeMobileSidebar();
      }
    });

    elements.chatInput?.addEventListener("input", () => {
      autoResizeInput();
      updateSendButtonState();
    });

    elements.chatInput?.addEventListener("keydown", (event) => {
      if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
        event.preventDefault();
        submitChatQuery(elements.chatInput.value);
      }
    });

    elements.chatForm?.addEventListener("submit", (event) => {
      event.preventDefault();
      submitChatQuery(elements.chatInput.value);
    });

    elements.chatErrorDismiss?.addEventListener("click", () => {
      setChatError(null);
    });
  }

  function init() {
    state.isLiteMode = detectDevicePerformance();
    collectElements();
    initTheme();
    try {
      bindEvents();
      checkExistingSession();
    } catch (error) {
      console.error("Frontend initialization error:", error);
      showView("login");
      setLoginAlert("UI script encountered an error. Check browser console (F12).");
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();