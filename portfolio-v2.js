(() => {
  const menu = document.querySelector(".v2-menu-toggle");
  const nav = document.querySelector(".v2-nav");
  const narrow = window.matchMedia("(max-width: 700px)");

  function updateMenu(open) {
    const expanded = narrow.matches && open;
    menu.hidden = !narrow.matches;
    menu.setAttribute("aria-expanded", String(expanded));
    nav.hidden = narrow.matches && !expanded;
  }

  if (menu && nav) {
    updateMenu(false);
    narrow.addEventListener("change", () => {
      const focused = document.activeElement;
      updateMenu(narrow.matches && nav.contains(focused));
      if (!narrow.matches && focused === menu) nav.querySelector("a")?.focus();
    });
    menu.addEventListener("click", () => updateMenu(nav.hidden));
    nav.addEventListener("click", (event) => {
      const link = event.target.closest('a[href^="#"]');
      if (!narrow.matches || !link) return;
      updateMenu(false);
      const target = document.getElementById(link.hash.slice(1));
      if (target) {
        if (!target.hasAttribute("tabindex")) target.tabIndex = -1;
        target.focus({preventScroll: true});
      }
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && narrow.matches && !nav.hidden) {
        updateMenu(false);
        menu.focus();
      }
    });
  }

  const language = document.querySelector(".v2-language");
  if (!language) return;
  const counterpart = language.getAttribute("href");
  const sections = [...document.querySelectorAll(
    "main section[id], #research, #case-overview, #business-engagement, #technical-training"
  )];
  language.addEventListener("click", () => {
    const headerBottom = document.querySelector(".v2-header").getBoundingClientRect().bottom;
    const current = document.getElementById(location.hash.slice(1));
    const currentTop = current?.getBoundingClientRect().top;
    const readingLine = headerBottom + 44;
    let fragment = "";
    if (currentTop !== undefined && currentTop >= headerBottom - 16 && currentTop < window.innerHeight * .8) {
      fragment = location.hash;
    } else if (window.scrollY > 120) {
      for (const section of sections) {
        if (section.getBoundingClientRect().top <= readingLine) fragment = "#" + section.id;
      }
    }
    language.setAttribute("href", counterpart + fragment);
  });
})();
