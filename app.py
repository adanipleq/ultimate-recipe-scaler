"""
Red Brick Community Kitchen - Recipe Scaler + Cost Calculator
Milestones 1-3: store recipes, scale them, answer plain-language questions,
and estimate what a recipe costs for any number of people.

Run it:         python recipe_tool.py
Run the tests:  python recipe_tool.py --test
"""
import csv
from math import isfinite
from pathlib import Path
import re
import sys
from fractions import Fraction
from math import ceil

MIN_GUESTS = 1
MAX_GUESTS = 150

# Keep ingredient names lowercase and use only these units:
# tsp, tbsp, cup, lb, oz, can, each
def load_data(filename):
    recipes_by_name = {}
    columns = ["recipe_name", "base_servings", "ingredient_name", "amount", "unit"]

    try:
        with open(filename, newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file, strict=True)

            if reader.fieldnames != columns:
                raise ValueError("Expected this header: " + ",".join(columns))

            for row in reader:
                line = reader.line_num
                if None in row or any(not (row[key] or "").strip() for key in columns):
                    raise ValueError(f"Line {line} has a missing or extra value.")

                name = row["recipe_name"].strip()
                try:
                    servings = int(row["base_servings"])
                    amount = float(row["amount"])
                except ValueError:
                    raise ValueError(f"Check the servings and amount on line {line}.")

                if servings < 1 or not isfinite(amount) or amount <= 0:
                    raise ValueError(f"Servings and amount must be positive on line {line}.")

                if name not in recipes_by_name:
                    recipes_by_name[name] = {
                        "name": name,
                        "base_servings": servings,
                        "ingredients": [],
                    }

                recipe = recipes_by_name[name]
                if recipe["base_servings"] != servings:
                    raise ValueError(f"Base servings for {name} do not match on line {line}.")

                recipe["ingredients"].append({
                    "name": row["ingredient_name"].strip(),
                    "amount": amount,
                    "unit": row["unit"].strip(),
                })

            if not recipes_by_name:
                raise ValueError("The CSV contains no ingredients.")

    except (OSError, ValueError, csv.Error) as error:
        print(f"Could not load {filename}: {error}")
        return []

    return list(recipes_by_name.values())

recipes = load_data(Path(__file__).with_name("recipes.csv"))

ROUNDING_STEP = {
    "tsp": 0.25,
    "tbsp": 0.5,
    "cup": 0.25,
    "lb": 0.25,
    "oz": 1,
    "can": 1,
    "each": 1,
}

#PRICES
#
# Grocery stores sell by the package, so each price is:
#   price         = what one package costs
#   package_amount = how much is in one package
#   package_unit  = tsp, tbsp, cup, qt, gal, oz, lb, can, or each
# Made a dictionary of prices for each ingredient, keyed by the ingredient name. Each value is a dictionary with the price, package amount, and package unit.

def load_prices(filename):
    prices = {}
    columns = ["ingredient_name", "price", "package_amount", "package_unit"]

    try:
        with open(filename, newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file, strict=True)
            if reader.fieldnames != columns:
                raise ValueError("Check the price file's header row.")

            for row in reader:
                if None in row or any(not (row[key] or "").strip() for key in columns):
                    raise ValueError(f"Missing or extra value on line {reader.line_num}.")

                name = row["ingredient_name"].strip().lower()
                price = float(row["price"])
                amount = float(row["package_amount"])

                if not isfinite(price) or price < 0 or not isfinite(amount) or amount <= 0:
                    raise ValueError(f"Invalid price or package size for {name}.")
                if name in prices:
                    raise ValueError(f"Duplicate ingredient: {name}.")

                prices[name] = {
                    "price": price,
                    "package_amount": amount,
                    "package_unit": row["package_unit"].strip().lower(),
                }

            if not prices:
                raise ValueError("The price file is empty.")

    except (OSError, ValueError, csv.Error) as error:
        print(f"Could not load {filename}: {error}")
        return {}

    return prices


PRICES = load_prices(Path(__file__).with_name("prices.csv"))

