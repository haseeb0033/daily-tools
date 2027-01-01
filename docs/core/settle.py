"""Split shared expenses equally and print who should pay whom."""
import argparse
import json
import re
from collections import defaultdict
from pathlib import Path


def settle(expenses):
    if not isinstance(expenses, list) or not expenses:
        raise ValueError("Expected a nonempty list of expenses")
    balances = defaultdict(int)
    for number, item in enumerate(expenses, 1):
        if not isinstance(item, dict) or set(item) != {"payer", "amount", "for"}:
            raise ValueError(f"Expense {number} needs exactly payer, amount and for")
        payer, amount, people = item["payer"], item["amount"], item["for"]
        if not isinstance(people, list) or not people:
            raise ValueError(f"Expense {number} needs participants")
        if any(not isinstance(p, str) or not p.isprintable() or not p.strip()
               or p != p.strip() for p in [payer, *people]):
            raise ValueError(f"Expense {number} has an invalid name")
        if len(set(people)) != len(people):
            raise ValueError(f"Expense {number} repeats a participant")
        if not isinstance(amount, str) or not re.fullmatch(r"[0-9]{1,12}\.[0-9]{2}", amount):
            raise ValueError(f"Expense {number} needs a quoted amount like 12.50")
        cents = int(amount.replace(".", ""))
        if not cents:
            raise ValueError(f"Expense {number} must be positive")
        balances[payer] += cents
        share, extra = divmod(cents, len(people))
        for i, person in enumerate(people):
            balances[person] -= share + (i < extra)

    # Settle net positions so reciprocal purchases cancel automatically.
    debtors = sorted((-v, p) for p, v in balances.items() if v < 0)
    creditors = sorted((v, p) for p, v in balances.items() if v > 0)
    payments = []
    while debtors:
        debt, sender = debtors.pop()
        credit, receiver = creditors.pop()
        paid = min(debt, credit)
        payments.append((sender, receiver, paid))
        if debt > paid:
            debtors.append((debt - paid, sender))
        if credit > paid:
            creditors.append((credit - paid, receiver))
    return payments


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        payments = settle(json.loads(args.file.read_text(encoding="utf-8")))
    except (ValueError, OSError) as error:
        parser.error(str(error))
    if not payments:
        print("All settled")
    for sender, receiver, cents in payments:
        print(f"{sender} -> {receiver}  {cents // 100}.{cents % 100:02d}")


if __name__ == "__main__":
    main()
