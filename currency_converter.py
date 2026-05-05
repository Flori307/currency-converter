import tkinter as tk
from tkinter import messagebox, ttk
import json
import requests
from datetime import datetime


API_KEY = "43ce21dad11c1b3f7e66091c"

BASE_URL = f"https://v6.exchangerate-api.com/v6/{API_KEY}/latest/"

# Список популярных валют
CURRENCIES = ["USD", "EUR", "GBP", "JPY", "CNY", "RUB", "CAD", "AUD", "CHF", "INR"]

# ==================== ОСНОВНОЙ КЛАСС ====================
class CurrencyConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("💱 Конвертер валют")
        self.root.geometry("500x500")
        self.root.resizable(False, False)
        self.root.configure(bg="#2c3e50")

        self.history = self.load_history()

        self.create_widgets()
        self.update_history_listbox()

    # -------------------- РАБОТА С JSON --------------------
    def load_history(self):
        """Загрузка истории из history.json"""
        try:
            with open("history.json", "r", encoding="utf-8") as file:
                return json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def save_history(self):
        """Сохранение истории в history.json"""
        with open("history.json", "w", encoding="utf-8") as file:
            json.dump(self.history, file, ensure_ascii=False, indent=4)

    def add_to_history(self, from_curr, to_curr, amount, result):
        """Добавление записи в историю"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        record = {
            "timestamp": timestamp,
            "from": from_curr,
            "to": to_curr,
            "amount": amount,
            "result": result
        }
        self.history.append(record)
        self.save_history()
        self.update_history_listbox()

    # -------------------- API --------------------
    def get_exchange_rate(self, from_currency, to_currency):
        """Получение курса валют из API"""
        # Проверка API-ключа
        if API_KEY == "ВАШ_API_КЛЮЧ":
            messagebox.showerror(
                "Ошибка API",
                "Не указан API-ключ!\n\n"
                "1. Перейдите на https://www.exchangerate-api.com/\n"
                "2. Нажмите 'Get Free Key'\n"
                "3. Скопируйте ключ и вставьте в код\n"
                "4. Замените 'ВАШ_API_КЛЮЧ' на ваш ключ"
            )
            return None

        try:
            url = BASE_URL + from_currency
            response = requests.get(url, timeout=10)
            data = response.json()

            if data["result"] == "success":
                return data["conversion_rates"].get(to_currency)
            else:
                error_msg = data.get("error-type", "Неизвестная ошибка")
                messagebox.showerror("Ошибка API", f"Ошибка: {error_msg}")
                return None

        except requests.exceptions.ConnectionError:
            messagebox.showerror("Ошибка", "Нет подключения к интернету!")
            return None
        except requests.exceptions.Timeout:
            messagebox.showerror("Ошибка", "Превышено время ожидания API!")
            return None
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка API: {str(e)}")
            return None

    # -------------------- ВАЛИДАЦИЯ --------------------
    def validate_amount(self, amount_str):
        """Проверка корректности введённой суммы"""
        if not amount_str:
            return None, "Введите сумму!"
        try:
            amount = float(amount_str)
            if amount < 0:
                return None, "Сумма не может быть отрицательной!"
            return amount, None
        except ValueError:
            return None, "Введите корректное число (используйте точку для десятичных)!"

    # -------------------- КОНВЕРТАЦИЯ --------------------
    def convert(self):
        """Основная функция конвертации"""
        from_curr = self.from_currency.get()
        to_curr = self.to_currency.get()
        amount_str = self.amount_entry.get().strip()

        # Валидация суммы
        amount, error = self.validate_amount(amount_str)
        if error:
            messagebox.showerror("Ошибка ввода", error)
            return

        # Конвертация
        if from_curr == to_curr:
            result = amount
            result_text = f"{amount:.2f} {to_curr}"
            rate_info = " (одинаковая валюта)"
        else:
            rate = self.get_exchange_rate(from_curr, to_curr)
            if rate is None:
                return
            result = amount * rate
            result_text = f"{result:.2f} {to_curr}"
            rate_info = f" (курс: 1 {from_curr} = {rate:.4f} {to_curr})"

        # Обновление интерфейса
        self.result_label.config(text=f"Результат: {result_text}", fg="#27ae60")
        self.rate_label.config(text=rate_info, fg="#7f8c8d")

        # Добавление в историю
        self.add_to_history(from_curr, to_curr, amount, result)

    # -------------------- ДОПОЛНИТЕЛЬНЫЕ ФУНКЦИИ --------------------
    def clear_history(self):
        """Очистка истории (с подтверждением)"""
        if self.history:
            if messagebox.askyesno("Подтверждение", "Очистить всю историю?"):
                self.history = []
                self.save_history()
                self.update_history_listbox()
                messagebox.showinfo("Готово", "История очищена")

    def swap_currencies(self):
        """Поменять валюты местами"""
        from_curr = self.from_currency.get()
        to_curr = self.to_currency.get()
        self.from_currency.set(to_curr)
        self.to_currency.set(from_curr)

    # -------------------- ИНТЕРФЕЙС --------------------
    def create_widgets(self):
        """Создание всех виджетов интерфейса"""
        # Заголовок
        title = tk.Label(
            self.root, text="💱 Конвертер валют",
            font=("Arial", 16, "bold"), bg="#2c3e50", fg="white"
        )
        title.pack(pady=15)

        # Рамка для выбора валют
        currency_frame = tk.Frame(self.root, bg="#2c3e50")
        currency_frame.pack(pady=10)

        # Из:
        tk.Label(currency_frame, text="Из:", font=("Arial", 11),
                 bg="#2c3e50", fg="white").grid(row=0, column=0, padx=5)
        self.from_currency = ttk.Combobox(currency_frame, values=CURRENCIES,
                                          font=("Arial", 11), width=10, state="readonly")
        self.from_currency.grid(row=0, column=1, padx=5)
        self.from_currency.set("USD")

        # Кнопка "⇄" для обмена валют
        swap_btn = tk.Button(
            currency_frame, text="⇄", font=("Arial", 11, "bold"),
            bg="#3498db", fg="white", width=3, cursor="hand2",
            command=self.swap_currencies
        )
        swap_btn.grid(row=0, column=2, padx=5)

        # В:
        tk.Label(currency_frame, text="В:", font=("Arial", 11),
                 bg="#2c3e50", fg="white").grid(row=0, column=3, padx=5)
        self.to_currency = ttk.Combobox(currency_frame, values=CURRENCIES,
                                        font=("Arial", 11), width=10, state="readonly")
        self.to_currency.grid(row=0, column=4, padx=5)
        self.to_currency.set("EUR")

        # Поле ввода суммы
        amount_frame = tk.Frame(self.root, bg="#2c3e50")
        amount_frame.pack(pady=10)

        tk.Label(amount_frame, text="Сумма:", font=("Arial", 11),
                 bg="#2c3e50", fg="white").pack(side=tk.LEFT, padx=5)
        self.amount_entry = tk.Entry(amount_frame, font=("Arial", 12),
                                     width=15, relief=tk.SOLID, bd=1)
        self.amount_entry.pack(side=tk.LEFT, padx=5)
        self.amount_entry.bind("<Return>", lambda event: self.convert())

        # Кнопка конвертации
        self.convert_btn = tk.Button(
            self.root, text="🔄 Конвертировать", font=("Arial", 12, "bold"),
            bg="#27ae60", fg="white", padx=20, pady=8, cursor="hand2",
            command=self.convert
        )
        self.convert_btn.pack(pady=10)

        # Метка результата
        self.result_label = tk.Label(
            self.root, text="Результат: --",
            font=("Arial", 13, "bold"), bg="#2c3e50", fg="#ecf0f1"
        )
        self.result_label.pack(pady=5)

        # Метка с курсом
        self.rate_label = tk.Label(
            self.root, text="", font=("Arial", 9),
            bg="#2c3e50", fg="#7f8c8d"
        )
        self.rate_label.pack()

        # Разделитель
        separator = tk.Frame(self.root, height=2, bg="#34495e")
        separator.pack(fill=tk.X, padx=20, pady=10)

        # История
        history_header = tk.Frame(self.root, bg="#2c3e50")
        history_header.pack(pady=(5, 5), fill=tk.X, padx=20)

        tk.Label(history_header, text="📜 История конвертаций",
                 font=("Arial", 11, "bold"), bg="#2c3e50", fg="white").pack(side=tk.LEFT)

        # Кнопка очистки истории
        clear_btn = tk.Button(
            history_header, text="Очистить", font=("Arial", 8),
            bg="#e74c3c", fg="white", padx=8, pady=2, cursor="hand2",
            command=self.clear_history
        )
        clear_btn.pack(side=tk.RIGHT)

        # Рамка для Listbox
        history_frame = tk.Frame(self.root, bg="#ecf0f1", padx=5, pady=5)
        history_frame.pack(padx=20, pady=5, fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(history_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.history_listbox = tk.Listbox(
            history_frame, font=("Courier", 9), bg="white", fg="#2c3e50",
            yscrollcommand=scrollbar.set, width=50, height=10,
            relief=tk.SUNKEN, bd=1
        )
        self.history_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.history_listbox.yview)

        # Информационная строка
        info = tk.Label(
            self.root, text="💡 Курсы обновляются в реальном времени | Enter = конвертация",
            font=("Arial", 8), bg="#2c3e50", fg="#7f8c8d"
        )
        info.pack(side=tk.BOTTOM, pady=5)

    def update_history_listbox(self):
        """Обновление Listbox с историей"""
        self.history_listbox.delete(0, tk.END)
        for record in reversed(self.history[-20:]):  # Показываем последние 20
            text = (f"{record['timestamp'][5:16]} | "
                    f"{record['amount']:.2f} {record['from']} → "
                    f"{record['result']:.2f} {record['to']}")
            self.history_listbox.insert(tk.END, text)

        if not self.history:
            self.history_listbox.insert(tk.END, "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
            self.history_listbox.insert(tk.END, "  📭 История пуста. Выполните конвертацию!")
            self.history_listbox.insert(tk.END, "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")


# ==================== ЗАПУСК ====================
if __name__ == "__main__":
    root = tk.Tk()
    app = CurrencyConverter(root)
    root.mainloop()