# Only needed when a recipe measures by volume (cups) but the store sells by
# weight (lb/oz), or the other way around. Ounces of weight in ONE cup.
OZ_PER_CUP = {
    "cornmeal": 5.5, "flour": 4.25, "sugar": 7.0, "baking powder": 8.0,
    "salt": 10.0, "chili powder": 4.5, "cumin": 3.6, "garlic powder": 5.2,
    "green beans": 4.5, "thyme": 1.7, "black pepper": 3.9, "butter": 8.0,
    "breadcrumbs": 4.0, "rice": 6.5,
}

# Every unit -> (kind, size). Kinds: vol (in tsp), wt (in oz), can, each.
UNITS = {
    "tsp": ("vol", 1), "tbsp": ("vol", 3), "cup": ("vol", 48),
    "qt": ("vol", 192), "gal": ("vol", 768),
    "oz": ("wt", 1), "lb": ("wt", 16),
    "can": ("can", 1), "each": ("each", 1),
}


# Lookup and scaling

def find_recipe(name):
    """Return the recipe dict that matches `name`, or None if there isn't one."""
    name = name.strip().lower()
    if name.endswith(" recipe"):
        name = name[: -len(" recipe")]
    for recipe in recipes:                      # exact match first
        if recipe["name"].lower() == name:
            return recipe
    for recipe in recipes:                      # then a partial match ("mac")
        if name and name in recipe["name"].lower():
            return recipe
    return None


def find_ingredients(recipe, term):
    plurals = {
        "eggs": "egg", "onions": "onion", "beans": "bean",
        "carrots": "carrot", "potatoes": "potato",
        "tomatoes": "tomato", "powders": "powder",
    }

    def normalize(text):
        return " ".join(plurals.get(word, word) for word in text.lower().split())

    term = normalize(term)
    if not term:
        return []

    exact = []
    partial = []
    for ingredient in recipe["ingredients"]:
        name = normalize(ingredient["name"])
        if term == name:
            exact.append(ingredient)
        elif term in name:
            partial.append(ingredient)
    return exact or partial


def scale_recipe(recipe, servings):
    """Return a NEW recipe scaled to `servings`. The original is not changed."""
    factor = servings / recipe["base_servings"]
    return {
        "name": recipe["name"],
        "base_servings": servings,
        "ingredients": [
            {**ing, "amount": ing["amount"] * factor}
            for ing in recipe["ingredients"]
        ],
    }



# Formatting

def round_up(amount, unit):
    step = ROUNDING_STEP.get(unit, 0.25)
    # round(..., 6) removes tiny floating-point fuzz before we take the ceiling
    return ceil(round(amount / step, 6)) * step


def format_number(x):
    """3.5 -> '3 1/2', 0.25 -> '1/4', 6.0 -> '6'."""
    frac = Fraction(x).limit_denominator(8)
    whole, remainder = divmod(frac.numerator, frac.denominator)
    if remainder == 0:
        return str(whole)
    if whole == 0:
        return f"{remainder}/{frac.denominator}"
    return f"{whole} {remainder}/{frac.denominator}"


def describe(ingredient):
    """One ingredient as a friendly line, e.g. '3 1/2 cups flour'."""
    amount = round_up(ingredient["amount"], ingredient["unit"])
    number = format_number(amount)
    name, unit = ingredient["name"], ingredient["unit"]
    if unit == "each":
        return f"{number} {name}{'s' if amount > 1 else ''}"
    if unit in ("cup", "can") and amount > 1:
        unit += "s"
    return f"{number} {unit} {name}"


def money(x):
    return f"${x:,.2f}"


def recipe_text(recipe):
    lines = [f"{recipe['name']} (serves {recipe['base_servings']})"]
    for ing in recipe["ingredients"]:
        lines.append(f"  - {describe(ing)}")
    return "\n".join(lines)



# Cost calculation

