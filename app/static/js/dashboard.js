/* ==========================================================================
   Bengkelin — Dashboard Interactions, Sidebar State, Table Search & Charts
   ========================================================================== */

(function (window, document) {
  "use strict";

  const STORAGE_KEY = "bk_sidebar_collapsed";
  const MOBILE_BREAKPOINT = 992;

  function initSidebar() {
    const wrapper = document.getElementById("bkAppWrapper");
    const sidebar = document.getElementById("bkSidebar");
    const toggleBtn = document.getElementById("bkSidebarToggle");
    const closeBtn = document.getElementById("bkSidebarClose");
    const backdrop = document.getElementById("bkSidebarBackdrop");

    if (!wrapper || !sidebar) return;

    const isDesktop = () => window.innerWidth >= MOBILE_BREAKPOINT;

    // Restore desktop collapsed preference
    try {
      if (isDesktop() && window.localStorage.getItem(STORAGE_KEY) === "1") {
        wrapper.classList.add("sidebar-collapsed");
      }
    } catch (_) {
      // Ignore storage errors in restricted environments
    }

    const openMobileSidebar = () => {
      sidebar.classList.add("mobile-open");
      if (backdrop) backdrop.classList.add("show");
      document.body.style.overflow = "hidden";
    };

    const closeMobileSidebar = () => {
      sidebar.classList.remove("mobile-open");
      if (backdrop) backdrop.classList.remove("show");
      document.body.style.overflow = "";
    };

    if (toggleBtn) {
      toggleBtn.addEventListener("click", () => {
        if (isDesktop()) {
          const collapsed = wrapper.classList.toggle("sidebar-collapsed");
          try {
            window.localStorage.setItem(STORAGE_KEY, collapsed ? "1" : "0");
          } catch (_) {}
        } else if (sidebar.classList.contains("mobile-open")) {
          closeMobileSidebar();
        } else {
          openMobileSidebar();
        }
      });
    }

    if (closeBtn) {
      closeBtn.addEventListener("click", closeMobileSidebar);
    }

    if (backdrop) {
      backdrop.addEventListener("click", closeMobileSidebar);
    }

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && sidebar.classList.contains("mobile-open")) {
        closeMobileSidebar();
      }
    });

    window.addEventListener("resize", () => {
      if (isDesktop()) {
        closeMobileSidebar();
      }
    });
  }

  function highlightActiveSidebarLink() {
    const sidebar = document.getElementById("bkSidebar");
    if (!sidebar) return;

    const links = Array.from(sidebar.querySelectorAll(".bk-sidebar-link[href]"));
    if (links.some((link) => link.classList.contains("active"))) return;

    const currentPath = window.location.pathname.replace(/\/+$/, "") || "/";
    let bestMatch = null;

    links.forEach((link) => {
      const href = link.getAttribute("href");
      if (!href || href === "#" || href.startsWith("javascript:")) return;
      const linkPath = href.split("?")[0].replace(/\/+$/, "") || "/";
      if (currentPath === linkPath) {
        bestMatch = link;
      } else if (
        linkPath !== "/" &&
        currentPath.startsWith(`${linkPath}/`) &&
        (!bestMatch || linkPath.length > (bestMatch.getAttribute("href") || "").length)
      ) {
        bestMatch = link;
      }
    });

    if (bestMatch) {
      bestMatch.classList.add("active");
    }
  }

  function initTopbarDate() {
    const dateEl = document.getElementById("bkTopbarDate");
    if (!dateEl) return;

    try {
      const formatted = new Intl.DateTimeFormat("id-ID", {
        weekday: "long",
        day: "numeric",
        month: "short",
        year: "numeric"
      }).format(new Date());
      dateEl.textContent = formatted;
    } catch (_) {
      dateEl.textContent = new Date().toLocaleDateString();
    }
  }

  function initTableFiltering() {
    const searchInputs = document.querySelectorAll("[data-table-search]");
    const filterControls = document.querySelectorAll("[data-table-filter]");

    const applyFilters = (tableSelector) => {
      const table = document.querySelector(tableSelector);
      if (!table) return;

      const tbody = table.querySelector("tbody");
      if (!tbody) return;

      const rows = Array.from(tbody.querySelectorAll("tr:not([data-empty-row])"));
      const emptyRow = tbody.querySelector("tr[data-empty-row]");

      const activeSearch = document.querySelector(`[data-table-search="${tableSelector}"]`);
      const query = (activeSearch ? activeSearch.value : "").trim().toLowerCase();

      const activeFilters = Array.from(
        document.querySelectorAll(`[data-table-filter="${tableSelector}"]`)
      )
        .map((el) => {
          if (el.tagName === "SELECT") {
            return {
              column: el.getAttribute("data-filter-column") || "all",
              value: el.value.trim().toLowerCase()
            };
          }
          if (el.classList.contains("active")) {
            return {
              column: el.getAttribute("data-filter-column") || "all",
              value: (el.getAttribute("data-filter-value") || "").trim().toLowerCase()
            };
          }
          return null;
        })
        .filter((f) => f && f.value !== "" && f.value !== "all");

      let visibleCount = 0;

      rows.forEach((row) => {
        const rowText = (row.textContent || "").toLowerCase();
        let matchesQuery = !query || rowText.includes(query);

        const matchesFilters = activeFilters.every((filter) => {
          if (filter.column === "all") {
            return rowText.includes(filter.value);
          }
          const colIdx = parseInt(filter.column, 10);
          if (!Number.isNaN(colIdx) && row.children[colIdx]) {
            return (row.children[colIdx].textContent || "").toLowerCase().includes(filter.value);
          }
          const attrVal = (row.getAttribute(`data-${filter.column}`) || "").toLowerCase();
          return attrVal.includes(filter.value);
        });

        const visible = matchesQuery && matchesFilters;
        row.style.display = visible ? "" : "none";
        if (visible) visibleCount += 1;
      });

      if (emptyRow) {
        emptyRow.style.display = visibleCount === 0 ? "" : "none";
      }
    };

    searchInputs.forEach((input) => {
      const selector = input.getAttribute("data-table-search");
      input.addEventListener("input", () => applyFilters(selector));
    });

    filterControls.forEach((control) => {
      const selector = control.getAttribute("data-table-filter");
      if (control.tagName === "SELECT") {
        control.addEventListener("change", () => applyFilters(selector));
      } else {
        control.addEventListener("click", (event) => {
          event.preventDefault();
          document
            .querySelectorAll(`[data-table-filter="${selector}"]`)
            .forEach((btn) => btn.classList.remove("active"));
          control.classList.add("active");
          applyFilters(selector);
        });
      }
    });
  }

  function initCountUp() {
    const counters = document.querySelectorAll("[data-count-up]");
    if (!counters.length) return;

    const reducedMotion =
      window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    counters.forEach((el) => {
      const target = parseInt(el.getAttribute("data-count-up"), 10);
      if (Number.isNaN(target)) return;

      const isRupiah = el.hasAttribute("data-count-rupiah");
      const formatValue = (num) =>
        isRupiah && window.Bengkelin
          ? window.Bengkelin.formatRupiah(num)
          : num.toLocaleString("id-ID");

      if (reducedMotion || target <= 0) {
        el.textContent = formatValue(target);
        return;
      }

      const duration = 650;
      const startTime = performance.now();

      const step = (now) => {
        const progress = Math.min((now - startTime) / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3);
        const current = Math.round(target * eased);
        el.textContent = formatValue(current);
        if (progress < 1) {
          window.requestAnimationFrame(step);
        }
      };

      window.requestAnimationFrame(step);
    });
  }

  window.BengkelinDashboard = {
    /**
     * Wrapper aman untuk merender Chart.js apabila library tersedia di halaman
     */
    renderChart(canvasId, config) {
      if (typeof window.Chart === "undefined") return null;
      const canvas = document.getElementById(canvasId);
      if (!canvas) return null;
      const ctx = canvas.getContext("2d");
      if (!ctx) return null;
      return new window.Chart(ctx, config);
    }
  };

  document.addEventListener("DOMContentLoaded", () => {
    initSidebar();
    highlightActiveSidebarLink();
    initTopbarDate();
    initTableFiltering();
    initCountUp();
  });
})(window, document);
