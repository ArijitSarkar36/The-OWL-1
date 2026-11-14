/* Workout form interactions: show/hide custom type field when "Other" is selected */

document.addEventListener("DOMContentLoaded", () => {
  const typeSelect = document.getElementById("workout_type");
  const customGroup = document.getElementById("custom-workout-type-group");
  const customInput = document.getElementById("custom_workout_type");

  if (!typeSelect || !customGroup) {
    return;
  }

  function syncCustomTypeVisibility() {
    const isOther = typeSelect.value === "Other";
    customGroup.classList.toggle("hidden", !isOther);
    if (customInput) {
      customInput.required = isOther;
    }
  }

  typeSelect.addEventListener("change", syncCustomTypeVisibility);
  syncCustomTypeVisibility();
});