def convert_amount(name, amount, from_unit, to_unit):
    """Convert `amount` of ingredient `name` between units.

    Returns the new amount, or None if it can't be done (for example cups ->
    lb for an ingredient that has no OZ_PER_CUP entry).
    """
    if from_unit not in UNITS or to_unit not in UNITS:
        return None
    from_kind, from_size = UNITS[from_unit]
    to_kind, to_size = UNITS[to_unit]
    base = amount * from_size                  # tsp for volume, oz for weight

    if from_kind != to_kind:
        density = OZ_PER_CUP.get(name)
        if density is None:
            return None
        if from_kind == "vol" and to_kind == "wt":
            base = base / 48 * density         # tsp -> cups -> oz
        elif from_kind == "wt" and to_kind == "vol":
            base = base / density * 48         # oz -> cups -> tsp
        else:
            return None                        # can <-> each etc. makes no sense
    return base / to_size


def ingredient_cost(ingredient):
    """Cost info for one (already scaled) ingredient, or None if we can't price it.

    Returns a dict with:
      exact     - cost of just the amount used
      packages  - whole packages you'd have to buy
      shopping  - cost of those whole packages
      package   - the price entry, for display
    """
    price = PRICES.get(ingredient["name"])
    if price is None:
        return None
    needed = convert_amount(ingredient["name"], ingredient["amount"],
                            ingredient["unit"], price["package_unit"])
    if needed is None:
        return None
    packages_exact = needed / price["package_amount"]
    packages = ceil(round(packages_exact, 6))
    return {
        "exact": packages_exact * price["price"],
        "packages": packages,
        "shopping": packages * price["price"],
        "package": price,
    }


def recipe_cost(recipe, servings):
    """Cost a recipe for `servings`. Returns (rows, exact_total, shopping_total, unpriced)."""
    scaled = scale_recipe(recipe, servings)
    rows, unpriced = [], []
    exact_total = shopping_total = 0.0
    for ing in scaled["ingredients"]:
        info = ingredient_cost(ing)
        if info is None:
            unpriced.append(ing["name"])
            continue
        rows.append((ing, info))
        exact_total += info["exact"]
        shopping_total += info["shopping"]
    return rows, exact_total, shopping_total, unpriced



# Answers

def unknown_recipe_message(name):
    known = ", ".join(r["name"] for r in recipes)
    return f"I don't have a recipe called '{name}'. I know: {known}."


def servings_warning(servings):
    if MIN_GUESTS <= servings <= MAX_GUESTS:
        return ""
    return (f"\n(Heads up: Red Brick usually cooks for {MIN_GUESTS} to "
            f"{MAX_GUESTS} guests, so double-check {servings}.)")


def answer_list():
    lines = ["Recipes I know:"]
    for r in recipes:
        lines.append(f"  - {r['name']} (base: {r['base_servings']} servings)")
    return "\n".join(lines)


def answer_what_is_in(recipe_name):
    recipe = find_recipe(recipe_name)
    if recipe is None:
        return unknown_recipe_message(recipe_name)
    return recipe_text(recipe)


def answer_scale(recipe_name, servings):
    recipe = find_recipe(recipe_name)
    if recipe is None:
        return unknown_recipe_message(recipe_name)
    if servings < 1:
        return "Servings must be at least 1."
    return recipe_text(scale_recipe(recipe, servings)) + servings_warning(servings)


def answer_how_much(ingredient_term, recipe_name, servings):
    recipe = find_recipe(recipe_name)
    if recipe is None:
        return unknown_recipe_message(recipe_name)
    if servings < 1:
        return "Servings must be at least 1."
    matches = find_ingredients(scale_recipe(recipe, servings), ingredient_term)
    if not matches:
        have = ", ".join(i["name"] for i in recipe["ingredients"])
        return f"{recipe['name']} doesn't use '{ingredient_term}'. It uses: {have}."
    lines = []
    for ing in matches:
        rounded = round_up(ing["amount"], ing["unit"])
        line = f"For {servings} servings of {recipe['name']} you need {describe(ing)}"
        if abs(rounded - ing["amount"]) > 0.005:   # show the exact math if we rounded
            line += f" (exact math: {ing['amount']:.2f} {ing['unit']})"
        lines.append(line + ".")
    return "\n".join(lines) + servings_warning(servings)


