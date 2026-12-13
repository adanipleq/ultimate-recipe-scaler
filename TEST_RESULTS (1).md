# Red Brick Community Kitchen — Recipe Scaler test results

**Milestone 3 · Branch `client-version` · Program `ultimate-recipe-scaler`**

## Test Results

| Test | Input or action | Expected result | Actual result | Status |
|---|---|---|---|---|
| 1. CSV migration | Load `recipes.csv` at startup | Rebuild all five recipes and their ingredients | The automated checks for 5 recipes and 43 ingredient rows passed. | Pass |
| 2. Missing data file | Call `load_data("missing_test.csv")` | Identify the missing file and return an empty list | Printed `Could not load missing_test.csv`, returned `[]`, and returned control to PowerShell. | Pass |
| 3. Plain-language scaling | Ask how much flour is needed for 40 servings of Cornbread | Scale 1 cup for 12 servings to about 3.33 cups and round up to a measurable amount | The automated check found both `3 1/2 cups flour` and `3.33` in the answer. | Pass |
| 4. Plural ingredient | Ask `how many eggs for 43 servings of cornbread` | Match “eggs” to “egg” and round up to 8 whole eggs | Displayed `8 eggs (exact math: 7.17 each)`. | Pass after fix |
| 5. Singular ingredient | Repeat the 43-serving question with `egg` | Give the same quantity as the plural question | Displayed 8 eggs and the same 7.17 calculation. | Pass |
| 6. Partial ingredient name | Ask `how much powder for 10 servings of chili` | Show both 3 tbsp chili powder and 2 tsp garlic powder | Returned 3 tbsp chili powder and 2 tsp garlic powder. | Pass |
| 7. Unanswerable question | Ask `what is the weather?` | Explain supported questions and display at least one recipe example | Explained the supported topics and immediately displayed examples, including `how much flour for 40 servings of cornbread`. | Pass after fix |
| 8. Unknown recipe | Ask what is in the pizza recipe | Explain that Pizza is unavailable | The automated check confirmed the unknown-recipe message. | Pass |
| 9. Ingredient absent from recipe | Ask how much sugar Chili needs for 40 servings | Explain that Chili does not use sugar | The automated check confirmed the missing-ingredient response. | Pass |
| 10. Invalid menu choice | Enter `9` at the main menu | Prompt for a choice from 1–4 and show the menu again | The menu retry worked. | Pass |
| 11. Scale from the menu | Choose option 1, Cornbread, 24 servings | Double the base recipe and display 4 eggs | The 24-serving menu test passed. The automated scaling check also confirmed 2 cups of flour and 1 cup in the original recipe. | Pass |
| 12. Normal shopping estimate | Estimate Cornbread for 40 people | Show food used, cost per serving, and whole-package purchases | The output included 7 eggs at $2.22 used and one dozen at $4.00 to buy. The automated check confirmed the per-serving and shopping-trip labels. | Pass |
| 13. Invalid budget | Enter `-5` at the budget prompt, then `100.00` | Ask again after the negative amount and accept the positive amount | The budget retry test passed. | Pass |
| 14. Exact budget | Use the displayed shopping total as the budget for 40 servings of Cornbread | Report that the purchase fits with $0.00 left | The exact-budget test passed. | Pass |
| 15. Quit | Choose option 4 | Exit cleanly | Printed `Goodbye!` and returned to PowerShell. | Pass |
| 16. Zero servings | Ask to scale Chili to 0 | Explain the minimum of one serving | The automated check confirmed the minimum-servings message. | Pass |
| 17. Large batch | Ask to scale Chili to 500 | Warn that the request exceeds the usual guest range | The automated check confirmed the warning. | Pass |

## Automated checks

I ran `py app.py --test` in PowerShell. The terminal printed **All tests passed.** The suite also checked:

- **Formatting and lookup.** Whole numbers, fractions, currency formatting, recipe names with the word “recipe,” and listing available recipes.
- **Unit conversion.** Three teaspoons of salt converted to one tablespoon. One cup of milk converted to 1/16 gallon. Flour converted between cups and pounds using its ingredient-specific conversion. Unsupported conversions returned `None`.
- **Pricing.** The base Cornbread recipe had eight priced ingredients. Its whole-package total matched the sum of the packages. The food-used cost scaled proportionally from 12 to 40 servings, and every recipe had prices for its base batch.
- **Cost questions.** Five ways of asking for the 40-serving Cornbread estimate returned a cost per serving and a shopping total. Unknown recipes, zero servings, and a 500-serving request triggered the expected responses.

## Fixes verified during testing

The first question pattern rejected “how many,” and the ingredient search initially rejected “eggs” even though it recognized “egg.” After updating the question pattern and matching singular and plural ingredient names, I repeated both versions using 43 servings. Both returned 8 eggs.

The program initially directed a budget question to its general help message. After connecting the budget check to the whole-package shopping total, I tested the planner through menu option 3 with a negative budget and a budget equal to the purchase total.

## User Test

My sister-in-law served as my tester. She first practiced by selecting option 1 and scaling Chili from 10 servings to 4. The program displayed the scaled ingredients, including 1 lb of ground beef, 1 onion, and 1½ tbsp of chili powder, then returned to the menu.

After the practice run, she successfully completed all three assigned tasks: scale Cornbread to 24 servings, find the eggs needed for 43 servings of Cornbread, and check whether $100 covers the shopping trip for 40 servings of Cornbread. She reported no errors or confusing steps, so I made no changes based on her feedback.
