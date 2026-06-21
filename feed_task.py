from datetime import datetime
from typing import Dict, List, Optional, Set, TypedDict
from xml.etree.ElementTree import Element, SubElement, tostring


class CategoryDict(TypedDict):
    id: int
    name: str
    is_active: bool


class ProductDict(TypedDict):
    id: int
    name: str
    slug: str
    category_id: int
    price: str
    old_price: Optional[str]
    stock: int
    description: str
    image_url: Optional[str]
    is_active: bool


def _escape_quotes_in_text(xml_str: str) -> str:
    result: List[str] = []
    in_tag: bool = False
    for ch in xml_str:
        if ch == '<':
            in_tag = True
            result.append(ch)
        elif ch == '>':
            in_tag = False
            result.append(ch)
        elif ch == '"' and not in_tag:
            result.append('&quot;')
        else:
            result.append(ch)
    return ''.join(result)


CATEGORIES: List[CategoryDict] = [
    {
        "id": 1,
        "name": "Чай",
        "is_active": True,
    },
    {
        "id": 2,
        "name": "Посуда",
        "is_active": True,
    },
    {
        "id": 3,
        "name": "Подарочные наборы",
        "is_active": False,
    },
]

PRODUCTS: List[ProductDict] = [
    {
        "id": 101,
        "name": 'Чай "Лес & травы" <сбор №1>',
        "slug": "les-i-travy",
        "category_id": 1,
        "price": "490.00",
        "old_price": "590.00",
        "stock": 12,
        "description": "Вкус: мята & чабрец > классический чай",
        "image_url": "https://example.test/media/tea-101.jpg",
        "is_active": True,
    },
    {
        "id": 102,
        "name": "Чайник стеклянный",
        "slug": "glass-teapot",
        "category_id": 2,
        "price": "1500.00",
        "old_price": "1400.00",
        "stock": 0,
        "description": "Стеклянный чайник объёмом 800 мл",
        "image_url": "https://example.test/media/teapot-102.jpg",
        "is_active": True,
    },
    {
        "id": 103,
        "name": "Скрытый товар",
        "slug": "hidden-product",
        "category_id": 1,
        "price": "350.00",
        "old_price": None,
        "stock": 5,
        "description": "Товар отключён администратором",
        "image_url": "https://example.test/media/product-103.jpg",
        "is_active": False,
    },
    {
        "id": 104,
        "name": "Пробник чая",
        "slug": "tea-sample",
        "category_id": 1,
        "price": "0.00",
        "old_price": None,
        "stock": 30,
        "description": "Бесплатный пробник",
        "image_url": "https://example.test/media/product-104.jpg",
        "is_active": True,
    },
    {
        "id": 105,
        "name": "Чашка фарфоровая",
        "slug": "porcelain-cup",
        "category_id": 2,
        "price": "700.00",
        "old_price": "900.00",
        "stock": 4,
        "description": "Фарфоровая чашка",
        "image_url": None,
        "is_active": True,
    },
    {
        "id": 106,
        "name": "Подарочный набор",
        "slug": "gift-set",
        "category_id": 3,
        "price": "2500.00",
        "old_price": "3000.00",
        "stock": 2,
        "description": "Товар находится в неактивной категории",
        "image_url": "https://example.test/media/product-106.jpg",
        "is_active": True,
    },
    {
        "id": 107,
        "name": "Чай улун молочный",
        "slug": "milk-oolong",
        "category_id": 1,
        "price": "700.50",
        "old_price": None,
        "stock": 3,
        "description": "",
        "image_url": "https://example.test/media/product-107.jpg",
        "is_active": True,
    },
]


