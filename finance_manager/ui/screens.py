"""
Экраны приложения Kivy.
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.graphics import Color, Rectangle
from .widgets import TransactionPopup
from ..core.models import Transaction
from ..core.logic import add_transaction, calculate_total_amount


class MainScreen(Screen):
    """Главный экран приложения."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.transactions = ()  # Иммутабельный список транзакций
        self.next_id = 1
        self.setup_ui()
    
    def setup_ui(self):
        """Настройка пользовательского интерфейса."""
        # Основной контейнер
        main_layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # Заголовок
        title = Label(
            text='Финансовый менеджер',
            size_hint_y=None,
            height=50,
            font_size=24,
            bold=True
        )
        main_layout.add_widget(title)
        
        # Кнопка добавления транзакции
        add_button = Button(
            text='Добавить транзакцию',
            size_hint_y=None,
            height=50,
            font_size=16
        )
        add_button.bind(on_press=self.show_add_transaction_popup)
        main_layout.add_widget(add_button)
        
        # Общий баланс
        self.balance_label = Label(
            text='Общий баланс: 0.00 ₽',
            size_hint_y=None,
            height=40,
            font_size=18,
            bold=True
        )
        main_layout.add_widget(self.balance_label)
        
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
                category=popup.transaction_data['category']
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
        
        # Добавляем транзакции в обратном порядке (новые сверху)
        for transaction in reversed(self.transactions):
            transaction_widget = self.create_transaction_widget(transaction)
            self.transactions_layout.add_widget(transaction_widget)
    
    def create_transaction_widget(self, transaction: Transaction):
        """Создает виджет для отображения транзакции."""
        layout = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=40,
            spacing=10
        )
        
        # Тип транзакции
        type_text = 'Доход' if transaction.type == 'income' else 'Расход'
        type_color = (0, 0.8, 0, 1) if transaction.type == 'income' else (0.8, 0, 0, 1)
        
        type_label = Label(
            text=type_text,
            size_hint_x=0.2,
            color=type_color,
            bold=True
        )
        
        # Сумма
        amount_text = f"{transaction.amount:.2f} ₽"
        amount_label = Label(
            text=amount_text,
            size_hint_x=0.3,
            color=type_color,
            bold=True
        )
        
        # Категория
        category_label = Label(
            text=transaction.category,
            size_hint_x=0.5,
            text_size=(None, None),
            halign='left'
        )
        
        layout.add_widget(type_label)
        layout.add_widget(amount_label)
        layout.add_widget(category_label)
        
        return layout
    
    def update_balance_display(self):
        """Обновляет отображение общего баланса."""
        total = calculate_total_amount(self.transactions)
        self.balance_label.text = f'Общий баланс: {total:.2f} ₽'
        
        # Цвет баланса
        if total > 0:
            self.balance_label.color = (0, 0.8, 0, 1)  # Зеленый
        elif total < 0:
            self.balance_label.color = (0.8, 0, 0, 1)  # Красный
        else:
            self.balance_label.color = (0.5, 0.5, 0.5, 1)  # Серый

