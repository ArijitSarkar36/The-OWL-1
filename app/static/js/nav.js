/* Navigation drawer toggle and delete confirmation handling */

document.addEventListener("DOMContentLoaded", () => {
  const navToggle = document.getElementById("nav-toggle");
  const navBank = document.getElementById("primary-nav");

  if (navToggle && navBank) {
    navToggle.addEventListener("click", () => {
      const expanded = navToggle.getAttribute("aria-expanded") === "true";
      navToggle.setAttribute("aria-expanded", String(!expanded));
      navBank.classList.toggle("is-open", !expanded);
    });
  }

  document.querySelectorAll("form[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      const message = form.getAttribute("data-confirm") || "Are you sure you want to delete this record?";
      if (!window.confirm(message)) {
        event.preventDefault();
      }
    });
  });
});

