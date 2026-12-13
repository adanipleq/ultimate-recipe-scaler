# Red Brick Community Kitchen Recipe Scaler

This is my Python Milestone project. I built a recipe scaler and cost calculator for Red Brick Community Kitchen so volunteers can plan a meal and check the budget before they shop.

## The Client and the Problem

Red Brick Community Kitchen is a nonprofit meal program that typically cooks for 20 to 150 guests. Scaling recipes by hand can lead to measuring mistakes, extra food, and unexpected costs. A volunteer can use this tool to answer two questions before shopping: “How much do I need?” and “Can we afford the groceries?”

## Why It Matters

When the kitchen knows how much food to prepare and how many packages to buy, it can stretch its budget and reduce waste. For example, a batch might use seven eggs, but a volunteer buying eggs by the dozen still needs enough money for the full carton.

## What the Tool Does

| Menu choice | How a volunteer can use it |
|---|---|
| 1. Scale a recipe | Pick a recipe and enter a positive whole number of servings. The tool scales the ingredients and rounds them up to practical kitchen measurements. |
| 2. Ask a question | Try `how many eggs for 43 servings of cornbread`. The tool displays 8 eggs and shows the calculated amount of 7.17 eggs. Partial terms such as `powder` can match multiple ingredients. |
| 3. Estimate cost and check a budget | Pick a recipe, enter servings and a shopping budget. The tool converts supported units, estimates food used and cost per serving, and calculates the cost of whole packages. The final line shows how much money is left or how far over budget the purchase would be. |
| 4. Quit | Exit the program and return to the terminal. |

## About the Data

I used five fictional example recipes for this project. Their base serving counts are the starting point for every calculation.

| Recipe | Base servings |
|---|---:|
| Chili | 10 |
| Cornbread | 12 |
| Vegetable Soup | 8 |
| Mac and Cheese | 12 |
| Rice and Beans | 10 |

- [recipes.csv](./recipes.csv) contains 43 ingredient rows. Each row gives the recipe name, base servings, ingredient name, amount, and unit.
- [prices.csv](./prices.csv) contains 29 ingredient prices. Each row gives the ingredient name, price per package in dollars, package amount, and package unit. These are estimates. To use a local store's prices, update the package price and size together, save the CSV, and restart the program.

## How to Run

1. Open the project folder from the `client-version` branch in VS Code or another Python environment.
2. Keep `app.py`, `recipes.csv`, and `prices.csv` together in that folder.
3. Open a terminal in the folder and run `py app.py` on Windows, or `python3 app.py` on macOS or Linux. The tool uses the Python standard library.
4. For a quick check, choose `1`, enter `Cornbread`, and request `24` servings. The ingredient list should include 4 eggs.

<img width="792" height="280" alt="Example of the recipe scaler running in a terminal" src="https://github.com/user-attachments/assets/e173ff20-8e3a-4652-9f08-1b8dd5c0956c" />

## Limitations

The question feature ignores capitalization and recognizes common plurals, but it relies on specific wording and ingredient names. A misspelling or unfamiliar phrase can trigger the help examples. Shopping estimates assume the kitchen buys whole packages for the batch. Ingredients already in the pantry can reduce the actual spending.

## Test Results

All 17 documented cases passed, including the retests for plural ingredient names and unsupported questions. To run the automated checks, use `py app.py --test` on Windows or `python3 app.py --test` on macOS or Linux. A successful run prints `All tests passed.`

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

[Full test record and fixes verified during testing](./TEST_RESULTS.md)

## User Test

My sister-in-law served as my tester. She first practiced by selecting option 1 and scaling Chili from 10 servings to 4. The program displayed the scaled ingredients, including 1 lb of ground beef, 1 onion, and 1½ tbsp of chili powder, then returned to the menu.

After the practice run, she successfully completed all three assigned tasks. She was able to scale Cornbread to 24 servings, find the eggs needed for 43 servings of Cornbread, and check whether $100 covers the shopping trip for 40 servings of Cornbread. She reported no errors or confusing steps, so I made no changes based on her feedback.

## Service Learning Reflection
I built the recipe scaler to help volunteers at Red Brick Community Kitchen figure out how much food to make for a group. One thing that surprised me was how much one letter mattered. When I asked how many eggs I needed for 43 servings of cornbread, the program couldn’t find “eggs” because the recipe listed “egg.” I fixed the search and tried both words again. This time, both gave me the same answer: 8 eggs. I learned that I need to test my code using the words someone would actually type.

This project connects to IT work because I had to build something that fit a customer’s needs. Doing the same math for every ingredient takes time, especially when volunteers are busy getting a meal ready. I made a menu where they can pick a recipe, enter the number of guests, and check the cost before they shop. I also learned that the cost of a meal and the cost of a grocery trip can be different. A recipe might use seven eggs, but the kitchen may have to buy a dozen. That detail matters to someone trying to stay on budget.

## AI Use Clarification

I used ChatGPT Edu to troubleshoot errors, and to help revise code, organize the recipe and price CSV files, and format my README and test results. 
