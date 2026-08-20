import argparse
import json
from tabulate import tabulate
from datetime import date
import calendar
import os
import csv

DATA_FILE = os.path.join(os.path.expanduser("~"), ".expense_tracker", "data.json")
DATA_DIR = os.path.dirname(DATA_FILE)
CSV_FILE = os.path.join(os.path.expanduser("~"), "expenses.csv")

def non_negative_value(number: str):
    try:
        number = float(number)
    except ValueError:
        raise argparse.ArgumentTypeError("Invalid argument. Program only accepts numbers.")
    
    if number < 0:
        raise argparse.ArgumentTypeError("The program does not accept negative values.")

    return number

def valid_month(number: str):
    try:
        number = int(number)
    except ValueError:
        raise argparse.ArgumentTypeError("Invalid argument. Program only accepts integer numbers.")

    if number > 12 or number <= 0:
        raise argparse.ArgumentTypeError("Expected a valid month (1-12)")

    return number

def load_expenses() -> dict:
    default = {"next_id": 1, "expenses": {}, "budgets": {}}

    if not os.path.exists(DATA_FILE):
        return default
    
    with open(DATA_FILE, 'r') as file:
        data = json.load(file)

    return data
    
def storage(data: dict) -> None:
    os.makedirs(DATA_DIR, exist_ok=True)

    with open(DATA_FILE, "w") as file:
        json.dump(data, file, indent=4)

def add(description: str, amount: float, category: str = None) -> int:
    expenses = load_expenses()
    expense_id = expenses["next_id"]
    expenses["expenses"][expense_id] = {
        "description": description.title(),
        "amount": round(amount, 2),
        "date": date.today().isoformat(),
        "category": category.title() if category else None
    }
    expenses["next_id"] += 1

    storage(expenses)
    return expense_id

def update(id: str, description: str = None, amount: float = None, category: str = None) -> str:
    expenses = load_expenses()

    if description is not None:
        expenses["expenses"][id]["description"] = description.title()

    if amount is not None:
        expenses["expenses"][id]["amount"] = round(amount, 2)
        month = date.fromisoformat(expenses["expenses"][id]["date"]).month
        month_summary = summary(month=month)
        bdg = expenses["budgets"].get(str(month))
        if bdg is not None and month_summary > bdg:
            print(f"You have exceeded the budget of month {calendar.month_name[month]}\nBudget: ${bdg:.2f}")

    if category is not None:
        expenses["expenses"][id]["category"] = category.title()

    storage(expenses)

    return id

def delete(id: str) -> str:
    expenses = load_expenses()
    expenses["expenses"].pop(id)
    storage(expenses)

    return id

def delete_all() -> str:
    expenses = load_expenses()
    if not expenses["expenses"]:
        return "No expenses found."
    expenses["expenses"].clear()
    storage(expenses)

    return "Deleted all expenses."

def display_expenses(category: str = None) -> None:
    expenses = load_expenses()
    if not expenses["expenses"]:
        return "No expenses found."
    for key in expenses["expenses"]:
        expenses["expenses"][key]["date"] = date.fromisoformat(expenses["expenses"][key]["date"])
    expenses_list = list()
    for key, value in expenses["expenses"].items():
        temp_dict = {
            "ID": key,
            "Date": value["date"],
            "Description": value["description"],
            "Amount": value["amount"],
            "Category": value.get("category") or "-"
        }
        expenses_list.append(temp_dict)

    if category is not None:
        table = [expense for expense in expenses_list if expense["Category"] == category.title()]

        if not table:
            return "No expenses found for this category."
        
        return tabulate(table, headers="keys", tablefmt="rst")

    return tabulate(expenses_list, headers="keys", tablefmt="rst")

def summary(month: int = None) -> float:
    expenses = load_expenses()

    for key in expenses["expenses"]:
        expenses["expenses"][key]["date"] = date.fromisoformat(expenses["expenses"][key]["date"])

    if month:
        total = sum([expenses["expenses"][key]["amount"] for key in expenses["expenses"] if expenses["expenses"][key]["date"].month == month and expenses["expenses"][key]["date"].year == date.today().year])
        return total

    total = sum([expenses["expenses"][key]["amount"]for key in expenses["expenses"]])

    return total

def category(id: str, label: str) -> str:
    data = load_expenses()
    data["expenses"][id]["category"] = label.title()
    storage(data)
    return id

def budget(month: int, budget_value: float) -> int:
    data = load_expenses()

    data["budgets"][month] = budget_value

    storage(data)

    return month

