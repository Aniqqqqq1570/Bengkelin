/* ==========================================================================
   Bengkelin — Form Validation, Password UX, Upload Preview & Cost Calculator
   ========================================================================== */

(function (window, document) {
  "use strict";

  function initBootstrapValidation() {
    const forms = document.querySelectorAll("form.needs-validation");
    forms.forEach((form) => {
      form.addEventListener("submit", (event) => {
        if (!form.checkValidity()) {
          event.preventDefault();
          event.stopPropagation();
          form.classList.add("was-validated");

          const firstInvalid = form.querySelector(":invalid");
          if (firstInvalid && typeof firstInvalid.focus === "function") {
            firstInvalid.scrollIntoView({ behavior: "smooth", block: "center" });
            firstInvalid.focus();
          }
          return;
        }
        form.classList.add("was-validated");
      });
    });
  }

  function initPasswordToggles() {
    document.addEventListener("click", (event) => {
      const btn = event.target.closest("[data-toggle-password]");
      if (!btn) return;

      const targetSelector = btn.getAttribute("data-toggle-password");
      const input = targetSelector
        ? document.querySelector(targetSelector)
        : btn.parentElement?.querySelector("input");

      if (!input) return;

      const isPassword = input.type === "password";
      input.type = isPassword ? "text" : "password";

      const icon = btn.querySelector("i");
      if (icon) {
        icon.classList.toggle("bi-eye", !isPassword);
        icon.classList.toggle("bi-eye-slash", isPassword);
      }
      btn.setAttribute("aria-label", isPassword ? "Sembunyikan kata sandi" : "Tampilkan kata sandi");
    });
  }

  function initPasswordStrength() {
    const inputs = document.querySelectorAll("[data-password-strength]");
    inputs.forEach((input) => {
      const targetSelector = input.getAttribute("data-password-strength");
      const container = document.querySelector(targetSelector);
      if (!container) return;

      const fill = container.querySelector(".bk-password-strength-fill");
      const label = container.querySelector(".bk-password-strength-label");

      input.addEventListener("input", () => {
        const val = input.value || "";
        let score = 0;
        if (val.length >= 6) score += 1;
        if (val.length >= 10) score += 1;
        if (/[A-Z]/.test(val) && /[a-z]/.test(val)) score += 1;
        if (/\d/.test(val)) score += 1;
        if (/[^A-Za-z0-9]/.test(val)) score += 1;

        const levels = [
          { width: "0%", color: "#e2e8f0", text: "Masukkan kata sandi" },
          { width: "25%", color: "#ef4444", text: "Lemah" },
          { width: "50%", color: "#f59e0b", text: "Cukup" },
          { width: "75%", color: "#06b6d4", text: "Baik" },
          { width: "100%", color: "#10b981", text: "Kuat" }
        ];

        const idx = val.length === 0 ? 0 : Math.min(Math.max(score, 1), 4);
        if (fill) {
          fill.style.width = levels[idx].width;
          fill.style.backgroundColor = levels[idx].color;
        }
        if (label) {
          label.textContent = `Kekuatan kata sandi: ${levels[idx].text}`;
        }
      });
    });

    const matchInputs = document.querySelectorAll("[data-match-password]");
    matchInputs.forEach((confirmInput) => {
      const sourceSelector = confirmInput.getAttribute("data-match-password");
      const sourceInput = document.querySelector(sourceSelector);
      if (!sourceInput) return;

      const validateMatch = () => {
        if (!confirmInput.value) {
          confirmInput.setCustomValidity("");
          return;
        }
        if (confirmInput.value !== sourceInput.value) {
          confirmInput.setCustomValidity("Konfirmasi kata sandi tidak cocok.");
        } else {
          confirmInput.setCustomValidity("");
        }
      };

      confirmInput.addEventListener("input", validateMatch);
      sourceInput.addEventListener("input", validateMatch);
    });
  }

  function initImagePreview() {
    const fileInputs = document.querySelectorAll('input[type="file"][data-preview]');
    fileInputs.forEach((input) => {
      const previewSelector = input.getAttribute("data-preview");
      const previewBox = document.querySelector(previewSelector);
      if (!previewBox) return;

      const maxMb = parseFloat(input.getAttribute("data-max-size") || "2");
      const allowedTypes = ["image/jpeg", "image/png", "image/webp", "image/gif"];

      input.addEventListener("change", () => {
        const file = input.files && input.files[0];
        if (!file) return;

        if (!allowedTypes.includes(file.type)) {
          input.value = "";
          if (window.Bengkelin) {
            window.Bengkelin.showToast(
              "Format gambar tidak didukung. Gunakan JPG, PNG, atau WEBP.",
              "warning"
            );
          }
          return;
        }

        if (file.size > maxMb * 1024 * 1024) {
          input.value = "";
          if (window.Bengkelin) {
            window.Bengkelin.showToast(
              `Ukuran gambar maksimal ${maxMb} MB.`,
              "warning"
            );
          }
          return;
        }

        const reader = new FileReader();
        reader.onload = (e) => {
          previewBox.innerHTML = "";
          const img = document.createElement("img");
          img.src = String(e.target?.result || "");
          img.alt = "Pratinjau foto";
          previewBox.appendChild(img);
        };
        reader.readAsDataURL(file);
      });
    });
  }

  function initInputFormatters() {
    // Format nomor polisi otomatis huruf kapital & spasi rapi
    document.querySelectorAll("[data-plate-input]").forEach((input) => {
      input.addEventListener("input", () => {
        input.value = input.value.toUpperCase().replace(/[^A-Z0-9\s-]/g, "");
      });
    });

    // Sanitize nomor telepon (angka, +, spasi, tanda hubung)
    document.querySelectorAll("[data-phone-input]").forEach((input) => {
      input.addEventListener("input", () => {
        input.value = input.value.replace(/[^0-9+\-\s]/g, "");
      });
    });

    // Format nominal Rupiah pada input harga/pembayaran
    document.querySelectorAll("[data-currency-input]").forEach((input) => {
      input.addEventListener("input", () => {
        const raw = input.value.replace(/[^\d]/g, "");
        input.value = raw ? parseInt(raw, 10).toLocaleString("id-ID") : "";
      });
    });
  }

  function initSubmitLoadingState() {
    document.addEventListener("submit", (event) => {
      const form = event.target;
      if (!(form instanceof HTMLFormElement)) return;
      if (form.hasAttribute("data-no-loading")) return;
      if (form.classList.contains("needs-validation") && !form.checkValidity()) return;
      if (form.hasAttribute("data-confirm") && form.dataset.confirmed !== "true") return;

      const submitBtn = form.querySelector('button[type="submit"]:not([data-no-loading])');
      if (!submitBtn || submitBtn.disabled) return;

      const loadingText = submitBtn.getAttribute("data-loading-text") || "Memproses...";
      submitBtn.dataset.originalHtml = submitBtn.innerHTML;
      submitBtn.disabled = true;
      submitBtn.innerHTML = `<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>${loadingText}`;
    });
  }

  function initCostCalculator() {
    const containers = document.querySelectorAll("[data-calc-container]");
    containers.forEach((container) => {
      const recalc = () => {
        let total = 0;

        container.querySelectorAll("[data-calc-row]").forEach((row) => {
          const qtyEl = row.querySelector("[data-calc-qty]");
          const priceEl = row.querySelector("[data-calc-price]");
          const subtotalEl = row.querySelector("[data-calc-subtotal]");

          const qty = parseFloat(qtyEl ? qtyEl.value : "1") || 0;
          const price = window.Bengkelin
            ? window.Bengkelin.parseRupiah(priceEl ? priceEl.value || priceEl.textContent : 0)
            : 0;
          const subtotal = Math.max(0, qty * price);
          total += subtotal;

          if (subtotalEl) {
            subtotalEl.textContent = window.Bengkelin
              ? window.Bengkelin.formatRupiah(subtotal)
              : String(subtotal);
          }
        });

        const totalEl = container.querySelector("[data-calc-total]");
        if (totalEl) {
          totalEl.textContent = window.Bengkelin
            ? window.Bengkelin.formatRupiah(total)
            : String(total);
          totalEl.setAttribute("data-total-raw", String(total));
        }

        const paidInput = container.querySelector("[data-calc-paid]");
        const changeEl = container.querySelector("[data-calc-change]");
        if (paidInput && changeEl) {
          const paid = window.Bengkelin ? window.Bengkelin.parseRupiah(paidInput.value) : 0;
          const change = Math.max(0, paid - total);
          changeEl.textContent = window.Bengkelin
            ? window.Bengkelin.formatRupiah(change)
            : String(change);
        }
      };

      container.addEventListener("input", recalc);
      container.addEventListener("change", recalc);
      recalc();
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    initBootstrapValidation();
    initPasswordToggles();
    initPasswordStrength();
    initImagePreview();
    initInputFormatters();
    initSubmitLoadingState();
    initCostCalculator();
  });
})(window, document);
