import unittest
from datetime import datetime
from xml.etree.ElementTree import fromstring

from feed_task import build_yml, CATEGORIES, PRODUCTS


class TestBuildYml(unittest.TestCase):
    def setUp(self):
        """Подготовка данных перед каждым тестом."""
        self.generated_at = datetime(2026, 6, 18, 12, 0)
        self.result = build_yml(PRODUCTS, CATEGORIES, self.generated_at)

    def test_parses_as_valid_xml(self):
        """Результат — валидный XML с корневым тегом <yml_catalog>."""
        tree = fromstring(self.result)
        self.assertEqual(tree.tag, "yml_catalog")

    def test_products_101_102_107_present(self):
        """В фиде присутствуют товары 101, 102, 107."""
        tree = fromstring(self.result)
        offer_ids = {o.get("id") for o in tree.findall(".//offer")}
        self.assertEqual(offer_ids, {"101", "102", "107"})

    def test_products_103_104_105_106_excluded(self):
        """Товары 103, 104, 105, 106 исключены из фида."""
        tree = fromstring(self.result)
        offer_ids = {o.get("id") for o in tree.findall(".//offer")}
        self.assertNotIn("103", offer_ids)
        self.assertNotIn("104", offer_ids)
        self.assertNotIn("105", offer_ids)
        self.assertNotIn("106", offer_ids)

    def test_categories_no_duplicates(self):
        """Категории 1 и 2 выводятся без дубликатов."""
        tree = fromstring(self.result)
        cat_ids = [c.get("id") for c in tree.findall(".//categories/category")]
        self.assertEqual(cat_ids, ["1", "2"])

    def test_categories_only_referenced_by_filtered(self):
        """Неактивная категория 3 отсутствует в фиде."""
        tree = fromstring(self.result)
        cat_ids = {c.get("id") for c in tree.findall(".//categories/category")}
        self.assertNotIn("3", cat_ids)

    def test_products_sorted_by_id(self):
        """Товары отсортированы по id по возрастанию."""
        tree = fromstring(self.result)
        ids = [int(o.get("id")) for o in tree.findall(".//offer")]
        self.assertEqual(ids, sorted(ids))

    def test_available_is_string_true_or_false(self):
        """Атрибут available принимает только строки 'true' или 'false'."""
        tree = fromstring(self.result)
        for offer in tree.findall(".//offer"):
            avail = offer.get("available")
            self.assertIn(avail, ("true", "false"))

    def test_available_true_when_stock_positive(self):
        """available='true' при stock > 0, иначе 'false'."""
        tree = fromstring(self.result)
        for offer in tree.findall(".//offer"):
            oid = offer.get("id")
            expected = "true" if oid in ("101", "107") else "false"
            self.assertEqual(offer.get("available"), expected, msg=f"offer {oid}")

    def test_price_with_point_and_two_decimals(self):
        """Цена содержит точку и ровно два знака после запятой."""
        tree = fromstring(self.result)
        for offer in tree.findall(".//offer"):
            price = offer.find("price").text
            self.assertRegex(price, r"^\d+\.\d{2}$")

    def test_oldprice_only_for_product_101(self):
        """<oldprice> присутствует только у товара 101."""
        tree = fromstring(self.result)
        for offer in tree.findall(".//offer"):
            oid = offer.get("id")
            oldprice = offer.find("oldprice")
            if oid == "101":
                self.assertIsNotNone(oldprice)
                self.assertEqual(oldprice.text, "590.00")
            else:
                self.assertIsNone(oldprice, msg=f"offer {oid} should not have oldprice")

    def test_special_chars_escaped(self):
        """Спецсимволы в названии товара корректно декодируются парсером."""
        tree = fromstring(self.result)
        for offer in tree.findall(".//offer"):
            oid = offer.get("id")
            if oid == "101":
                name = offer.find("name").text
                self.assertIn("Лес", name)
                self.assertIn("травы", name)
                self.assertIn("сбор №1", name)

    def test_raw_xml_has_escaped_quotes(self):
        """В сыром XML кавычки экранированы как &quot;."""
        self.assertIn("&quot;", self.result)

    def test_raw_xml_has_escaped_ampersand(self):
        """В сыром XML амперсанд экранирован как &amp;."""
        self.assertIn("&amp;", self.result)

    def test_raw_xml_has_escaped_lt(self):
        """В сыром XML < экранирован как &lt;."""
        self.assertIn("&lt;", self.result)

    def test_empty_description_omitted(self):
        """Пустое описание у товара 107 не выводится."""
        tree = fromstring(self.result)
        for offer in tree.findall(".//offer"):
            oid = offer.get("id")
            desc = offer.find("description")
            if oid == "107":
                self.assertIsNone(desc)
            else:
                self.assertIsNotNone(desc)

    def test_date_format(self):
        """Дата генерации в формате YYYY-MM-DD hh:mm."""
        self.assertIn('date="2026-06-18 12:00"', self.result)

    def test_no_oldprice_when_old_price_not_greater(self):
        """У товара 102 oldprice отсутствует (old_price < price)."""
        tree = fromstring(self.result)
        offer_102 = tree.find('.//offer[@id="102"]')
        self.assertIsNone(offer_102.find("oldprice"))


if __name__ == "__main__":
    unittest.main()
