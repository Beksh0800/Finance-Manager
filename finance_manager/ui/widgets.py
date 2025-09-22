"""
Виджеты и popup для приложения.
"""

from kivy.uix.popup import Popup
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.uix.gridlayout import GridLayout


class TransactionPopup(Popup):
    """Popup для добавления новой транзакции."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title = 'Добавить транзакцию'
        self.size_hint = (0.8, 0.6)
        self.transaction_data = None
        self.setup_ui()
    
    def setup_ui(self):
        """Настройка интерфейса popup."""
        # Основной контейнер
        main_layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        # Поле для суммы
        amount_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=40)
        amount_layout.add_widget(Label(text='Сумма:', size_hint_x=0.3))
        self.amount_input = TextInput(
            hint_text='Введите сумму',
            multiline=False,
            input_filter='float',
            size_hint_x=0.7
        )
        amount_layout.add_widget(self.amount_input)
        main_layout.add_widget(amount_layout)
        
        # Поле для типа транзакции
        type_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=40)
        type_layout.add_widget(Label(text='Тип:', size_hint_x=0.3))
        self.type_spinner = Spinner(
            text='Выберите тип',
            values=('Доход', 'Расход'),
            size_hint_x=0.7
        )
        type_layout.add_widget(self.type_spinner)
        main_layout.add_widget(type_layout)
        
        # Поле для категории
        category_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=40)
        category_layout.add_widget(Label(text='Категория:', size_hint_x=0.3))
        self.category_input = TextInput(
            hint_text='Введите категорию',
            multiline=False,
            size_hint_x=0.7
        )
        category_layout.add_widget(self.category_input)
        main_layout.add_widget(category_layout)
        
        # Кнопки
        button_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50, spacing=10)
        
        save_button = Button(
            text='Сохранить',
            size_hint_x=0.5
        )
        save_button.bind(on_press=self.save_transaction)
        
        cancel_button = Button(
            text='Отмена',
            size_hint_x=0.5
        )
        cancel_button.bind(on_press=self.dismiss)
        
        button_layout.add_widget(save_button)
        button_layout.add_widget(cancel_button)
        main_layout.add_widget(button_layout)
        
        self.content = main_layout
    
    def save_transaction(self, instance):
        """Сохраняет данные транзакции."""
        try:
            # Получаем данные из полей
            amount_text = self.amount_input.text.strip()
            type_text = self.type_spinner.text
            category_text = self.category_input.text.strip()
            
            # Валидация
            if not amount_text:
                self.show_error('Введите сумму')
                return
            
            if not category_text:
                self.show_error('Введите категорию')
                return
            
            if type_text == 'Выберите тип':
                self.show_error('Выберите тип транзакции')
                return
            
            # Парсим сумму
            amount = float(amount_text)
            if amount <= 0:
                self.show_error('Сумма должна быть положительной')
                return
            
            # Определяем тип
            transaction_type = 'income' if type_text == 'Доход' else 'expense'
            
            # Сохраняем данные
            self.transaction_data = {
                'amount': amount,
                'type': transaction_type,
                'category': category_text
            }
            
            # Закрываем popup
            self.dismiss()
            
        except ValueError:
            self.show_error('Неверный формат суммы')
        except Exception as e:
            self.show_error(f'Ошибка: {str(e)}')
    
    def show_error(self, message):
        """Показывает сообщение об ошибке."""
        # Простая реализация - можно улучшить
        print(f"Ошибка: {message}")
        # В реальном приложении здесь можно показать toast или другой виджет