def build_yml(
    products: List[ProductDict],
    categories: List[CategoryDict],
    generated_at: datetime,
) -> str:
    # Форматирование даты генерации в YYYY-MM-DD hh:mm
    date_str: str = generated_at.strftime("%Y-%m-%d %H:%M")

    # Множество ID активных категорий
    active_category_ids: Set[int] = {c["id"] for c in categories if c.get("is_active")}

    # Фильтрация товаров: только активные, с изображением, ценой > 0 и активной категорией
    filtered: List[ProductDict] = []
    for p in products:
        if not p.get("is_active"):
            continue
        if not p.get("image_url"):
            continue
        if not p.get("price") or float(p["price"]) <= 0:
            continue
        if p["category_id"] not in active_category_ids:
            continue
        filtered.append(p)

    # Сортировка товаров по id
    filtered.sort(key=lambda p: p["id"])

    # Сбор уникальных ID категорий отфильтрованных товаров (порядок сохраняется)
    seen_cat_ids: Set[int] = set()
    ordered_cat_ids: List[int] = []
    for p in filtered:
        cid: int = p["category_id"]
        if cid not in seen_cat_ids:
            seen_cat_ids.add(cid)
            ordered_cat_ids.append(cid)

    # Словарь для быстрого поиска категории по id
    cat_lookup: Dict[int, CategoryDict] = {c["id"]: c for c in categories}

    # Корневой элемент <yml_catalog>
    catalog: Element = Element("yml_catalog")
    catalog.set("date", date_str)

    # <shop>
    shop: Element = SubElement(catalog, "shop")

    # Информация о магазине
    SubElement(shop, "name").text = "Test Shop"
    SubElement(shop, "company").text = "Test Company"
    SubElement(shop, "url").text = "https://example.test"

    # <currencies>
    currencies: Element = SubElement(shop, "currencies")
    currency: Element = SubElement(currencies, "currency")
    currency.set("id", "RUB")
    currency.set("rate", "1")

    # <categories> — только категории отфильтрованных товаров, без дубликатов
    categories_elem: Element = SubElement(shop, "categories")
    for cid in ordered_cat_ids:
        cat: CategoryDict = cat_lookup[cid]
        cat_elem: Element = SubElement(categories_elem, "category")
        cat_elem.set("id", str(cid))
        cat_elem.text = cat["name"]

    # <offers>
    offers: Element = SubElement(shop, "offers")
    for p in filtered:
        # <offer> с id и признаком наличия
        offer: Element = SubElement(offers, "offer")
        offer.set("id", str(p["id"]))
        offer.set("available", "true" if p["stock"] > 0 else "false")

        # <url> — ссылка на товар
        url: Element = SubElement(offer, "url")
        url.text = f'https://example.test/products/{p["slug"]}/'

        # <price> — цена с точкой и двумя знаками после запятой
        price_val: float = float(p["price"])
        SubElement(offer, "price").text = f"{price_val:.2f}"

        # <oldprice> — только если старая цена больше текущей
        if p.get("old_price") is not None:
            old_price_val: float = float(p["old_price"])
            if old_price_val > price_val > 0:
                SubElement(offer, "oldprice").text = f"{old_price_val:.2f}"

        # Валюта, категория, изображение, название
        SubElement(offer, "currencyId").text = "RUB"
        SubElement(offer, "categoryId").text = str(p["category_id"])
        SubElement(offer, "picture").text = p["image_url"]
        SubElement(offer, "name").text = p["name"]

        # <description> — опускается, если строка пустая
        if p.get("description"):
            SubElement(offer, "description").text = p["description"]

    # Сериализация в строку с XML-декларацией
    xml_str: str = '<?xml version="1.0" encoding="UTF-8"?>\n'
    xml_str += tostring(catalog, encoding="unicode")
    # Дополнительное экранирование кавычек в текстовых узлах
    xml_str = _escape_quotes_in_text(xml_str)
    return xml_str


if __name__ == "__main__":
    result = build_yml(
        products=PRODUCTS,
        categories=CATEGORIES,
        generated_at=datetime(2026, 6, 18, 12, 0),
    )
    print(result)