def answer_cost(recipe_name, servings):
    recipe = find_recipe(recipe_name)
    if recipe is None:
        return unknown_recipe_message(recipe_name)
    if servings < 1:
        return "Servings must be at least 1."

    rows, exact_total, shopping_total, unpriced = recipe_cost(recipe, servings)

    lines = [
        f"{recipe['name']} for {servings} servings",
        f"  Food used:      {money(exact_total)}  ({money(exact_total / servings)} per serving)",
        f"  Shopping trip:  {money(shopping_total)}  (whole packages, rounded up)",
        "",
        "Breakdown:",
    ]
    for ing, info in rows:
        pkg = info["package"]
        pkg_size = f"{format_number(pkg['package_amount'])} {pkg['package_unit']}"
        lines.append(
            f"  - {describe(ing)}: {money(info['exact'])} used, "
            f"buy {info['packages']} x {pkg_size} = {money(info['shopping'])}"
        )
    if unpriced:
        lines.append("")
        lines.append("Not included (no price on file or can't convert units): "
                     + ", ".join(unpriced) + ".")
    lines.append("")
    lines.append("(Prices are estimates, not actual store prices.)")
    return "\n".join(lines) + servings_warning(servings)



# Understanding questions

HELP_TEXT = """You can ask things like:
  how much does cornbread cost for 40 people
  how much flour for 40 servings of cornbread
  what is in the chili recipe
  scale chili to 100
  list recipes
  quit"""

# Patterns for the questions. (?:...) groups are optional filler words.
# COST must be checked BEFORE HOW_MUCH, because "how much does X cost for 40
# people" would otherwise look like a HOW_MUCH question.
COST = re.compile(
    r"^(?:how much (?:does|would|will|is|do)|what (?:does|would|will|is|do)) "
    r"(?:the |a )?(.+?)(?: recipe)? "
    r"(?:cost|costs|to make|to feed)(?: to make| to feed| for| to serve)? "
    r"(\d+)(?: servings?| guests?| people| persons?)?$")
COST_OF = re.compile(
    r"^(?:what(?:'s|s| is) the )?cost (?:of|to make|for) (?:the )?(.+?)(?: recipe)? "
    r"(?:for|to feed|to serve) (\d+)(?: servings?| guests?| people| persons?)?$")
HOW_MUCH = re.compile(
    r"^how (?:much|many) (.+?) (?:do i need |do we need )?for (\d+)"
    r"(?: servings?| guests?| people)?(?: of)? (.+)$")
WHAT_IS_IN = re.compile(
    r"^(?:what(?:'s|s| is| are) in|ingredients (?:in|for)|show me|show) "
    r"(?:the )?(.+?)(?: recipe)?$")
SCALE = re.compile(
    r"^scale (?:the )?(.+?)(?: recipe)? (?:to|for) (\d+)"
    r"(?: servings?| guests?| people)?$")


