import sys
from PySide6.QtWidgets import *
from PySide6.QtCore import *

# --- ДАННЫЕ ---
MENU = [
    {"id": 1, "name": "Капучино", "cat": "Напиток", "price": 180},
    {"id": 2, "name": "Латте", "cat": "Напиток", "price": 200},
    {"id": 3, "name": "Чизкейк", "cat": "Десерт", "price": 250},
    {"id": 4, "name": "Бургер", "cat": "Блюдо", "price": 350},
    {"id": 5, "name": "Салат Цезарь", "cat": "Блюдо", "price": 280},
]

USERS = {"admin": "123", "user": "456"}

# --- АВТОРИЗАЦИЯ ---
def auth():
    login, ok = QInputDialog.getText(None, "Вход", "Логин:")
    if not ok: return False
    passw, ok = QInputDialog.getText(None, "Вход", "Пароль:")
    return ok and login in USERS and USERS[login] == passw

# --- ГЛАВНОЕ ОКНО ---
class CafeApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Кофейня")
        self.setFixedSize(650, 400)
        self.cart = []

        # Центральный виджет
        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)

        # Левая часть - меню
        left = QWidget()
        left_layout = QVBoxLayout(left)

        # Поиск
        self.search = QLineEdit(placeholderText="Поиск...")
        self.search.textChanged.connect(self.update_menu)
        left_layout.addWidget(self.search)

        # Фильтры в горизонтальном ряду
        filter_row = QWidget()
        filter_layout = QHBoxLayout(filter_row)
        filter_layout.setContentsMargins(0, 0, 0, 0)

        # Категории
        self.cat_box = QComboBox()
        self.cat_box.addItems(["Все", "Напиток", "Блюдо", "Десерт"])
        self.cat_box.currentTextChanged.connect(self.update_menu)

        # Сортировка
        self.sort_box = QComboBox()
        self.sort_box.addItems(["Без сортировки", "Цена ↑", "Цена ↓"])
        self.sort_box.currentTextChanged.connect(self.update_menu)

        filter_layout.addWidget(self.cat_box, 2)
        filter_layout.addWidget(self.sort_box, 1)
        left_layout.addWidget(filter_row)

        # Список меню
        self.menu_list = QListWidget()
        self.menu_list.itemDoubleClicked.connect(self.add_to_cart)
        left_layout.addWidget(self.menu_list)

        # Правая часть - Заказы
        right = QWidget()
        right_layout = QVBoxLayout(right)

        right_layout.addWidget(QLabel("<b>Заказ</b>"))

        # Список заказов
        self.cart_list = QListWidget()
        right_layout.addWidget(self.cart_list)

        # Итого
        self.total_label = QLabel("Итого: 0 руб.")
        right_layout.addWidget(self.total_label)

        # Кнопки
        clear_btn = QPushButton("Очистить")
        clear_btn.clicked.connect(self.clear_cart)
        right_layout.addWidget(clear_btn)

        order_btn = QPushButton("Заказать")
        order_btn.clicked.connect(self.place_order)
        right_layout.addWidget(order_btn)

        layout.addWidget(left, 2)
        layout.addWidget(right, 1)

        self.update_menu()

    def update_menu(self):
        self.menu_list.clear()

        # Фильтрация
        cat = self.cat_box.currentText()
        search = self.search.text().lower()
        sort_type = self.sort_box.currentText()

        items = []
        for item in MENU:
            if cat != "Все" and item["cat"] != cat:
                continue
            if search and search not in item["name"].lower():
                continue
            items.append(item)

        # Сортировка
        if sort_type == "Цена ↑":
            items.sort(key=lambda x: x["price"])
        elif sort_type == "Цена ↓":
            items.sort(key=lambda x: x["price"], reverse=True)

        # Заполнение списка
        for item in items:
            text = f"{item['name']} - {item['price']} руб."
            list_item = QListWidgetItem(text)
            list_item.setData(Qt.UserRole, item)
            self.menu_list.addItem(list_item)

    def add_to_cart(self, item):
        product = item.data(Qt.UserRole)

        # Проверяем, есть ли уже в корзине
        for cart_item in self.cart:
            if cart_item["id"] == product["id"]:
                cart_item["qty"] += 1
                break
        else:
            self.cart.append({
                "id": product["id"],
                "name": product["name"],
                "price": product["price"],
                "qty": 1
            })

        self.update_cart()

    def update_cart(self):
        self.cart_list.clear()
        total = 0

        for item in self.cart:
            sum_item = item["price"] * item["qty"]
            self.cart_list.addItem(f"{item['name']} x{item['qty']} = {sum_item} руб.")
            total += sum_item

        self.total_label.setText(f"Итого: {total} руб.")

    def clear_cart(self):
        self.cart.clear()
        self.update_cart()

    def place_order(self):
        if not self.cart:
            QMessageBox.warning(self, "Ошибка", "Корзина пуста!")
            return

        total = sum(item["price"] * item["qty"] for item in self.cart)
        QMessageBox.information(self, "Заказ", f"Заказ на {total} руб. принят!")
        self.clear_cart()

# --- ЗАПУСК ---
if __name__ == "__main__":
    app = QApplication(sys.argv)

    if not auth():
        QMessageBox.critical(None, "Ошибка", "Неверный логин/пароль")
        sys.exit()

    window = CafeApp()
    window.show()
    sys.exit(app.exec())
