import csv
import html
from pathlib import Path


ROOT = Path(__file__).resolve().parent
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}
PAYMENT_URL = "https://donate.stream/anahart"

INVENTORIES = {
    "chuvashia": {
        "csv": "DATA_CHUVASHIA.csv",
        "title": "На складе",
        "groups": [
            ("XS до 1990р", "data_chuvashia_xs.html", {"XS"}),
            ("S-M от 3990 до 5990", "data_chuvashia_s_m.html", {"S", "M"}),
            ("L-XXL от 6450 до 30тр", "data_chuvashia_l_xxl.html", {"L", "XL", "XXL"}),
        ],
    },
    "saint": {
        "csv": "DATA_SAINT.csv",
        "title": "В Санкт-Петербурге",
        "groups": [
            ("XS до 1990р", "data_saint_xs.html", {"XS"}),
            ("S-M от 3990 до 5990", "data_saint_s_m.html", {"S", "M"}),
        ],
    },
    "moscow": {
        "csv": "DATA_MOSCOW.csv",
        "title": "В Москве",
        "groups": [
            ("XS до 1990р", "data_moscow_xs.html", {"XS"}),
            ("S-M от 3990 до 5990", "data_moscow_s_m.html", {"S", "M"}),
            ("L-XXL от 6450 до 30тр", "data_moscow_l_xxl.html", {"L", "XL", "XXL"}),
        ],
    },
}

PAGE_CSS = """
  <style>
    .u-body {
      font-family: Roboto, sans-serif;
    }
    .menu-grid {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 10px;
      padding: 30px 16px;
    }
    .menu-grid h1,
    .product-info h2,
    .inventory h1 {
      margin: 0 0 24px;
      text-align: center;
      font-family: Roboto, sans-serif;
      font-size: 24px;
      font-weight: 400;
      line-height: 1.1;
    }
    .menu-card {
      box-sizing: border-box;
      width: min(560px, 100%);
      min-height: 60px;
      border: 1px solid #ccc;
      border-radius: 10px;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 12px 20px;
      text-align: center;
    }
    .menu-card a {
      color: inherit;
      text-decoration: none;
      font-family: Roboto, sans-serif;
      font-size: 14px;
      font-weight: 400;
    }
    .inventory {
      max-width: 1120px;
      margin: 0 auto;
      padding: 20px 16px;
    }
    .product-card {
      display: grid;
      grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
      gap: 28px;
      align-items: center;
      padding: 28px 0;
      border-bottom: 1px solid #ccc;
    }
    .product-gallery {
      display: flex;
      gap: 12px;
      overflow-x: auto;
      scroll-snap-type: x mandatory;
    }
    .product-gallery figure {
      flex: 0 0 100%;
      margin: 0;
      scroll-snap-align: center;
    }
    .product-gallery img {
      display: block;
      width: 100%;
      max-height: 480px;
      object-fit: contain;
    }
    .product-info {
      text-align: center;
    }
    .product-info p,
    .payment-button {
      font-family: Roboto, sans-serif;
      font-size: 14px;
      font-weight: 400;
    }
    .product-description {
      text-align: left;
      white-space: pre-line;
    }
    .payment-button {
      display: inline-block;
      margin-top: 12px;
      padding: 10px 24px;
      border-radius: 100px;
      background: #478ac9;
      color: #fff;
      text-decoration: none;
    }
    @media (max-width: 700px) {
      .product-card {
        grid-template-columns: 1fr;
        gap: 16px;
      }
    }
  </style>
"""


def escape(value):
    return html.escape(value or "", quote=True)


