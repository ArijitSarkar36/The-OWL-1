-- ============================================================================
-- Seed Dataset for `foods` (All values per 100 g)
-- Sources:
--   - USDA FoodData Central (fdc.nal.usda.gov)
--   - IFCT 2017 (Indian Food Composition Tables, ICMR-NIN)
-- Cooked and raw preparations are stored as distinct entries.
-- Re-running this script safely updates existing records by unique food_name.
-- ============================================================================

USE fitness_tracker;

INSERT INTO foods (
  food_name,
  calories_per_100g,
  protein_per_100g,
  carbs_per_100g,
  fat_per_100g
) VALUES
  -- Grains, Breads & Cereals
  ('Rice, white, long-grain, cooked',            130.00,  2.69, 28.17,  0.28), -- USDA FDC
  ('Rice, white, long-grain, raw',               365.00,  7.13, 80.00,  0.66), -- USDA FDC
  ('Rice, brown, long-grain, cooked',            123.00,  2.70, 25.60,  1.00), -- USDA FDC
  ('Roti / Chapati, whole wheat (1 piece ~ 40 g)',299.00, 7.90, 46.00,  9.30), -- USDA FDC
  ('Bread, whole-wheat (1 slice ~ 28 g)',        252.00,  8.00, 27.30,  2.20), -- USDA FDC
  ('Bread, white (1 slice ~ 25 g)',              266.00,  8.90, 49.40,  3.30), -- USDA FDC
  ('Oats, rolled, dry',                          379.00, 13.50, 68.70,  5.89), -- USDA FDC
  ('Oats, cooked with water',                     71.00,  2.54, 12.00,  1.52), -- USDA FDC

  -- Pulses & Legumes
  ('Toor Dal (split pigeon pea), dry/raw',       331.00, 21.70, 55.20,  1.60), -- IFCT 2017
  ('Toor Dal (split pigeon pea), cooked',        110.00,  7.10, 18.20,  0.50), -- IFCT 2017 (boiled)
  ('Moong Dal (yellow split), dry/raw',          326.00, 23.90, 52.60,  1.40), -- IFCT 2017
  ('Moong Dal (yellow split), cooked',           105.00,  7.00, 18.00,  0.50), -- IFCT 2017 (boiled)
  ('Chickpeas, cooked, boiled',                  164.00,  8.86, 27.42,  2.59), -- USDA FDC
  ('Kidney beans, red (rajma), cooked, boiled',  127.00,  8.70, 22.80,  0.50), -- USDA FDC

  -- Eggs, Poultry, Fish & Soy
  ('Egg, whole, hard-boiled (1 large ~ 50 g)',   155.00, 12.58,  1.12, 10.61), -- USDA FDC
  ('Egg, whole, raw (1 large ~ 50 g)',           143.00, 12.56,  0.72,  9.51), -- USDA FDC
  ('Chicken breast, cooked, roasted',            165.00, 31.02,  0.00,  3.57), -- USDA FDC
  ('Fish, salmon, Atlantic, cooked',             206.00, 22.10,  0.00, 12.40), -- USDA FDC
  ('Tofu, firm',                                 144.00, 17.27,  2.78,  8.72), -- USDA FDC

  -- Dairy
  ('Paneer, whole milk',                         305.00, 18.90,  3.40, 24.80), -- IFCT 2017 / USDA
  ('Milk, whole (1 cup 250 ml ~ 258 g)',          61.00,  3.27,  4.63,  3.20), -- USDA FDC
  ('Milk, nonfat / skim (1 cup 250 ml ~ 245 g)',  34.00,  3.40,  5.00,  0.10), -- USDA FDC
  ('Curd / Plain yogurt, whole milk',             61.00,  3.30,  4.70,  3.30), -- IFCT 2017 / USDA
  ('Yogurt, Greek, plain, nonfat',                59.00, 10.19,  3.60,  0.39), -- USDA FDC
  ('Cheese, cheddar',                            403.00, 22.90,  3.40, 33.30), -- USDA FDC

  -- Fruits
  ('Banana, raw (1 medium ~ 118 g)',              89.00,  1.09, 22.84,  0.33), -- USDA FDC
  ('Apple, raw, with skin (1 medium ~ 182 g)',    52.00,  0.26, 13.81,  0.17), -- USDA FDC
  ('Orange, raw (1 medium ~ 131 g)',              47.00,  0.94, 11.80,  0.12), -- USDA FDC
  ('Avocado, raw',                               160.00,  2.00,  8.53, 14.70), -- USDA FDC

  -- Vegetables & Tubers
  ('Potato, boiled, without skin',                86.00,  1.71, 20.01,  0.10), -- USDA FDC
  ('Potato, raw, flesh and skin',                 77.00,  2.00, 17.50,  0.10), -- USDA FDC
  ('Sweet potato, boiled, without skin',          76.00,  1.37, 17.72,  0.14), -- USDA FDC
  ('Spinach, raw',                                23.00,  2.86,  3.63,  0.39), -- USDA FDC
  ('Broccoli, raw',                               34.00,  2.82,  6.64,  0.37), -- USDA FDC
  ('Tomato, red, ripe, raw',                      18.00,  0.88,  3.89,  0.20), -- USDA FDC
  ('Carrot, raw',                                 41.00,  0.93,  9.58,  0.24), -- USDA FDC

  -- Nuts, Oils & Sweeteners
  ('Peanuts, raw',                               567.00, 25.80, 16.13, 49.24), -- USDA FDC
  ('Peanut butter, smooth (1 tbsp ~ 16 g)',      588.00, 21.90, 24.00, 49.50), -- USDA FDC
  ('Almonds, raw',                               579.00, 21.15, 21.55, 49.93), -- USDA FDC
  ('Olive oil (1 tbsp ~ 14 g)',                  884.00,  0.00,  0.00,100.00), -- USDA FDC
  ('Butter, salted (1 tbsp ~ 14 g)',             717.00,  0.85,  0.06, 81.10), -- USDA FDC
  ('Honey (1 tbsp ~ 21 g)',                      304.00,  0.30, 82.40,  0.00)  -- USDA FDC
ON DUPLICATE KEY UPDATE
  calories_per_100g = VALUES(calories_per_100g),
  protein_per_100g  = VALUES(protein_per_100g),
  carbs_per_100g    = VALUES(carbs_per_100g),
  fat_per_100g      = VALUES(fat_per_100g);