def to_csv() -> str:
    data = load_expenses()

    if not data["expenses"]:
        return "Do not have expenses yet."
    
    fields = ["ID", "Description", "Amount", "Date", "Category"]
    expenses = []
    for key, value in data["expenses"].items():
        expenses.append(
            {
                "ID": key,
                "Description": value["description"],
                "Amount": value["amount"],
                "Date": value["date"],
                "Category": value.get("category") or "-"
            }
        )
    with open(CSV_FILE, "w") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fields)
        writer.writeheader()
        writer.writerows(expenses)

    return "Expenses exported to CSV file"

def main():
    parser = argparse.ArgumentParser()
    subparser = parser.add_subparsers(dest="command", required=True)

    # Command add
    parser_add = subparser.add_parser("add", help="Add a new expense")
    parser_add.add_argument("--description", type=str, help="Expense Description", required=True)
    parser_add.add_argument("--amount", type=non_negative_value, help="Value of expense", required=True)
    parser_add.add_argument("--category", type=str ,help="Category of expense")

    # Command update
    parser_update = subparser.add_parser("update", help="Update an expense")
    parser_update.add_argument("--id", type=str, help="Expense ID", required=True)
    parser_update.add_argument("--description", type=str, help="Update description of expense")
    parser_update.add_argument("--amount", type=non_negative_value, help="Update amount of expense")
    parser_update.add_argument("--category", type=str, help="Update category of expense")

    # Command delete
    parser_delete = subparser.add_parser("delete", help="Delete an expense")
    group = parser_delete.add_mutually_exclusive_group(required=True)
    group.add_argument("--id", type=str, help="Expense ID")
    group.add_argument("--all", action="store_true", help="Delete all expenses")

    # Command list
    parser_list = subparser.add_parser("list", help="Display all expenses")
    parser_list.add_argument("--category", help="Display expenses of specified category")

    # Command summary
    parser_summary = subparser.add_parser("summary", help="Show total of all expenses")
    parser_summary.add_argument("--month", type=valid_month, help="Show total of expenses in specific month")

    # Command category
    parser_category = subparser.add_parser("category", help="Add a specified category for an expense")
    parser_category.add_argument("--id", type=str, help="Expense ID", required=True)
    parser_category.add_argument("-c", type=str, help="Category label", required=True)

    # Command budget
    parser_budget = subparser.add_parser("budget", help="Set a budget for a month")
    parser_budget.add_argument("--month", type=valid_month, help="Month", required=True)
    parser_budget.add_argument("--value", type=non_negative_value, help="Budget value", required=True)

    # Command csv
    parser_csv = subparser.add_parser("csv", help="Export expenses to a CSV file.")

    args = parser.parse_args()

    if args.command == "add":
        expense_id = add(args.description, args.amount, args.category)
        print(f"Expense added successfully (ID: {expense_id})")

        month_summary = summary(date.today().month)
        bdg = load_expenses()["budgets"].get(str(date.today().month))

        if bdg is not None and month_summary > bdg:
            print(f"You have exceeded the budget of month {calendar.month_name[date.today().month]}. \nBudget: ${bdg:.2f}")

    elif args.command == "update":
        try:
            expense_id = update(args.id, args.description, args.amount, args.category)
            print(f"Expense updated successfully (ID: {expense_id})")
        except KeyError:
            print(f"Expense with ID: {args.id} does not exist.")
    elif args.command == "delete":
        if args.all:
            message = delete_all()
            print(message)
        else:
            try:
                expense_id = delete(args.id)
                print(f"Expense deleted successfully (ID: {expense_id})")
            except KeyError:
                print(f"Expense with ID: {args.id} does not exist.")
    elif args.command == "list":
        print(display_expenses(args.category))
    elif args.command == "summary":
        total = summary(args.month)
        if args.month is not None:
            print(f"Total expenses for {calendar.month_name[args.month]}: ${total:.2f}")
        else:
            print(f"Total expenses: ${total:.2f}")
    elif args.command == "category":
        try:
            expense_id = category(args.id, args.c)
            print(f"Category added successfully (ID: {expense_id})")
        except KeyError:
            print(f"Expense with ID: {args.id} does not exist.")
    elif args.command == "budget":
        month = budget(args.month, args.value)
        print(f"Budget added to {calendar.month_name[month]} successfully.")
    elif args.command == "csv":
        print(to_csv())

if __name__ == "__main__":
    main()