def make_page(title, content, header, footer):
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{escape(title)} — ANAHART</title>
  <link href="nicepage.css" media="screen" rel="stylesheet">
  <link href="index.css" media="screen" rel="stylesheet">
  <link href="https://fonts.googleapis.com/css?family=Roboto:400,500,700" rel="stylesheet">
  <script class="u-script" defer src="jquery.js" type="text/javascript"></script>
  <script class="u-script" defer src="nicepage.js" type="text/javascript"></script>
  <link href="images/favicon.jpeg" rel="icon">
{PAGE_CSS}
</head>
<body class="u-body u-xl-mode" data-lang="ru" data-path-to-root="./">
{header}
{content}
{footer}
</body>
</html>
"""


def menu_content(title, links):
    cards = "\n".join(
        f"""    <div class="menu-card">
      <a href="{escape(path)}">{escape(label)}</a>
    </div>"""
        for label, path in links
    )
    return f"""<main class="menu-grid">
  <h1>{escape(title)}</h1>
{cards}
</main>"""


def read_inventory(csv_path):
    required_columns = {
        "id",
        "name",
        "title",
        "dimentions",
        "size",
        "quantity",
        "price",
        "descriptions",
    }
    rows = []
    with csv_path.open(newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)
        if reader.fieldnames is None:
            raise ValueError(f"{csv_path.name} has no CSV header")
        reader.fieldnames = [field.strip().lower() for field in reader.fieldnames]
        missing = required_columns.difference(reader.fieldnames)
        if missing:
            raise ValueError(
                f"{csv_path.name} is missing columns: {', '.join(sorted(missing))}"
            )
        for row in reader:
            normalized = {
                key.strip().lower(): (value or "").strip()
                for key, value in row.items()
                if key is not None
            }
            if normalized.get("id") and normalized.get("name"):
                rows.append(normalized)
    return rows


def product_images(name):
    folder = ROOT / "images" / name
    if not folder.is_dir():
        print(f"Warning: image folder not found for {name}; using placeholder.")
        return ["images/placeholder.jpg"]

    images = sorted(
        image
        for image in folder.iterdir()
        if image.is_file() and image.suffix.lower() in IMAGE_EXTENSIONS
    )
    main_image = next(
        (image for image in images if image.name.lower() in {"main.jpg", "main.jpeg"}),
        None,
    )
    if main_image:
        images.remove(main_image)
        images.insert(0, main_image)
    elif images:
        images.insert(0, images.pop(0))

    if not images:
        print(f"Warning: no images found for {name}; using placeholder.")
        return ["images/placeholder.jpg"]
    return [
        image.relative_to(ROOT).as_posix()
        for image in images[:8]
    ]


def product_block(row, used_ids):
    product_id = row["id"]
    occurrence = used_ids.get(product_id, 0) + 1
    used_ids[product_id] = occurrence
    block_id = product_id if occurrence == 1 else f"{product_id}-{occurrence}"
    images = "\n".join(
        f'      <figure><img src="{escape(image_path)}" alt="{escape(row["title"])}"></figure>'
        for image_path in product_images(row["name"])
    )
    description = escape(row["descriptions"])

    return f"""<section class="product-card" id="{escape(block_id)}">
  <div class="product-gallery" aria-label="Фотографии: {escape(row["title"])}">
{images}
  </div>
  <div class="product-info">
    <h2>{escape(row["title"])}</h2>
    <p class="product-description">{description}</p>
    <p>В НАЛИЧИИ: {escape(row["quantity"])}шт.</p>
    <p>{escape(row["size"])} - {escape(row["dimentions"])} - за {escape(row["price"])}р. за шт.</p>
    <a class="payment-button" href="{PAYMENT_URL}">Оплатить</a>
  </div>
</section>"""


def inventory_content(title, rows):
    if not rows:
        return f'<main class="inventory"><h1>{escape(title)}</h1><p>Сейчас товаров в этой категории нет.</p></main>'
    used_ids = {}
    products = "\n".join(product_block(row, used_ids) for row in rows)
    return f'<main class="inventory" aria-label="{escape(title)}">\n{products}\n</main>'


def write_page(filename, title, content, header, footer):
    output_path = ROOT / filename
    output_path.write_text(
        make_page(title, content, header, footer),
        encoding="utf-8",
    )
    print(f"Created {filename}")


def main():
    header = (ROOT / "header.txt").read_text(encoding="utf-8").strip()
    footer = (ROOT / "footer.txt").read_text(encoding="utf-8").strip()

    locations = [
        ("НА СКЛАДЕ", "data_chuvashia.html"),
        ("В САНКТ-ПЕТЕРБУРГЕ", "data_saint.html"),
        ("В МОСКВЕ", "data_moscow.html"),
    ]
    write_page(
        "data.html",
        "Наличие полотен",
        menu_content("Наличие полотен", locations),
        header,
        footer,
    )

    for key, inventory in INVENTORIES.items():
        rows = read_inventory(ROOT / inventory["csv"])
        menu_links = [
            (label, filename)
            for label, filename, _ in inventory["groups"]
        ]
        write_page(
            f"data_{key}.html",
            inventory["title"],
            menu_content(inventory["title"], menu_links),
            header,
            footer,
        )

        for label, filename, sizes in inventory["groups"]:
            matching_rows = [
                row
                for row in rows
                if row["size"].upper() in sizes
            ]
            write_page(
                filename,
                f'{inventory["title"]} — {label}',
                inventory_content(label, matching_rows),
                header,
                footer,
            )


if __name__ == "__main__":
    main()