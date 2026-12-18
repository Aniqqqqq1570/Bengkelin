/* ==========================================================================
   Bengkelin — Global JavaScript Utilities & Shared Interactions
   ========================================================================== */

(function (window, document) {
  "use strict";

  const Bengkelin = {
    /**
     * Format angka menjadi mata uang Rupiah (contoh: Rp 150.000)
     */
    formatRupiah(value, withPrefix = true) {
      const numeric = Number(String(value ?? 0).replace(/[^\d.-]/g, "")) || 0;
      const formatted = Math.round(numeric).toLocaleString("id-ID");
      return withPrefix ? `Rp ${formatted}` : formatted;
    },

    /**
     * Ubah string format Rupiah menjadi angka integer/float
     */
    parseRupiah(value) {
      if (typeof value === "number") return Number.isFinite(value) ? value : 0;
      const cleaned = String(value ?? "").replace(/[^\d-]/g, "");
      const parsed = parseInt(cleaned, 10);
      return Number.isNaN(parsed) ? 0 : parsed;
    },

    /**
     * Tampilkan notifikasi toast ringan di pojok kanan atas
     */
    showToast(message, type = "info") {
      if (!message) return;

      let container = document.getElementById("bkToastContainer");
      if (!container) {
        container = document.createElement("div");
        container.id = "bkToastContainer";
        container.className = "toast-container position-fixed top-0 end-0 p-3";
        container.style.zIndex = "1085";
        document.body.appendChild(container);
      }

      const typeMap = {
        success: { bg: "text-bg-success", icon: "bi-check-circle-fill" },
        danger: { bg: "text-bg-danger", icon: "bi-exclamation-octagon-fill" },
        error: { bg: "text-bg-danger", icon: "bi-exclamation-octagon-fill" },
        warning: { bg: "text-bg-warning", icon: "bi-exclamation-triangle-fill" },
        info: { bg: "text-bg-primary", icon: "bi-info-circle-fill" }
      };
      const cfg = typeMap[type] || typeMap.info;

      const toastEl = document.createElement("div");
      toastEl.className = `toast align-items-center ${cfg.bg} border-0 shadow`;
      toastEl.setAttribute("role", "alert");
      toastEl.setAttribute("aria-live", "assertive");
      toastEl.setAttribute("aria-atomic", "true");

      const wrapper = document.createElement("div");
      wrapper.className = "d-flex";

      const body = document.createElement("div");
      body.className = "toast-body d-flex align-items-center gap-2";

      const iconEl = document.createElement("i");
      iconEl.className = `bi ${cfg.icon}`;

      const textEl = document.createElement("span");
      textEl.textContent = message;

      body.appendChild(iconEl);
      body.appendChild(textEl);

      const closeBtn = document.createElement("button");
      closeBtn.type = "button";
      closeBtn.className = "btn-close btn-close-white me-2 m-auto";
      closeBtn.setAttribute("data-bs-dismiss", "toast");
      closeBtn.setAttribute("aria-label", "Tutup");

      wrapper.appendChild(body);
      wrapper.appendChild(closeBtn);
      toastEl.appendChild(wrapper);
      container.appendChild(toastEl);

      if (window.bootstrap && window.bootstrap.Toast) {
        const toast = new window.bootstrap.Toast(toastEl, { delay: 4000 });
        toastEl.addEventListener("hidden.bs.toast", () => toastEl.remove());
        toast.show();
      } else {
        setTimeout(() => toastEl.remove(), 4000);
      }
    },

    /**
     * Cetak halaman atau area tertentu
     */
    printSection(selector) {
      if (!selector) {
        window.print();
        return;
      }
      const target = document.querySelector(selector);
      if (!target) {
        window.print();
        return;
      }
      window.print();
    }
  };

  window.Bengkelin = Bengkelin;

  function initBootstrapOverlays() {
    if (!window.bootstrap) return;

    document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach((el) => {
      new window.bootstrap.Tooltip(el);
    });

    document.querySelectorAll('[data-bs-toggle="popover"]').forEach((el) => {
      new window.bootstrap.Popover(el);
    });
  }

  function initAutoDismissAlerts() {
    const alerts = document.querySelectorAll("[data-auto-dismiss]");
    alerts.forEach((alertEl) => {
      const delay = parseInt(alertEl.getAttribute("data-auto-dismiss"), 10) || 5000;
      let timerId = null;

      const scheduleClose = () => {
        timerId = window.setTimeout(() => {
          if (window.bootstrap && window.bootstrap.Alert) {
            const bsAlert = window.bootstrap.Alert.getOrCreateInstance(alertEl);
            bsAlert.close();
          } else {
            alertEl.remove();
          }
        }, delay);
      };

      alertEl.addEventListener("mouseenter", () => {
        if (timerId) clearTimeout(timerId);
      });
      alertEl.addEventListener("mouseleave", scheduleClose);

      scheduleClose();
    });
  }

  function initConfirmModal() {
    const modalEl = document.getElementById("bkConfirmModal");
    if (!modalEl || !window.bootstrap) return;

    const modalInstance = window.bootstrap.Modal.getOrCreateInstance(modalEl);
    const titleEl = modalEl.querySelector("[data-confirm-title]");
    const messageEl = modalEl.querySelector("[data-confirm-message]");
    const okBtn = modalEl.querySelector("[data-confirm-ok]");

    let pendingAction = null;

    document.addEventListener("click", (event) => {
      const trigger = event.target.closest("[data-confirm]");
      if (!trigger || trigger.tagName === "FORM") return;

      event.preventDefault();

      const customTitle = trigger.getAttribute("data-confirm-title") || "Konfirmasi Tindakan";
      const customMessage =
        trigger.getAttribute("data-confirm") || "Apakah Anda yakin ingin melanjutkan tindakan ini?";
      const okLabel = trigger.getAttribute("data-confirm-label") || "Ya, Lanjutkan";
      const okVariant = trigger.getAttribute("data-confirm-variant") || "btn-danger";

      if (titleEl) titleEl.textContent = customTitle;
      if (messageEl) messageEl.textContent = customMessage;
      if (okBtn) {
        okBtn.textContent = okLabel;
        okBtn.className = `btn ${okVariant}`;
      }

      pendingAction = () => {
        if (trigger.tagName === "A" && trigger.href) {
          window.location.href = trigger.href;
          return;
        }
        const form = trigger.closest("form");
        if (form) {
          form.dataset.confirmed = "true";
          if (typeof form.requestSubmit === "function") {
            form.requestSubmit();
          } else {
            form.submit();
          }
        }
      };

      modalInstance.show();
    });

    document.addEventListener("submit", (event) => {
      const form = event.target;
      if (!(form instanceof HTMLFormElement)) return;
      if (!form.hasAttribute("data-confirm") || form.dataset.confirmed === "true") return;

      event.preventDefault();

      const customTitle = form.getAttribute("data-confirm-title") || "Konfirmasi Tindakan";
      const customMessage =
        form.getAttribute("data-confirm") || "Apakah Anda yakin ingin mengirim data ini?";
      const okLabel = form.getAttribute("data-confirm-label") || "Ya, Lanjutkan";
      const okVariant = form.getAttribute("data-confirm-variant") || "btn-danger";

      if (titleEl) titleEl.textContent = customTitle;
      if (messageEl) messageEl.textContent = customMessage;
      if (okBtn) {
        okBtn.textContent = okLabel;
        okBtn.className = `btn ${okVariant}`;
      }

      pendingAction = () => {
        form.dataset.confirmed = "true";
        form.submit();
      };

      modalInstance.show();
    });

    if (okBtn) {
      okBtn.addEventListener("click", () => {
        modalInstance.hide();
        if (typeof pendingAction === "function") {
          const action = pendingAction;
          pendingAction = null;
          action();
        }
      });
    }

    modalEl.addEventListener("hidden.bs.modal", () => {
      pendingAction = null;
    });
  }

  function initScrollBehaviors() {
    const publicNavbar = document.querySelector(".bk-navbar-public");
    const backToTopBtn = document.getElementById("bkBackToTop");

    const onScroll = () => {
      const y = window.scrollY || window.pageYOffset;
      if (publicNavbar) {
        publicNavbar.classList.toggle("is-scrolled", y > 24);
      }
      if (backToTopBtn) {
        backToTopBtn.classList.toggle("show", y > 280);
      }
    };

    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();

    if (backToTopBtn) {
      backToTopBtn.addEventListener("click", () => {
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    initBootstrapOverlays();
    initAutoDismissAlerts();
    initConfirmModal();
    initScrollBehaviors();
  });
})(window, document);
