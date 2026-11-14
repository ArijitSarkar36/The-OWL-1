/* Dynamic meal food rows, inline food filter, and live nutrition preview */

document.addEventListener("DOMContentLoaded", () => {
  const mealForm = document.getElementById("meal-form");
  if (!mealForm) {
    return;
  }

  const foodsDataEl = document.getElementById("foods-data");
  const rowsContainer = document.getElementById("meal-rows");
  const addRowBtn = document.getElementById("add-food-row");
  const filterInput = document.getElementById("food-quick-filter");
  const clientError = document.getElementById("meal-client-error");

  const previewCalories = document.getElementById("preview-calories");
  const previewProtein = document.getElementById("preview-protein");
  const previewCarbs = document.getElementById("preview-carbs");
  const previewFat = document.getElementById("preview-fat");

  let foods = [];
  try {
    foods = JSON.parse(foodsDataEl ? foodsDataEl.textContent : "[]");
  } catch {
    foods = [];
  }

  const foodById = new Map();
  foods.forEach((food) => {
    foodById.set(String(food.food_id), food);
  });

  function updateNutritionPreview() {
    let totalCalories = 0;
    let totalProtein = 0;
    let totalCarbs = 0;
    let totalFat = 0;

    rowsContainer.querySelectorAll(".dp-meal-row").forEach((row) => {
      const select = row.querySelector("select[name='food_id']");
      const qtyInput = row.querySelector("input[name='quantity_g']");
      if (!select || !qtyInput) {
        return;
      }

      const food = foodById.get(select.value);
      const qty = parseFloat(qtyInput.value);
      if (food && Number.isFinite(qty) && qty > 0 && qty <= 10000) {
        const factor = qty / 100;
        totalCalories += factor * parseFloat(food.calories_per_100g);
        totalProtein += factor * parseFloat(food.protein_per_100g);
        totalCarbs += factor * parseFloat(food.carbs_per_100g);
        totalFat += factor * parseFloat(food.fat_per_100g);
      }
    });

    if (previewCalories) previewCalories.textContent = String(Math.round(totalCalories));
    if (previewProtein) previewProtein.textContent = totalProtein.toFixed(1);
    if (previewCarbs) previewCarbs.textContent = totalCarbs.toFixed(1);
    if (previewFat) previewFat.textContent = totalFat.toFixed(1);
  }

  function applyFoodFilter(term) {
    const query = term.trim().toLowerCase();
    rowsContainer.querySelectorAll("select[name='food_id']").forEach((select) => {
      const currentVal = select.value;
      Array.from(select.options).forEach((option) => {
        if (!option.value) {
          option.hidden = false;
          option.disabled = false;
          option.style.display = "";
          return;
        }
        const matches = !query || option.textContent.toLowerCase().includes(query);
        const shouldHide = !matches && option.value !== currentVal;
        option.hidden = shouldHide;
        option.disabled = shouldHide;
        option.style.display = shouldHide ? "none" : "";
      });
    });
  }

  function buildFoodSelectOptions(selectedId = "") {
    const fragment = document.createDocumentFragment();
    const placeholder = document.createElement("option");
    placeholder.value = "";
    placeholder.textContent = "-- Select food (per 100 g) --";
    fragment.appendChild(placeholder);

    foods.forEach((food) => {
      const opt = document.createElement("option");
      opt.value = String(food.food_id);
      opt.textContent = `${food.food_name} (${Math.round(parseFloat(food.calories_per_100g))} kcal/100g)`;
      if (String(food.food_id) === String(selectedId)) {
        opt.selected = true;
      }
      fragment.appendChild(opt);
    });
    return fragment;
  }

  function createRowElement() {
    const idx = rowsContainer.querySelectorAll(".dp-meal-row").length + 1;
    const row = document.createElement("div");
    row.className = "dp-meal-row";

    const foodGroup = document.createElement("div");
    foodGroup.className = "dp-form-group";
    const foodLabel = document.createElement("label");
    foodLabel.className = "dp-label";
    foodLabel.textContent = `Food Item #${idx}`;
    const selectId = `food-select-${Date.now()}-${idx}`;
    foodLabel.setAttribute("for", selectId);

    const select = document.createElement("select");
    select.id = selectId;
    select.name = "food_id";
    select.className = "dp-select";
    select.required = true;
    select.appendChild(buildFoodSelectOptions());
    foodGroup.append(foodLabel, select);

    const qtyGroup = document.createElement("div");
    qtyGroup.className = "dp-form-group";
    const qtyLabel = document.createElement("label");
    qtyLabel.className = "dp-label";
    qtyLabel.textContent = "Quantity (g)";
    const qtyId = `qty-input-${Date.now()}-${idx}`;
    qtyLabel.setAttribute("for", qtyId);

    const qtyInput = document.createElement("input");
    qtyInput.id = qtyId;
    qtyInput.name = "quantity_g";
    qtyInput.type = "number";
    qtyInput.step = "0.1";
    qtyInput.min = "0.1";
    qtyInput.max = "10000";
    qtyInput.placeholder = "100";
    qtyInput.className = "dp-input";
    qtyInput.required = true;
    qtyGroup.append(qtyLabel, qtyInput);

    const removeBtn = document.createElement("button");
    removeBtn.type = "button";
    removeBtn.className = "dp-key dp-key--sm dp-key--danger remove-food-row";
    removeBtn.textContent = "Remove";

    row.append(foodGroup, qtyGroup, removeBtn);
    return row;
  }

  function renumberRowLabels() {
    rowsContainer.querySelectorAll(".dp-meal-row").forEach((row, index) => {
      const label = row.querySelector("label");
      if (label) {
        label.textContent = `Food Item #${index + 1}`;
      }
      const removeBtn = row.querySelector(".remove-food-row");
      if (removeBtn) {
        removeBtn.disabled = rowsContainer.querySelectorAll(".dp-meal-row").length <= 1;
      }
    });
  }

  rowsContainer.addEventListener("change", (event) => {
    if (event.target.matches("select[name='food_id'], input[name='quantity_g']")) {
      updateNutritionPreview();
    }
  });

  rowsContainer.addEventListener("input", (event) => {
    if (event.target.matches("input[name='quantity_g']")) {
      updateNutritionPreview();
    }
  });

  rowsContainer.addEventListener("click", (event) => {
    const btn = event.target.closest(".remove-food-row");
    if (!btn) {
      return;
    }
    const rows = rowsContainer.querySelectorAll(".dp-meal-row");
    if (rows.length <= 1) {
      return;
    }
    btn.closest(".dp-meal-row").remove();
    renumberRowLabels();
    updateNutritionPreview();
  });

  if (addRowBtn) {
    addRowBtn.addEventListener("click", () => {
      const row = createRowElement();
      rowsContainer.appendChild(row);
      if (filterInput && filterInput.value) {
        applyFoodFilter(filterInput.value);
      }
      renumberRowLabels();
    });
  }

  if (filterInput) {
    filterInput.addEventListener("input", () => {
      applyFoodFilter(filterInput.value);
    });
  }

  mealForm.addEventListener("submit", (event) => {
    const selectedIds = new Set();
    let errorMsg = "";

    const rows = rowsContainer.querySelectorAll(".dp-meal-row");
    if (rows.length === 0) {
      errorMsg = "Add at least one food item.";
    }

    rows.forEach((row, idx) => {
      if (errorMsg) return;
      const select = row.querySelector("select[name='food_id']");
      const qtyInput = row.querySelector("input[name='quantity_g']");
      const fid = select ? select.value.trim() : "";
      const qty = qtyInput ? parseFloat(qtyInput.value) : NaN;

      if (!fid) {
        errorMsg = `Row ${idx + 1}: select a food item.`;
      } else if (selectedIds.has(fid)) {
        errorMsg = "Duplicate foods in the same meal are not allowed; combine their grams instead.";
      } else if (!Number.isFinite(qty) || qty <= 0 || qty > 10000) {
        errorMsg = `Row ${idx + 1}: enter a quantity between 0.1 and 10000 g.`;
      } else {
        selectedIds.add(fid);
      }
    });

    if (errorMsg && clientError) {
      event.preventDefault();
      clientError.textContent = errorMsg;
      clientError.classList.remove("hidden");
    } else if (clientError) {
      clientError.textContent = "";
      clientError.classList.add("hidden");
    }
  });

  renumberRowLabels();
  updateNutritionPreview();
});

