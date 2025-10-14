"""
Экраны приложения Kivy.
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.graphics import Color, Rectangle, RoundedRectangle
from kivy.clock import Clock
from .widgets import TransactionPopup, ErrorToast, FilterPopup, ReportPopup
from ..core.models import Transaction, Category
from ..core.logic import (
    add_transaction, calculate_total_amount, 
    by_category, by_date_range, by_amount_range,
    flatten_categories, sum_expenses_recursive
)


class MainScreen(Screen):
    """Главный экран приложения."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.transactions = ()  # Иммутабельный список транзакций
        self.categories = ()  # Иммутабельный список категорий
        self.next_id = 1
        self.setup_test_data()
        self.setup_ui()
    
    def setup_test_data(self):
        """Настройка тестовых данных для демонстрации."""
        # Создаем иерархию категорий
        self.categories = (
            Category('food', 'Питание', None, 'expense'),
            Category('transport', 'Транспорт', None, 'expense'),
            Category('entertainment', 'Досуг', None, 'expense'),
            Category('groceries', 'Продукты', 'food', 'expense'),
            Category('restaurants', 'Рестораны', 'food', 'expense'),
            Category('public_transport', 'Общественный транспорт', 'transport', 'expense'),
            Category('taxi', 'Такси', 'transport', 'expense'),
            Category('movies', 'Кино', 'entertainment', 'expense'),
            Category('games', 'Игры', 'entertainment', 'expense'),
            Category('salary', 'Зарплата', None, 'income'),
            Category('bonus', 'Премия', None, 'income'),
        )
        
        # Создаем тестовые транзакции
        self.transactions = (
            Transaction(1, 'income', 100000.0, 'salary', '2024-01-15'),
            Transaction(2, 'expense', 15000.0, 'groceries', '2024-01-16'),
            Transaction(3, 'expense', 5000.0, 'restaurants', '2024-01-17'),
            Transaction(4, 'expense', 2000.0, 'public_transport', '2024-01-18'),
            Transaction(5, 'expense', 3000.0, 'taxi', '2024-01-19'),
            Transaction(6, 'expense', 8000.0, 'movies', '2024-01-20'),
            Transaction(7, 'expense', 12000.0, 'games', '2024-01-21'),
            Transaction(8, 'income', 5000.0, 'bonus', '2024-01-22'),
            Transaction(9, 'expense', 25000.0, 'groceries', '2024-01-23'),
            Transaction(10, 'expense', 15000.0, 'restaurants', '2024-01-24'),
        )
    
    def setup_ui(self):
        """Настройка пользовательского интерфейса."""
        # Основной контейнер
        main_layout = BoxLayout(orientation='vertical', padding=20, spacing=20)
        
        # Добавляем фон
        with main_layout.canvas.before:
            Color(0.95, 0.95, 0.95, 1)  # Светло-серый фон
            main_layout.rect = Rectangle(pos=main_layout.pos, size=main_layout.size)
        main_layout.bind(pos=self.update_main_rect, size=self.update_main_rect)
        
        # Заголовок
        title_container = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=80,
            padding=[0, 10]
        )
        
        # Фон для заголовка
        with title_container.canvas.before:
            Color(0.2, 0.4, 0.8, 1)  # Синий фон
            title_container.rect = RoundedRectangle(
                pos=title_container.pos,
                size=title_container.size,
                radius=[15]
            )
        title_container.bind(pos=self.update_title_rect, size=self.update_title_rect)
        
        title = Label(
            text='$ Финансовый менеджер',
            size_hint_y=None,
            height=60,
            font_size=28,
            bold=True,
            color=(1, 1, 1, 1)  # Белый текст
        )
        title_container.add_widget(title)
        main_layout.add_widget(title_container)
        
        # Кнопка добавления транзакции
        add_button = Button(
            text='+ Добавить транзакцию',
            size_hint_y=None,
            height=70,
            font_size=20,
            bold=True,
            color=(1, 1, 1, 1)  # Белый текст
        )
        add_button.bind(on_press=self.show_add_transaction_popup)
        
        # Стилизация кнопки
        with add_button.canvas.before:
            Color(0.0, 0.7, 0.3, 1)  # Зеленый цвет
            add_button.rect = RoundedRectangle(
                pos=add_button.pos,
                size=add_button.size,
                radius=[15]
            )
        add_button.bind(pos=self.update_button_rect, size=self.update_button_rect)
        
        main_layout.add_widget(add_button)
        
        # Кнопки фильтров и отчётов
        filter_buttons_layout = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=60,
            spacing=10
        )
        
        # Кнопка фильтров
        filter_button = Button(
            text='Фильтры',
            size_hint_x=0.5,
            height=60,
            font_size=16,
            bold=True,
            color=(1, 1, 1, 1)
        )
        filter_button.bind(on_press=self.show_filter_popup)
        
        # Стилизация кнопки фильтров
        with filter_button.canvas.before:
            Color(0.8, 0.4, 0.0, 1)  # Оранжевый цвет
            filter_button.rect = RoundedRectangle(
                pos=filter_button.pos,
                size=filter_button.size,
                radius=[15]
            )
        filter_button.bind(pos=self.update_filter_button_rect, size=self.update_filter_button_rect)
        
        # Кнопка отчётов
        report_button = Button(
            text='Отчёты',
            size_hint_x=0.5,
            height=60,
            font_size=16,
            bold=True,
            color=(1, 1, 1, 1)
        )
        report_button.bind(on_press=self.show_report_popup)
        
        # Стилизация кнопки отчётов
        with report_button.canvas.before:
            Color(0.6, 0.2, 0.8, 1)  # Фиолетовый цвет
            report_button.rect = RoundedRectangle(
                pos=report_button.pos,
                size=report_button.size,
                radius=[15]
            )
        report_button.bind(pos=self.update_report_button_rect, size=self.update_report_button_rect)
        
        filter_buttons_layout.add_widget(filter_button)
        filter_buttons_layout.add_widget(report_button)
        main_layout.add_widget(filter_buttons_layout)
        
        # Общий баланс
        balance_container = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=100,
            padding=[25, 15]
        )
        
        # Фон для баланса
        with balance_container.canvas.before:
            Color(1, 1, 1, 1)  # Белый фон
            balance_container.rect = RoundedRectangle(
                pos=balance_container.pos,
                size=balance_container.size,
                radius=[20]
            )
        balance_container.bind(pos=self.update_balance_rect, size=self.update_balance_rect)
        
        # Тень для баланса
        with balance_container.canvas.after:
            Color(0.8, 0.8, 0.8, 0.3)
            balance_container.shadow = RoundedRectangle(
                pos=(balance_container.x + 2, balance_container.y - 2),
                size=balance_container.size,
                radius=[20]
            )
        
        self.balance_label = Label(
            text='Общий баланс: 0.00 тг',
            size_hint_y=None,
            height=50,
            font_size=24,
            bold=True,
            color=(0.2, 0.2, 0.2, 1)  # Темно-серый текст
        )
        balance_container.add_widget(self.balance_label)
        main_layout.add_widget(balance_container)
        
        # Список транзакций
        scroll = ScrollView()
        self.transactions_layout = GridLayout(
            cols=1,
            size_hint_y=None,
            spacing=5
        )
        self.transactions_layout.bind(minimum_height=self.transactions_layout.setter('height'))
        scroll.add_widget(self.transactions_layout)
        main_layout.add_widget(scroll)
        
        self.add_widget(main_layout)
    
    def update_main_rect(self, instance, value):
        """Обновляет фон главного контейнера."""
        if hasattr(instance, 'rect'):
            instance.rect.pos = instance.pos
            instance.rect.size = instance.size
    
    def update_title_rect(self, instance, value):
        """Обновляет прямоугольник заголовка."""
        if hasattr(instance, 'rect'):
            instance.rect.pos = instance.pos
            instance.rect.size = instance.size
    
    def update_button_rect(self, instance, value):
        """Обновляет прямоугольник кнопки."""
        if hasattr(instance, 'rect'):
            instance.rect.pos = instance.pos
            instance.rect.size = instance.size
    
    def update_balance_rect(self, instance, value):
        """Обновляет прямоугольник баланса."""
        if hasattr(instance, 'rect'):
            instance.rect.pos = instance.pos
            instance.rect.size = instance.size
    
    def show_add_transaction_popup(self, instance):
        """Показывает popup для добавления транзакции."""
        popup = TransactionPopup()
        popup.bind(on_dismiss=self.on_transaction_added)
        popup.open()
    
    def on_transaction_added(self, popup):
        """Обрабатывает добавление новой транзакции."""
        if popup.transaction_data:
            # Создаем новую транзакцию
            transaction = Transaction(
                id=self.next_id,
                type=popup.transaction_data['type'],
                amount=popup.transaction_data['amount'],
                category=popup.transaction_data['category'],
                date=popup.transaction_data['date']
            )
            
            # Добавляем транзакцию (иммутабельно)
            self.transactions = add_transaction(self.transactions, transaction)
            self.next_id += 1
            
            # Обновляем UI
            self.update_transactions_display()
            self.update_balance_display()
    
    def update_transactions_display(self):
        """Обновляет отображение списка транзакций."""
        # Очищаем текущий список
        self.transactions_layout.clear_widgets()
        
        # Получаем транзакции для отображения (с учётом фильтров)
        display_transactions = self.get_display_transactions()
        
        # Добавляем транзакции в обратном порядке (новые сверху)
        for transaction in reversed(display_transactions):
            transaction_widget = self.create_transaction_widget(transaction)
            self.transactions_layout.add_widget(transaction_widget)
    
    def create_transaction_widget(self, transaction: Transaction):
        """Создает виджет для отображения транзакции."""
        # Основной контейнер
        main_container = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=80,
            padding=[20, 15],
            spacing=8
        )
        
        # Фон для транзакции
        with main_container.canvas.before:
            Color(1, 1, 1, 1)  # Белый фон
            main_container.rect = RoundedRectangle(
                pos=main_container.pos,
                size=main_container.size,
                radius=[15]
            )
        main_container.bind(pos=self.update_transaction_rect, size=self.update_transaction_rect)
        
        # Тень для транзакции
        with main_container.canvas.after:
            Color(0.7, 0.7, 0.7, 0.2)
            main_container.shadow = RoundedRectangle(
                pos=(main_container.x + 1, main_container.y - 1),
                size=main_container.size,
                radius=[15]
            )
        
        # Верхняя строка: тип и сумма
        top_row = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=35,
            spacing=15
        )
        
        # Тип транзакции
        type_text = '+ Доход' if transaction.type == 'income' else '- Расход'
        type_color = (0, 0.6, 0, 1) if transaction.type == 'income' else (0.8, 0.2, 0.2, 1)
        
        type_label = Label(
            text=type_text,
            size_hint_x=0.4,
            color=type_color,
            bold=True,
            font_size=18
        )
        
        # Сумма
        amount_text = f"{transaction.amount:.2f} тг"
        amount_label = Label(
            text=amount_text,
            size_hint_x=0.6,
            color=type_color,
            bold=True,
            font_size=20,
            halign='right'
        )
        
        top_row.add_widget(type_label)
        top_row.add_widget(amount_label)
        
        # Нижняя строка: категория и дата
        bottom_row = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=30,
            spacing=15
        )
        
        category_label = Label(
            text=f'• {transaction.category}',
            size_hint_x=0.7,
            text_size=(None, None),
            halign='left',
            color=(0.4, 0.4, 0.4, 1),
            font_size=16
        )
        
        date_label = Label(
            text=transaction.date,
            size_hint_x=0.3,
            text_size=(None, None),
            halign='right',
            color=(0.6, 0.6, 0.6, 1),
            font_size=14
        )
        
        bottom_row.add_widget(category_label)
        bottom_row.add_widget(date_label)
        
        main_container.add_widget(top_row)
        main_container.add_widget(bottom_row)
        
        return main_container
    
    def update_transaction_rect(self, instance, value):
        """Обновляет прямоугольник транзакции."""
        if hasattr(instance, 'rect'):
            instance.rect.pos = instance.pos
            instance.rect.size = instance.size
    
    def update_filter_button_rect(self, instance, value):
        """Обновляет прямоугольник кнопки фильтров."""
        if hasattr(instance, 'rect'):
            instance.rect.pos = instance.pos
            instance.rect.size = instance.size
    
    def update_report_button_rect(self, instance, value):
        """Обновляет прямоугольник кнопки отчётов."""
        if hasattr(instance, 'rect'):
            instance.rect.pos = instance.pos
            instance.rect.size = instance.size
    
    def update_balance_display(self):
        """Обновляет отображение общего баланса."""
        total = calculate_total_amount(self.transactions)
        self.balance_label.text = f'Общий баланс: {total:.2f} тг'
        
        # Цвет баланса
        if total > 0:
            self.balance_label.color = (0, 0.6, 0, 1)  # Зеленый
        elif total < 0:
            self.balance_label.color = (0.8, 0.2, 0.2, 1)  # Красный
        else:
            self.balance_label.color = (0.2, 0.2, 0.2, 1)  # Темно-серый
    
    def show_filter_popup(self, instance):
        """Показывает popup для фильтрации транзакций."""
        popup = FilterPopup(self.transactions, self.categories)
        popup.bind(on_dismiss=self.on_filter_applied)
        popup.open()
    
    def show_report_popup(self, instance):
        """Показывает popup с отчётами по иерархии категорий."""
        popup = ReportPopup(self.transactions, self.categories)
        popup.open()
    
    def on_filter_applied(self, popup):
        """Обрабатывает применение фильтров."""
        if popup.filtered_transactions is not None:
            # Временно сохраняем отфильтрованные транзакции
            self.filtered_transactions = popup.filtered_transactions
            self.update_transactions_display()
    
    def get_display_transactions(self):
        """Возвращает транзакции для отображения (с учётом фильтров)."""
        if hasattr(self, 'filtered_transactions'):
            return self.filtered_transactions
        return self.transactions

