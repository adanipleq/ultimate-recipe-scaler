# Red Brick Community Kitchen Recipe Scaler
## Staff and volunteer user guide · Version 1.0

Use the Recipe Scaler to plan how much food to prepare for your guests. Before shopping, you can estimate the cost per serving, see how many packages to buy, and check whether the trip fits your budget.

## Start the tool

You need a computer with Python 3 installed. On Windows:

1. Open the project's GitHub page, select **Releases**, and open **v1.0**. Under **Assets**, click **Source code (zip)**.
2. Open **Downloads**, right-click the downloaded ZIP file, and choose **Extract All**. Open the extracted folder. If you see another folder inside, open it until you see **app.py**, **recipes.csv**, and **prices.csv** together.
3. In that folder, click the **address bar** at the top of File Explorer, type `powershell`, and press **Enter**. A window opens where you can type commands.
4. Type `py app.py` and press **Enter**. Look for **Red Brick Community Kitchen - Recipe Scaler** and **Choose 1–4**.
5. Type a menu number and press **Enter**. Press **Enter** after each answer. When a task finishes, the menu appears again.

**On a Mac or Linux computer:** Extract the ZIP and open Terminal. Type `cd` followed by a space, drag the extracted folder containing `app.py` into the terminal, and press **Enter**. Type `python3 app.py` and press **Enter**.

## Use the menu

| Choice | Try it | Expected result with the supplied data |
|---|---|---|
| **1. Scale a recipe** | Enter `1`, choose `Cornbread`, and enter `24` servings. | The original recipe serves 12. The new list serves 24 and includes **2 cups flour** and **4 eggs**. |
| **2. Ask a question** | Enter `2`, then type `how many eggs for 43 servings of cornbread`. | The answer shows **8 eggs**. The calculation gives 7.17, which the tool rounds up to a whole egg. |
| **3. Estimate cost and check a budget** | Enter `3`, choose `Cornbread`, enter `40` servings, and enter `100` for the budget. | The shopping trip costs **$31.00**, leaving **$69.00**. Changing package prices changes this result. |
| **4. Quit** | At the main menu, enter `4`. | You see **Goodbye!** and return to the command window. Use the same startup command to run the tool again. |

**Reading the estimate:** *Food used* gives the estimated cost of the ingredients that go into the batch and the cost per serving. *Shopping trip* adds up whole packages. For example, when the kitchen needs seven eggs and the store sells cartons of twelve, the shopping budget includes one full carton. Check your pantry and current shelf prices before buying. The tool does not track stock or live prices.

## Update recipes and prices

Quit with option **4**. In the extracted folder, open the CSV file in a spreadsheet program. Keep the headings in their original order. Save edits in **CSV** format under the same filename, then restart the tool to load them.

### Change a recipe in recipes.csv

Each row describes one ingredient. For example:

| recipe_name | base_servings | ingredient_name | amount | unit |
|---|---:|---|---:|---|
| Cornbread | 12 | egg | 2 | each |

- **Add:** For a new recipe, add one row per ingredient. Repeat the same recipe name and original serving count on every row. To add an ingredient to an existing recipe, add one row with that recipe's name and serving count.
- **Change:** Edit the ingredient's amount or unit. Use a positive decimal such as `0.5` for half a cup. If the base recipe yield changes, update the serving count on every row for that recipe and check that all amounts describe the same batch.
- **Remove:** Delete the ingredient's row. To remove a whole recipe, delete all rows with that recipe name.

### Change a package in prices.csv

Each row gives the dollar price and size of **one package**. This sample edit shows how to enter a dozen eggs priced at $4.50:

| ingredient_name | price | package_amount | package_unit |
|---|---:|---:|---|
| egg | 4.50 | 12 | each |

- **Add:** Enter one row for a new ingredient. Use the same ingredient name as in the recipe file, enter the package price without a dollar sign, and enter its size and unit. Use `each` for individual items such as eggs.
- **Change:** Update both price and package size if the store changes them. For an 18-count carton, the package amount is `18`.
- **Remove:** Delete the price row only after checking that none of the remaining recipes use that ingredient.

Use unit labels such as `tsp`, `tbsp`, `cup`, `qt`, `gal`, `oz`, `lb`, `can`, and `each`. For a new ingredient, using the same unit in both files makes it easiest to price. The tool converts teaspoons, tablespoons, and cups. Converting between volume and weight requires an ingredient-specific conversion, which is available for only some ingredients.

## If something goes wrong

| What you see | What to do |
|---|---|
| Windows does not recognize `py` | Try `python app.py` in the same window. If that also fails, ask the person who manages the computer to check the Python installation. |
| Python cannot open `app.py` | Return to the extracted folder where you can see the file. Open PowerShell there and try the startup command again. |
| “Could not load” a CSV file | Check that both CSV files are beside `app.py`. If you edited a file, check the headings, the indicated row, and the numeric values. Save and restart. |
| A question brings up examples | Try the wording of an example and use a recipe name from option 1. The tool recognizes common patterns and simple plurals. |
| The serving count or budget is requested again | Enter a positive whole number for servings, such as `40`. For a budget, enter a positive dollar amount, such as `60.50`. |
| An ingredient is missing from the cost breakdown, or the budget cannot be checked | Check its name, package price, and units in both files. Correct the entry and rerun option 3 before relying on the total. |

## Thanks for using my app!
