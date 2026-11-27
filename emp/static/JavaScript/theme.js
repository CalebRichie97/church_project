// Light/dark theme switcher. Preference is saved in localStorage.
(() => {
  const root = document.documentElement;
  const button = document.getElementById("themeToggle");
  if (!button) return;

  const savedTheme = localStorage.getItem("acj-theme");
  const preferredTheme = window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  const initialTheme = savedTheme || preferredTheme;

  function applyTheme(theme) {
    root.dataset.theme = theme;
    const icon = button.querySelector(".theme-icon");
    const darkMode = theme === "dark";
    if (icon) icon.textContent = darkMode ? "☀" : "☾";
    button.setAttribute("aria-label", darkMode ? "Switch to light mode" : "Switch to dark mode");
    document.querySelector('meta[name="theme-color"]')?.setAttribute("content", darkMode ? "#111c30" : "#101b32");
  }

  applyTheme(initialTheme);
  button.addEventListener("click", () => {
    const nextTheme = root.dataset.theme === "dark" ? "light" : "dark";
    localStorage.setItem("acj-theme", nextTheme);
    applyTheme(nextTheme);
  });
})();