def answer_question(text):
    """Parse a typed question and return a useful recipe-scaling answer."""
    if not isinstance(text, str):
        return "Sorry, I didn't understand that. Type 'help' to see example questions."

    # Normalize punctuation and repeated whitespace so the question patterns
    # behave consistently for pasted or hand-entered questions.
    text = text.lower().strip()
    text = re.sub(r"[\s]+", " ", text)
    text = text.rstrip("?.! ")
    budget_question = re.fullmatch(
        r"can i make (\d+) servings? of (.+?) with a budget of "
        r"\$?(\d+(?:\.\d{1,2})?)",
        text,
    )
    if budget_question:
        servings = int(budget_question.group(1))
        recipe_name = budget_question.group(2)
        dollars, _, cents = budget_question.group(3).partition(".")
        budget_cents = int(dollars) * 100 + int(cents.ljust(2, "0"))

        if servings < 1 or budget_cents < 1:
            return "Enter servings and a budget greater than zero."

        recipe = find_recipe(recipe_name)
        if recipe is None:
            return unknown_recipe_message(recipe_name)

        _, _, shopping_total, unpriced = recipe_cost(recipe, servings)
        if unpriced:
            return "Cannot check the budget. Missing costs for " + ", ".join(unpriced)

        remaining = budget_cents - round(shopping_total * 100)
        summary = f"{recipe['name']} for {servings} servings costs {money(shopping_total)} to buy."
        if remaining >= 0:
            return f"{summary} Within budget, with {money(remaining / 100)} left."
        return f"{summary} Over budget by {money(-remaining / 100)}."

    if not text:
        return "Sorry, I didn't understand that. Type 'help' to see example questions."

    # Cost patterns are intentionally checked first: a question such as
    # "how much does chili cost for 40 people" must not become an ingredient query.
    for pattern in (COST, COST_OF):
        match = pattern.match(text)
        if match:
            return answer_cost(match.group(1).strip(), int(match.group(2)))

    match = HOW_MUCH.match(text)
    if match:
        return answer_how_much(
            match.group(1).strip(),
            match.group(3).strip(),
            int(match.group(2)),
        )

    match = SCALE.match(text)
    if match:
        return answer_scale(match.group(1).strip(), int(match.group(2)))

    if text in ("list", "recipes", "list recipes", "show recipes", "show all recipes"):
        return answer_list()

    match = WHAT_IS_IN.match(text)
    if match:
        return answer_what_is_in(match.group(1).strip())

    if text in ("help", "?"):
        return HELP_TEXT

    return "Sorry, I didn't understand that. Type 'help' to see example questions."


def ask_servings():
    while True:
        try:
            servings = int(input("How many servings? "))
            if servings > 0:
                return servings
        except ValueError:
            pass
        print("Enter a whole number greater than 0, such as 40.")

def ask_budget():
    while True:
        amount = input("Shopping budget in dollars (example: 60.00): ").strip()
        amount = amount.removeprefix("$")
        if re.fullmatch(r"[0-9]+(?:\.[0-9]{1,2})?", amount):
            if any(digit in "123456789" for digit in amount):
                return amount
        print("Enter an amount greater than zero, such as 60.00.")


def main():
    if not recipes:
        print("Check recipes.csv and restart the program.")
        return

    try:
        while True:
            print("\nRed Brick Community Kitchen - Recipe Scaler")
            print("1. Scale a recipe")
            print("2. Ask a question")
            print("3. Estimate cost and check a budget")
            print("4. Quit")
            choice = input("Choose 1–4: ").strip()

            if choice == "4":
                break

            if choice == "2":
                print(answer_question(input("Ask a question: ")))
                continue

            if choice not in ("1", "3"):
                print("Please choose 1, 2, 3, or 4.")
                continue

            print(answer_list())
            name = input("Which recipe? ").strip()
            recipe = find_recipe(name)
            if recipe is None:
                print(unknown_recipe_message(name))
                continue

            name = recipe["name"]
            servings = ask_servings()
            if choice == "1":
                print(answer_scale(name, servings))
            else:
                budget = ask_budget()
                print(answer_cost(name, servings))
                print(answer_question(
                    f"Can I make {servings} servings of {name} "
                    f"with a budget of ${budget}?"
                ))

    except (EOFError, KeyboardInterrupt):
        print()
    print("Goodbye!")


# Tests

def close(a, b, tol=0.005):
    return abs(a - b) < tol


