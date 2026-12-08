/**
 * CreatorAI Studio - Frontend Interactions
 * Handles theme toggling, mobile sidebar drawer, copy-to-clipboard,
 * toast notifications, and duplicate-submit prevention with loading states.
 */

(function () {
  "use strict";

  // 1. Toast Notification Helper
  window.showStudioToast = function (message, type = "success") {
    const container = document.getElementById("studio-toast-container");
    if (!container) return;

    const toastEl = document.createElement("div");
    const bgClass = type === "error" ? "text-bg-danger" : type === "info" ? "text-bg-primary" : "text-bg-success";
    toastEl.className = `toast align-items-center ${bgClass} border-0 show mb-2`;
    toastEl.setAttribute("role", "status");
    toastEl.setAttribute("aria-live", "polite");

    const flex = document.createElement("div");
    flex.className = "d-flex";

    const body = document.createElement("div");
    body.className = "toast-body";
    body.textContent = message;

    const closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.className = "btn-close btn-close-white me-2 m-auto";
    closeBtn.setAttribute("aria-label", "Close notification");
    closeBtn.addEventListener("click", () => toastEl.remove());

    flex.appendChild(body);
    flex.appendChild(closeBtn);
    toastEl.appendChild(flex);
    container.appendChild(toastEl);

    setTimeout(() => {
      if (toastEl.parentNode) toastEl.remove();
    }, 4000);
  };

  // 2. Theme Toggle (System / Light / Dark via <meta name="color-scheme">)
  const metaScheme = document.querySelector('meta[name="color-scheme"]');
  const applyThemeMeta = (mode) => {
    if (!metaScheme) return;
    metaScheme.content = mode === "light" || mode === "dark" ? mode : "light dark";
    document.querySelectorAll("[data-theme-option]").forEach((btn) => {
      const active = btn.getAttribute("data-theme-option") === (mode || "system");
      btn.setAttribute("aria-pressed", active ? "true" : "false");
      btn.classList.toggle("active", active);
    });
  };

  const getStoredTheme = () => {
    try {
      return localStorage.getItem("color-scheme");
    } catch {
      return null;
    }
  };

  const setStoredTheme = (mode) => {
    try {
      if (!mode || mode === "system") {
        localStorage.removeItem("color-scheme");
      } else {
        localStorage.setItem("color-scheme", mode);
      }
    } catch {
      // Storage blocked; ignore gracefully
    }
    applyThemeMeta(mode || "system");
  };

  // Two-state quick toggle button (System <-> Opposite of current rendered scheme)
  const quickThemeBtn = document.getElementById("quick-theme-toggle");
  if (quickThemeBtn) {
    quickThemeBtn.addEventListener("click", () => {
      const systemIsDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
      const stored = getStoredTheme();
      const currentlyDark = stored ? stored === "dark" : systemIsDark;
      const target = currentlyDark ? "light" : "dark";
      const systemMatchesTarget = (target === "dark") === systemIsDark;
      setStoredTheme(systemMatchesTarget ? "system" : target);
    });
  }

  // Three-state settings buttons (System / Light / Dark)
  document.querySelectorAll("[data-theme-option]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const mode = btn.getAttribute("data-theme-option");
      setStoredTheme(mode);
      window.showStudioToast(`Theme set to ${mode === "system" ? "Follow System" : mode + " mode"}.`, "info");
    });
  });

  window.addEventListener("storage", (e) => {
    if (e.key === "color-scheme") {
      applyThemeMeta(e.newValue || "system");
    }
  });
  applyThemeMeta(getStoredTheme() || "system");

  // 3. Mobile Sidebar Drawer
  const sidebar = document.getElementById("app-sidebar");
  const backdrop = document.getElementById("sidebar-backdrop");
  const openSidebarBtn = document.getElementById("mobile-sidebar-toggle");
  const closeSidebarBtn = document.getElementById("mobile-sidebar-close");

  const toggleSidebar = (open) => {
    if (!sidebar || !backdrop) return;
    sidebar.classList.toggle("open", open);
    backdrop.classList.toggle("show", open);
  };

  if (openSidebarBtn) openSidebarBtn.addEventListener("click", () => toggleSidebar(true));
  if (closeSidebarBtn) closeSidebarBtn.addEventListener("click", () => toggleSidebar(false));
  if (backdrop) backdrop.addEventListener("click", () => toggleSidebar(false));

  // 4. Copy-to-Clipboard Buttons
  document.addEventListener("click", async (e) => {
    const btn = e.target.closest("[data-copy-target], [data-copy-text]");
    if (!btn) return;

    let textToCopy = btn.getAttribute("data-copy-text") || "";
    const targetSelector = btn.getAttribute("data-copy-target");
    if (!textToCopy && targetSelector) {
      const el = document.querySelector(targetSelector);
      if (el) {
        textToCopy = "value" in el && (el.tagName === "TEXTAREA" || el.tagName === "INPUT")
          ? el.value
          : el.innerText;
      }
    }
    if (!textToCopy) return;

    try {
      await navigator.clipboard.writeText(textToCopy.trim());
      window.showStudioToast("Copied to clipboard!", "success");
    } catch {
      window.showStudioToast("Could not copy automatically. Please select and copy manually.", "error");
    }
  });

  // 5. Prevent Duplicate Form Submissions & Show AI Loading State
  document.querySelectorAll("form[data-loading-form]").forEach((form) => {
    form.addEventListener("submit", () => {
      if (!form.checkValidity()) return;
      const submitBtn = form.querySelector('button[type="submit"]');
      if (submitBtn && !submitBtn.disabled) {
        submitBtn.disabled = true;
        const loadingText = submitBtn.getAttribute("data-loading-text") || "Generating with AI...";
        submitBtn.dataset.originalHtml = submitBtn.innerHTML;
        submitBtn.innerHTML = `<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>${loadingText}`;
      }
    });
  });

  // 6. Password Show/Hide Toggles
  document.querySelectorAll("[data-toggle-password]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const targetId = btn.getAttribute("data-toggle-password");
      const input = document.getElementById(targetId);
      if (!input) return;
      const isHidden = input.type === "password";
      input.type = isHidden ? "text" : "password";
      btn.setAttribute("aria-pressed", isHidden ? "true" : "false");
      btn.innerHTML = isHidden ? '<i class="bi bi-eye-slash"></i>' : '<i class="bi bi-eye"></i>';
    });
  });
})();
