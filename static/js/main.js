// ─── Theme Management ──────────────────────────────────────────────────────────
function toggleTheme() {
    const html = document.documentElement;
    const isDark = html.getAttribute("data-theme") === "dark";
    html.setAttribute("data-theme", isDark ? "light" : "dark");
    document.getElementById("theme-icon").className = isDark ? "fas fa-moon" : "fas fa-sun";
    localStorage.setItem("theme", isDark ? "light" : "dark");
}

function loadTheme() {
    const saved = localStorage.getItem("theme") || "light";
    document.documentElement.setAttribute("data-theme", saved);
    const icon = document.getElementById("theme-icon");
    if (icon) icon.className = saved === "dark" ? "fas fa-sun" : "fas fa-moon";
}

// ─── Sidebar Toggle ────────────────────────────────────────────────────────────
function toggleSidebar() {
    document.getElementById("sidebar").classList.toggle("open");
}

// Close sidebar on outside click (mobile)
document.addEventListener("click", (e) => {
    const sidebar = document.getElementById("sidebar");
    const toggle = document.querySelector(".menu-toggle");
    if (sidebar && !sidebar.contains(e.target) && toggle && !toggle.contains(e.target)) {
        sidebar.classList.remove("open");
    }
});

// ─── Modal Management ──────────────────────────────────────────────────────────
function openModal(id) {
    const modal = document.getElementById(id);
    if (modal) {
        modal.classList.add("open");
        document.body.style.overflow = "hidden";
    }
}

function closeModal(id) {
    const modal = document.getElementById(id);
    if (modal) {
        modal.classList.remove("open");
        document.body.style.overflow = "";
    }
}

// Close modal on overlay click
document.addEventListener("click", (e) => {
    if (e.target.classList.contains("modal-overlay")) {
        e.target.classList.remove("open");
        document.body.style.overflow = "";
    }
});

// Close modal on Escape key
document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
        document.querySelectorAll(".modal-overlay.open").forEach(m => {
            m.classList.remove("open");
            document.body.style.overflow = "";
        });
    }
});

// ─── Delete Confirmation ───────────────────────────────────────────────────────
function confirmDelete(name) {
    return confirm(`Are you sure you want to delete "${name}"?\nThis action cannot be undone.`);
}

// ─── Toast Notifications ───────────────────────────────────────────────────────
function showToast(message, type = "success") {
    const existing = document.querySelector(".toast");
    if (existing) existing.remove();

    const toast = document.createElement("div");
    toast.className = `toast ${type}`;
    toast.innerHTML = `<i class="fas fa-${type === "success" ? "check-circle" : "exclamation-circle"}"></i> ${message}`;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 3500);
}

// ─── Form Validation ───────────────────────────────────────────────────────────
function validateMedicineForm(form) {
    const name = form.querySelector("[name='name']").value.trim();
    const qty = parseInt(form.querySelector("[name='quantity']").value);
    const price = parseFloat(form.querySelector("[name='price']").value);
    const expiry = form.querySelector("[name='expiry_date']").value;

    if (!name) { showToast("Medicine name is required.", "error"); return false; }
    if (isNaN(qty) || qty < 0) { showToast("Quantity must be 0 or more.", "error"); return false; }
    if (isNaN(price) || price <= 0) { showToast("Price must be greater than 0.", "error"); return false; }
    if (!expiry) { showToast("Expiry date is required.", "error"); return false; }
    return true;
}

// ─── Auto-dismiss flash messages ───────────────────────────────────────────────
function autoDismissAlerts() {
    document.querySelectorAll(".flash-container .alert").forEach(alert => {
        setTimeout(() => {
            alert.style.transition = "opacity 0.5s";
            alert.style.opacity = "0";
            setTimeout(() => alert.remove(), 500);
        }, 4000);
    });
}

// ─── Init ──────────────────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
    loadTheme();
    autoDismissAlerts();
});
