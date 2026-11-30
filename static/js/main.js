document.addEventListener("DOMContentLoaded", () => {
    const appLayout = document.getElementById("appLayout");
    const sidebar = document.getElementById("sidebar");
    const collapseBtn = document.getElementById("collapseSidebarBtn");
    const mobileMenuBtn = document.getElementById("mobileMenuBtn");

    // 1. Restore Sidebar Collapsed State from localStorage
    if (localStorage.getItem("sidebarCollapsed") === "true") {
        appLayout.classList.add("sidebar-collapsed");
    }

    // Toggle Sidebar Collapse (Desktop)
    if (collapseBtn) {
        collapseBtn.addEventListener("click", () => {
            appLayout.classList.toggle("sidebar-collapsed");
            const isCollapsed = appLayout.classList.contains("sidebar-collapsed");
            localStorage.setItem("sidebarCollapsed", isCollapsed);
        });
    }

    // Toggle Sidebar Drawer (Mobile)
    if (mobileMenuBtn && sidebar) {
        mobileMenuBtn.addEventListener("click", () => {
            sidebar.classList.toggle("mobile-open");
        });

        document.addEventListener("click", (e) => {
            if (
                sidebar.classList.contains("mobile-open") &&
                !sidebar.contains(e.target) &&
                !mobileMenuBtn.contains(e.target)
            ) {
                sidebar.classList.remove("mobile-open");
            }
        });
    }

    // 2. Flash Messages: Close Button & Auto-dismiss after 5s
    const flashMessages = document.querySelectorAll(".flash-message");
    flashMessages.forEach((msg) => {
        const closeBtn = msg.querySelector(".flash-close");
        const dismiss = () => {
            msg.style.opacity = "0";
            msg.style.transform = "translateY(-6px)";
            setTimeout(() => msg.remove(), 300);
        };

        if (closeBtn) {
            closeBtn.addEventListener("click", dismiss);
        }
        setTimeout(dismiss, 5000);
    });

    // 3. Global Search: Live Filter for any .data-table on the current page
    const globalSearch = document.getElementById("globalSearch");
    if (globalSearch) {
        globalSearch.addEventListener("input", (e) => {
            const term = e.target.value.toLowerCase().trim();
            const rows = document.querySelectorAll(".data-table tbody tr");

            rows.forEach((row) => {
                const text = row.textContent.toLowerCase();
                row.style.display = text.includes(term) ? "" : "none";
            });
        });
    }
});