def run_tests():
    assert len(recipes) == 5, "Expected 5 recipes from recipes.csv."
    assert sum(len(recipe["ingredients"]) for recipe in recipes) == 43, "Expected 43 ingredient rows."

    # formatting
    assert format_number(3.5) == "3 1/2"
    assert format_number(0.25) == "1/4"
    assert format_number(6.0) == "6"
    assert money(1234.5) == "$1,234.50"

    # data and lookup
    assert len(recipes) >= 5
    cornbread = find_recipe("cornbread")
    assert find_recipe("Cornbread recipe") is cornbread
    assert find_recipe("pizza") is None

    # scaling
    scaled = scale_recipe(cornbread, 24)
    flour = find_ingredients(scaled, "flour")[0]
    assert abs(flour["amount"] - 2.0) < 1e-9
    assert find_ingredients(cornbread, "flour")[0]["amount"] == 1.0   # original untouched

    # plain-language questions
    answer = answer_question("How much flour for 40 servings of cornbread?")
    assert "3 1/2 cups flour" in answer and "3.33" in answer
    assert "7 eggs" in answer_question("how much egg for 40 servings of cornbread")
    assert "ground beef" in answer_question("What is in the chili recipe?")
    assert "20 lb ground beef" in answer_question("scale chili to 100")
    assert "Cornbread" in answer_question("list recipes")
    assert "don't have" in answer_question("what is in the pizza recipe")
    assert "doesn't use" in answer_question("how much sugar for 40 servings of chili")
    assert "at least 1" in answer_question("scale chili to 0")
    assert "Heads up" in answer_question("scale chili to 500")

    # unit conversion
    assert close(convert_amount("flour", 1, "cup", "lb"), 4.25 / 16, 1e-9)   # cup -> lb
    assert close(convert_amount("flour", 1, "lb", "cup"), 16 / 4.25, 1e-9)   # lb -> cup
    assert close(convert_amount("milk", 1, "cup", "gal"), 1 / 16, 1e-9)      # volume only
    assert close(convert_amount("salt", 3, "tsp", "tbsp"), 1, 1e-9)
    assert convert_amount("milk", 1, "cup", "lb") is None                    # no density
    assert convert_amount("egg", 1, "each", "can") is None                   # nonsense

    # costs (hand-checked): 12 servings of cornbread is the base recipe
    flour_cost = ingredient_cost({"name": "flour", "amount": 1.0, "unit": "cup"})
    assert close(flour_cost["exact"], 4.50 * (4.25 / 16) / 5)                # ~ $0.24
    assert flour_cost["packages"] == 1
    egg_cost = ingredient_cost({"name": "egg", "amount": 2, "unit": "each"})
    assert close(egg_cost["exact"], 4.00 * 2 / 12)                           # ~ $0.67
    assert ingredient_cost({"name": "unobtainium", "amount": 1, "unit": "cup"}) is None

    rows, exact, shopping, unpriced = recipe_cost(cornbread, 12)
    assert unpriced == [] and len(rows) == 8
    assert exact < shopping                                   # shopping always >= exact
    assert close(shopping, sum(PRICES[i["name"]]["price"] for i in cornbread["ingredients"]))

    # scaling up: more people cost more, and per-serving cost stays sensible
    _, exact_40, shop_40, _ = recipe_cost(cornbread, 40)
    assert exact_40 > exact and shop_40 > shopping
    assert close(exact_40 / exact, 40 / 12, 1e-6)             # exact cost scales linearly

    # cost questions, several phrasings
    for q in ("How much does cornbread cost for 40 people?",
              "how much would the cornbread recipe cost for 40 guests",
              "what does cornbread cost for 40 servings",
              "how much does cornbread cost to feed 40 people",
              "cost of cornbread for 40 people"):
        out = answer_question(q)
        assert "Cornbread for 40 servings" in out, q
        assert "per serving" in out and "Shopping trip" in out, q
    assert "don't have" in answer_question("how much does pizza cost for 20 people")
    assert "at least 1" in answer_question("how much does chili cost for 0 people")
    assert "Heads up" in answer_question("how much does chili cost for 500 people")
    # a cost question must not be mistaken for an ingredient question
    assert "you need" not in answer_question("how much does chili cost for 40 people")

    # every recipe in the book can be fully priced
    for r in recipes:
        _, _, _, missing = recipe_cost(r, r["base_servings"])
        assert missing == [], f"{r['name']} has unpriced ingredients: {missing}"

    print("All tests passed.")


if __name__ == "__main__":
    if "--test" in sys.argv:
        run_tests()
    else:
        main()

