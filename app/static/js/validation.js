/* Client-side form validation hints (server always re-validates) */

document.addEventListener("DOMContentLoaded", () => {
  const registerForm = document.getElementById("register-form");
  if (registerForm) {
    registerForm.addEventListener("submit", (event) => {
      const password = document.getElementById("password");
      const confirm = document.getElementById("confirm_password");
      const clientError = document.getElementById("register-client-error");

      if (password && confirm && clientError) {
        if (password.value.length < 8) {
          event.preventDefault();
          clientError.textContent = "Password must be at least 8 characters.";
          clientError.classList.remove("hidden");
          password.focus();
          return;
        }
        if (password.value !== confirm.value) {
          event.preventDefault();
          clientError.textContent = "Password and confirmation do not match.";
          clientError.classList.remove("hidden");
          confirm.focus();
          return;
        }
        clientError.textContent = "";
        clientError.classList.add("hidden");
      }
    });
  }
});

