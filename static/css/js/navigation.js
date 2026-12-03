const menuToggle = document.querySelector(".mobile-menu-toggle");

if (menuToggle) {
  menuToggle.hidden = false;
  const navigation = document.querySelector("#site-navigation");
  const setExpanded = (expanded) => {
    menuToggle.setAttribute("aria-expanded", String(expanded));
    menuToggle.setAttribute("aria-label", expanded ? "Cerrar menú de navegación" : "Abrir menú de navegación");
    menuToggle.textContent = expanded ? "Cerrar menú" : "Menú";
  };

  menuToggle.addEventListener("click", () => {
    const isExpanded = menuToggle.getAttribute("aria-expanded") === "true";
    setExpanded(!isExpanded);
  });

  navigation?.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => setExpanded(false));
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && menuToggle.getAttribute("aria-expanded") === "true") {
      setExpanded(false);
      menuToggle.focus();
    }
  });
}
