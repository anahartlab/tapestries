import csv
from pathlib import Path


products_file = Path(__file__).resolve().parent / "DATA_SAINT.csv"

with open(products_file, "r", encoding="utf-8-sig", newline="") as file:
    rows = list(csv.reader(file))

if not rows:
    raise ValueError(f"{products_file.name} is empty")

header = rows[0]
required_columns = ("ID", "NAME", "SIZE")
missing_columns = [column for column in required_columns if column not in header]
if missing_columns:
    raise ValueError(
        f"Missing required columns in {products_file.name}: "
        + ", ".join(missing_columns)
    )

id_index = header.index("ID")
name_index = header.index("NAME")
size_index = header.index("SIZE")

for row_number, row in enumerate(rows[1:], start=2):
    if not any(value.strip() for value in row):
        continue

    name = row[name_index].strip() if name_index < len(row) else ""
    size = row[size_index].strip() if size_index < len(row) else ""
    if not name or not size:
        raise ValueError(
            f"Row {row_number} in {products_file.name} must have both NAME and SIZE"
        )

    name_prefix = "".join(character for character in name if character.isalpha())[:4]
    row[id_index] = f"{name_prefix}_{size}_stc".lower()

with open(products_file, "w", encoding="utf-8-sig", newline="") as file:
    csv.writer(file).writerows(rows)

print(f"ID обновлены в {products_file.name}")
