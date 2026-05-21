document.addEventListener("DOMContentLoaded", () => {
  const themeToggle = document.querySelector("#themeToggle");
  const savedTheme = window.localStorage.getItem("planit-theme");
  const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
  const initialTheme = savedTheme || (prefersDark ? "dark" : "light");

  const applyTheme = (theme) => {
    document.documentElement.setAttribute("data-theme", theme);

    if (!themeToggle) {
      return;
    }

    const isDark = theme === "dark";
    themeToggle.setAttribute("aria-pressed", String(isDark));
    themeToggle.setAttribute(
      "aria-label",
      isDark ? "Activer le mode clair" : "Activer le mode sombre"
    );
    themeToggle.innerHTML = isDark
      ? '<i class="bi bi-sun"></i>'
      : '<i class="bi bi-moon-stars"></i>';
  };

  applyTheme(initialTheme);

  themeToggle?.addEventListener("click", () => {
    const currentTheme = document.documentElement.getAttribute("data-theme");
    const nextTheme = currentTheme === "dark" ? "light" : "dark";
    window.localStorage.setItem("planit-theme", nextTheme);
    applyTheme(nextTheme);
  });

  const alerts = document.querySelectorAll(".alert-dismissible");
  alerts.forEach((alert) => {
    window.setTimeout(() => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      bsAlert.close();
    }, 6000);
  });
});
