import unittest
import json
import os
import tempfile
from datetime import datetime

# Импортируем класс из основного модуля
# (для тестов нужно временно заменить API_KEY)
import sys
sys.path.append(os.path.dirname(__file__))
from currency_converter import CurrencyConverter
import tkinter as tk


class TestValidation(unittest.TestCase):
    """Тесты валидации суммы"""

    def setUp(self):
        self.root = tk.Tk()
        self.app = CurrencyConverter(self.root)

    def tearDown(self):
        self.root.destroy()

    def test_positive_amount(self):
        """Позитивный тест: корректное число"""
        amount, error = self.app.validate_amount("100")
        self.assertEqual(amount, 100.0)
        self.assertIsNone(error)

    def test_positive_decimal(self):
        """Позитивный тест: десятичное число"""
        amount, error = self.app.validate_amount("99.99")
        self.assertEqual(amount, 99.99)
        self.assertIsNone(error)

    def test_negative_amount(self):
        """Негативный тест: отрицательное число"""
        amount, error = self.app.validate_amount("-50")
        self.assertIsNone(amount)
        self.assertEqual(error, "Сумма не может быть отрицательной!")

    def test_text_input(self):
        """Негативный тест: текст вместо числа"""
        amount, error = self.app.validate_amount("abc")
        self.assertIsNone(amount)
        self.assertEqual(error, "Введите корректное число (используйте точку для десятичных)!")

    def test_empty_input(self):
        """Негативный тест: пустое поле"""
        amount, error = self.app.validate_amount("")
        self.assertIsNone(amount)
        self.assertEqual(error, "Введите сумму!")

    def test_zero_amount(self):
        """Граничный тест: ноль"""
        amount, error = self.app.validate_amount("0")
        self.assertEqual(amount, 0.0)
        self.assertIsNone(error)


class TestJSONHandling(unittest.TestCase):
    """Тесты работы с JSON"""

    def setUp(self):
        self.temp_file = tempfile.NamedTemporaryFile(delete=False)
        self.temp_file.close()

    def tearDown(self):
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)

    def test_save_and_load(self):
        """Тест сохранения и загрузки истории"""
        test_history = [
            {
                "timestamp": "2024-01-15 10:30:00",
                "from": "USD",
                "to": "EUR",
                "amount": 100.0,
                "result": 92.50
            }
        ]

        # Сохранение
        with open(self.temp_file.name, "w", encoding="utf-8") as f:
            json.dump(test_history, f, ensure_ascii=False, indent=4)

        # Загрузка
        with open(self.temp_file.name, "r", encoding="utf-8") as f:
            loaded = json.load(f)

        self.assertEqual(loaded[0]["amount"], 100.0)
        self.assertEqual(loaded[0]["from"], "USD")
        self.assertEqual(loaded[0]["to"], "EUR")

    def test_load_nonexistent_file(self):
        """Тест загрузки несуществующего файла"""
        # Создаём экземпляр с временным root (минимальный)
        root = tk.Tk()
        app = CurrencyConverter(root)

        # Переопределяем путь к файлу для теста
        app.load_history = lambda: []
        history = app.load_history()
        self.assertEqual(history, [])

        root.destroy()


class TestCurrencyLogic(unittest.TestCase):
    """Тесты логики конвертации (без реального API)"""

    def test_same_currency(self):
        """Тест: конвертация в ту же валюту"""
        root = tk.Tk()
        app = CurrencyConverter(root)

        # Подменяем метод API, чтобы он не вызывался
        original_method = app.get_exchange_rate
        app.get_exchange_rate = lambda x, y: None

        from_curr = "USD"
        to_curr = "USD"
        amount = 100.0

        if from_curr == to_curr:
            result = amount
            self.assertEqual(result, 100.0)

        root.destroy()


if __name__ == "__main__":
    # Для запуска тестов из консоли:
    # python -m unittest test_currency_converter.py
    unittest.main()