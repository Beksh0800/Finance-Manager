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
from kivy.uix.scrollview import ScrollView
from kivy.clock import Clock
from kivy.animation import Animation
from kivy.graphics import Color, RoundedRectangle
from typing import Tuple, Optional
from ..core.models import Transaction, Category
from ..core.logic import by_category, by_date_range, by_amount_range, flatten_categories, sum_expenses_recursive


class ErrorToast(BoxLayout):
    """Виджет для отображения уведомлений об ошибках."""
    
    def __init__(self, message, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'horizontal'
        self.size_hint_y = None
        self.height = 50
        self.padding = [10, 5]
        self.spacing = 10
        
        # Создаем виджет с сообщением
        self.message_label = Label(
            text=message,
            text_size=(None, None),
            halign='left',
            valign='middle',
            color=(1, 1, 1, 1),
            bold=True
        )
        
        # Устанавливаем красный фон для ошибки
        with self.canvas.before:
            from kivy.graphics import Color, RoundedRectangle
            Color(0.8, 0.2, 0.2, 0.9)  # Красный цвет
            self.rect = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[10]
            )
        
        self.bind(pos=self.update_rect, size=self.update_rect)
        
        # Кнопка закрытия
        close_button = Button(
            text='×',
            size_hint_x=None,
            width=30,
            font_size=20,
            bold=True
        )
        close_button.bind(on_press=self.dismiss)
        
        self.add_widget(self.message_label)
        self.add_widget(close_button)
        
        # Анимация появления
        self.opacity = 0
        self.y = -self.height
        Clock.schedule_once(self._animate_in, 0.1)
    
    def update_rect(self, *args):
        """Обновляет позицию и размер фона."""
        if hasattr(self, 'rect'):
            self.rect.pos = self.pos
            self.rect.size = self.size
    
    def _animate_in(self, dt):
        """Анимация появления."""
        anim = Animation(opacity=1, y=0, duration=0.3)
        anim.start(self)
    
    def dismiss(self, instance=None):
        """Закрытие с анимацией."""
        anim = Animation(opacity=0, y=-self.height, duration=0.3)
        anim.bind(on_complete=self._remove_from_parent)
        anim.start(self)
    
    def _remove_from_parent(self, animation, widget):
        """Удаление из родительского контейнера."""
        if self.parent:
            self.parent.remove_widget(self)


class TransactionPopup(Popup):
    """Popup для добавления новой транзакции."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title = '+ Добавить транзакцию'
        self.size_hint = (0.85, 0.7)
        self.transaction_data = None
        self.auto_dismiss = False  # Предотвращаем случайное закрытие
        self.setup_ui()
    
    def setup_ui(self):
        """Настройка интерфейса popup."""
        # Основной контейнер
        main_layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        # Поле для суммы
        amount_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50)
        amount_label = Label(
            text='$ Сумма:',
            size_hint_x=0.3,
            font_size=16,
            bold=True,
            color=(0.2, 0.2, 0.2, 1)
        )
        amount_layout.add_widget(amount_label)
        self.amount_input = TextInput(
            hint_text='Введите сумму (например: 100.50)',
            multiline=False,
            input_filter='float',
            size_hint_x=0.7,
            font_size=16,
            padding=[10, 10]
        )
        amount_layout.add_widget(self.amount_input)
        main_layout.add_widget(amount_layout)
        
        # Поле для типа транзакции
        type_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50)
        type_label = Label(
            text='Тип:',
            size_hint_x=0.3,
            font_size=16,
            bold=True,
            color=(0.2, 0.2, 0.2, 1)
        )
        type_layout.add_widget(type_label)
        self.type_spinner = Spinner(
            text='Выберите тип',
            values=('+ Доход', '- Расход'),
            size_hint_x=0.7,
            font_size=16
        )
        type_layout.add_widget(self.type_spinner)
        main_layout.add_widget(type_layout)
        
        # Поле для категории
        category_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50)
        category_label = Label(
            text='Категория:',
            size_hint_x=0.3,
            font_size=16,
            bold=True,
            color=(0.2, 0.2, 0.2, 1)
        )
        category_layout.add_widget(category_label)
        self.category_input = TextInput(
            hint_text='Введите категорию (например: Продукты)',
            multiline=False,
            size_hint_x=0.7,
            font_size=16,
            padding=[10, 10]
        )
        category_layout.add_widget(self.category_input)
        main_layout.add_widget(category_layout)
        
        # Поле для даты
        date_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50)
        date_label = Label(
            text='Дата:',
            size_hint_x=0.3,
            font_size=16,
            bold=True,
            color=(0.2, 0.2, 0.2, 1)
        )
        date_layout.add_widget(date_label)
        self.date_input = TextInput(
            hint_text='YYYY-MM-DD (например: 2024-01-15)',
            multiline=False,
            size_hint_x=0.7,
            font_size=16,
            padding=[10, 10]
        )
        date_layout.add_widget(self.date_input)
        main_layout.add_widget(date_layout)
        
        # Кнопки
        button_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50, spacing=10)
        
        save_button = Button(
            text='Сохранить',
            size_hint_x=0.5,
            height=50,
            font_size=16,
            bold=True
        )
        save_button.bind(on_press=self.save_transaction)
        
        # Стилизация кнопки сохранения
        with save_button.canvas.before:
            from kivy.graphics import Color, RoundedRectangle
            Color(0.2, 0.6, 0.9, 1)  # Синий цвет
            save_button.rect = RoundedRectangle(
                pos=save_button.pos,
                size=save_button.size,
                radius=[8]
            )
        save_button.bind(pos=self.update_save_button_rect, size=self.update_save_button_rect)
        
        cancel_button = Button(
            text='Отмена',
            size_hint_x=0.5,
            height=50,
            font_size=16,
            bold=True
        )
        cancel_button.bind(on_press=self.dismiss)
        
        # Стилизация кнопки отмены
        with cancel_button.canvas.before:
            Color(0.7, 0.7, 0.7, 1)  # Серый цвет
            cancel_button.rect = RoundedRectangle(
                pos=cancel_button.pos,
                size=cancel_button.size,
                radius=[8]
            )
        cancel_button.bind(pos=self.update_cancel_button_rect, size=self.update_cancel_button_rect)
        
        button_layout.add_widget(save_button)
        button_layout.add_widget(cancel_button)
        main_layout.add_widget(button_layout)
        
        self.content = main_layout
    
    def update_save_button_rect(self, instance, value):
        """Обновляет прямоугольник кнопки сохранения."""
        if hasattr(instance, 'rect'):
            instance.rect.pos = instance.pos
            instance.rect.size = instance.size
    
    def update_cancel_button_rect(self, instance, value):
        """Обновляет прямоугольник кнопки отмены."""
        if hasattr(instance, 'rect'):
            instance.rect.pos = instance.pos
            instance.rect.size = instance.size
    
    def save_transaction(self, instance):
        """Сохраняет данные транзакции."""
        try:
            # Получаем данные из полей
            amount_text = self.amount_input.text.strip()
            type_text = self.type_spinner.text
            category_text = self.category_input.text.strip()
            date_text = self.date_input.text.strip()
            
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
            
            if not date_text:
                self.show_error('Введите дату')
                return
            
            # Проверка длины категории
            if len(category_text) > 50:
                self.show_error('Категория не должна превышать 50 символов')
                return
            
            # Парсим сумму
            amount = float(amount_text)
            if amount <= 0:
                self.show_error('Сумма должна быть положительной')
                return
            
            # Проверка максимальной суммы
            if amount > 1000000:
                self.show_error('Сумма не должна превышать 1,000,000 тг')
                return
            
            # Проверка количества знаков после запятой
            if '.' in amount_text and len(amount_text.split('.')[1]) > 2:
                self.show_error('Сумма не должна содержать более 2 знаков после запятой')
                return
            
            # Проверка формата даты
            try:
                from datetime import datetime
                datetime.strptime(date_text, '%Y-%m-%d')
            except ValueError:
                self.show_error('Неверный формат даты. Используйте YYYY-MM-DD')
                return
            
            # Определяем тип
            transaction_type = 'income' if '+ Доход' in type_text else 'expense'
            
            # Сохраняем данные
            self.transaction_data = {
                'amount': amount,
                'type': transaction_type,
                'category': category_text,
                'date': date_text
            }
            
            # Закрываем popup
            self.dismiss()
            
        except ValueError:
            self.show_error('Неверный формат суммы. Используйте числа с точкой (например: 100.50)')
        except Exception as e:
            self.show_error(f'Ошибка: {str(e)}')
    
    def show_error(self, message):
        """Показывает сообщение об ошибке."""
        # Создаем toast уведомление
        error_toast = ErrorToast(message)
        
        # Добавляем в popup
        if hasattr(self.content, 'add_widget'):
            self.content.add_widget(error_toast)
        
        # Автоматически закрываем через 3 секунды
        Clock.schedule_once(lambda dt: error_toast.dismiss(), 3)


class FilterPopup(Popup):
    """Popup для фильтрации транзакций с использованием замыканий."""
    
    def __init__(self, transactions: Tuple[Transaction, ...], categories: Tuple[Category, ...], **kwargs):
        super().__init__(**kwargs)
        self.title = 'Фильтры транзакций'
        self.size_hint = (0.9, 0.8)
        self.transactions = transactions
        self.categories = categories
        self.filtered_transactions = None
        self.auto_dismiss = False
        self.setup_ui()
    
    def setup_ui(self):
        """Настройка интерфейса popup."""
        # Основной контейнер
        main_layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        # Заголовок
        title_label = Label(
            text='Примените фильтры к транзакциям',
            size_hint_y=None,
            height=40,
            font_size=18,
            bold=True,
            color=(0.2, 0.2, 0.2, 1)
        )
        main_layout.add_widget(title_label)
        
        # Фильтр по категории
        category_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50)
        category_label = Label(
            text='Категория:',
            size_hint_x=0.3,
            font_size=16,
            bold=True,
            color=(0.2, 0.2, 0.2, 1)
        )
        category_layout.add_widget(category_label)
        
        # Создаем список категорий для спиннера
        category_names = ['Все категории'] + [cat.name for cat in self.categories]
        self.category_spinner = Spinner(
            text='Все категории',
            values=category_names,
            size_hint_x=0.7,
            font_size=16
        )
        category_layout.add_widget(self.category_spinner)
        main_layout.add_widget(category_layout)
        
        # Фильтр по дате
        date_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50)
        date_label = Label(
            text='Период:',
            size_hint_x=0.3,
            font_size=16,
            bold=True,
            color=(0.2, 0.2, 0.2, 1)
        )
        date_layout.add_widget(date_label)
        
        date_input_layout = BoxLayout(orientation='horizontal', size_hint_x=0.7, spacing=10)
        self.start_date_input = TextInput(
            hint_text='От (YYYY-MM-DD)',
            multiline=False,
            font_size=14,
            size_hint_x=0.5
        )
        self.end_date_input = TextInput(
            hint_text='До (YYYY-MM-DD)',
            multiline=False,
            font_size=14,
            size_hint_x=0.5
        )
        date_input_layout.add_widget(self.start_date_input)
        date_input_layout.add_widget(self.end_date_input)
        date_layout.add_widget(date_input_layout)
        main_layout.add_widget(date_layout)
        
        # Фильтр по сумме
        amount_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50)
        amount_label = Label(
            text='Сумма:',
            size_hint_x=0.3,
            font_size=16,
            bold=True,
            color=(0.2, 0.2, 0.2, 1)
        )
        amount_layout.add_widget(amount_label)
        
        amount_input_layout = BoxLayout(orientation='horizontal', size_hint_x=0.7, spacing=10)
        self.min_amount_input = TextInput(
            hint_text='От (тг)',
            multiline=False,
            input_filter='int',
            font_size=14,
            size_hint_x=0.5
        )
        self.max_amount_input = TextInput(
            hint_text='До (тг)',
            multiline=False,
            input_filter='int',
            font_size=14,
            size_hint_x=0.5
        )
        amount_input_layout.add_widget(self.min_amount_input)
        amount_input_layout.add_widget(self.max_amount_input)
        amount_layout.add_widget(amount_input_layout)
        main_layout.add_widget(amount_layout)
        
        # Результаты фильтрации
        results_label = Label(
            text='Результаты:',
            size_hint_y=None,
            height=30,
            font_size=16,
            bold=True,
            color=(0.2, 0.2, 0.2, 1)
        )
        main_layout.add_widget(results_label)
        
        # Список результатов
        scroll = ScrollView()
        self.results_layout = GridLayout(
            cols=1,
            size_hint_y=None,
            spacing=5
        )
        self.results_layout.bind(minimum_height=self.results_layout.setter('height'))
        scroll.add_widget(self.results_layout)
        main_layout.add_widget(scroll)
        
        # Кнопки
        button_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50, spacing=10)
        
        apply_button = Button(
            text='Применить фильтры',
            size_hint_x=0.5,
            height=50,
            font_size=16,
            bold=True
        )
        apply_button.bind(on_press=self.apply_filters)
        
        # Стилизация кнопки применения
        with apply_button.canvas.before:
            Color(0.2, 0.6, 0.9, 1)  # Синий цвет
            apply_button.rect = RoundedRectangle(
                pos=apply_button.pos,
                size=apply_button.size,
                radius=[8]
            )
        apply_button.bind(pos=self.update_apply_button_rect, size=self.update_apply_button_rect)
        
        close_button = Button(
            text='Закрыть',
            size_hint_x=0.5,
            height=50,
            font_size=16,
            bold=True
        )
        close_button.bind(on_press=self.dismiss)
        
        # Стилизация кнопки закрытия
        with close_button.canvas.before:
            Color(0.7, 0.7, 0.7, 1)  # Серый цвет
            close_button.rect = RoundedRectangle(
                pos=close_button.pos,
                size=close_button.size,
                radius=[8]
            )
        close_button.bind(pos=self.update_close_button_rect, size=self.update_close_button_rect)
        
        button_layout.add_widget(apply_button)
        button_layout.add_widget(close_button)
        main_layout.add_widget(button_layout)
        
        self.content = main_layout
    
    def update_apply_button_rect(self, instance, value):
        """Обновляет прямоугольник кнопки применения."""
        if hasattr(instance, 'rect'):
            instance.rect.pos = instance.pos
            instance.rect.size = instance.size
    
    def update_close_button_rect(self, instance, value):
        """Обновляет прямоугольник кнопки закрытия."""
        if hasattr(instance, 'rect'):
            instance.rect.pos = instance.pos
            instance.rect.size = instance.size
    
    def apply_filters(self, instance):
        """Применяет фильтры с использованием замыканий."""
        try:
            # Начинаем с всех транзакций
            filtered = list(self.transactions)
            
            # Фильтр по категории
            if self.category_spinner.text != 'Все категории':
                category_name = self.category_spinner.text
                category_id = next((cat.id for cat in self.categories if cat.name == category_name), None)
                if category_id:
                    filter_func = by_category(category_id)
                    filtered = [t for t in filtered if filter_func(t)]
            
            # Фильтр по дате
            start_date = self.start_date_input.text.strip()
            end_date = self.end_date_input.text.strip()
            if start_date and end_date:
                filter_func = by_date_range(start_date, end_date)
                filtered = [t for t in filtered if filter_func(t)]
            
            # Фильтр по сумме
            min_amount = self.min_amount_input.text.strip()
            max_amount = self.max_amount_input.text.strip()
            if min_amount and max_amount:
                try:
                    min_val = int(min_amount)
                    max_val = int(max_amount)
                    filter_func = by_amount_range(min_val, max_val)
                    filtered = [t for t in filtered if filter_func(t)]
                except ValueError:
                    self.show_error('Неверный формат суммы')
                    return
            
            # Сохраняем результат
            self.filtered_transactions = tuple(filtered)
            
            # Обновляем отображение результатов
            self.update_results_display()
            
        except Exception as e:
            self.show_error(f'Ошибка при применении фильтров: {str(e)}')
    
    def update_results_display(self):
        """Обновляет отображение результатов фильтрации."""
        self.results_layout.clear_widgets()
        
        if not self.filtered_transactions:
            no_results_label = Label(
                text='Нет транзакций, соответствующих фильтрам',
                size_hint_y=None,
                height=40,
                font_size=14,
                color=(0.6, 0.6, 0.6, 1)
            )
            self.results_layout.add_widget(no_results_label)
            return
        
        # Показываем количество найденных транзакций
        count_label = Label(
            text=f'Найдено транзакций: {len(self.filtered_transactions)}',
            size_hint_y=None,
            height=30,
            font_size=14,
            bold=True,
            color=(0.2, 0.6, 0.2, 1)
        )
        self.results_layout.add_widget(count_label)
        
        # Показываем транзакции
        for transaction in reversed(self.filtered_transactions):
            transaction_widget = self.create_transaction_widget(transaction)
            self.results_layout.add_widget(transaction_widget)
    
    def create_transaction_widget(self, transaction: Transaction):
        """Создает виджет для отображения транзакции."""
        # Основной контейнер
        main_container = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=50,
            padding=[10, 5],
            spacing=10
        )
        
        # Фон для транзакции
        with main_container.canvas.before:
            Color(0.95, 0.95, 0.95, 1)  # Светло-серый фон
            main_container.rect = RoundedRectangle(
                pos=main_container.pos,
                size=main_container.size,
                radius=[8]
            )
        main_container.bind(pos=self.update_transaction_rect, size=self.update_transaction_rect)
        
        # Тип и сумма
        type_text = '+ Доход' if transaction.type == 'income' else '- Расход'
        type_color = (0, 0.6, 0, 1) if transaction.type == 'income' else (0.8, 0.2, 0.2, 1)
        
        type_label = Label(
            text=type_text,
            size_hint_x=0.2,
            color=type_color,
            bold=True,
            font_size=14
        )
        
        amount_label = Label(
            text=f"{transaction.amount:.0f} тг",
            size_hint_x=0.3,
            color=type_color,
            bold=True,
            font_size=14,
            halign='right'
        )
        
        category_label = Label(
            text=transaction.category,
            size_hint_x=0.3,
            color=(0.4, 0.4, 0.4, 1),
            font_size=12
        )
        
        date_label = Label(
            text=transaction.date,
            size_hint_x=0.2,
            color=(0.6, 0.6, 0.6, 1),
            font_size=12
        )
        
        main_container.add_widget(type_label)
        main_container.add_widget(amount_label)
        main_container.add_widget(category_label)
        main_container.add_widget(date_label)
        
        return main_container
    
    def update_transaction_rect(self, instance, value):
        """Обновляет прямоугольник транзакции."""
        if hasattr(instance, 'rect'):
            instance.rect.pos = instance.pos
            instance.rect.size = instance.size
    
    def show_error(self, message):
        """Показывает сообщение об ошибке."""
        error_toast = ErrorToast(message)
        if hasattr(self.content, 'add_widget'):
            self.content.add_widget(error_toast)
        Clock.schedule_once(lambda dt: error_toast.dismiss(), 3)


class ReportPopup(Popup):
    """Popup с отчётами по иерархии категорий."""
    
    def __init__(self, transactions: Tuple[Transaction, ...], categories: Tuple[Category, ...], **kwargs):
        super().__init__(**kwargs)
        self.title = 'Отчёты по категориям'
        self.size_hint = (0.9, 0.8)
        self.transactions = transactions
        self.categories = categories
        self.auto_dismiss = False
        self.setup_ui()
    
    def setup_ui(self):
        """Настройка интерфейса popup."""
        # Основной контейнер
        main_layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        # Заголовок
        title_label = Label(
            text='Расходы по иерархии категорий',
            size_hint_y=None,
            height=40,
            font_size=18,
            bold=True,
            color=(0.2, 0.2, 0.2, 1)
        )
        main_layout.add_widget(title_label)
        
        # Список отчётов
        scroll = ScrollView()
        self.reports_layout = GridLayout(
            cols=1,
            size_hint_y=None,
            spacing=10
        )
        self.reports_layout.bind(minimum_height=self.reports_layout.setter('height'))
        scroll.add_widget(self.reports_layout)
        main_layout.add_widget(scroll)
        
        # Кнопка закрытия
        close_button = Button(
            text='Закрыть',
            size_hint_y=None,
            height=50,
            font_size=16,
            bold=True
        )
        close_button.bind(on_press=self.dismiss)
        
        # Стилизация кнопки закрытия
        with close_button.canvas.before:
            Color(0.7, 0.7, 0.7, 1)  # Серый цвет
            close_button.rect = RoundedRectangle(
                pos=close_button.pos,
                size=close_button.size,
                radius=[8]
            )
        close_button.bind(pos=self.update_close_button_rect, size=self.update_close_button_rect)
        
        main_layout.add_widget(close_button)
        self.content = main_layout
        
        # Генерируем отчёты
        self.generate_reports()
    
    def update_close_button_rect(self, instance, value):
        """Обновляет прямоугольник кнопки закрытия."""
        if hasattr(instance, 'rect'):
            instance.rect.pos = instance.pos
            instance.rect.size = instance.size
    
    def generate_reports(self):
        """Генерирует отчёты по иерархии категорий."""
        # Находим корневые категории расходов
        root_categories = [cat for cat in self.categories if cat.parent_id is None and cat.type == 'expense']
        
        for root_cat in root_categories:
            # Создаем виджет отчёта для корневой категории
            report_widget = self.create_category_report_widget(root_cat)
            self.reports_layout.add_widget(report_widget)
    
    def create_category_report_widget(self, category: Category):
        """Создает виджет отчёта для категории."""
        # Основной контейнер
        main_container = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=120,
            padding=[15, 10],
            spacing=5
        )
        
        # Фон для отчёта
        with main_container.canvas.before:
            Color(0.9, 0.95, 1.0, 1)  # Светло-голубой фон
            main_container.rect = RoundedRectangle(
                pos=main_container.pos,
                size=main_container.size,
                radius=[10]
            )
        main_container.bind(pos=self.update_report_rect, size=self.update_report_rect)
        
        # Название категории
        category_label = Label(
            text=f'{category.name}',
            size_hint_y=None,
            height=30,
            font_size=16,
            bold=True,
            color=(0.2, 0.2, 0.2, 1)
        )
        main_container.add_widget(category_label)
        
        # Сумма расходов (рекурсивно)
        total_expenses = sum_expenses_recursive(self.categories, self.transactions, category.id)
        total_label = Label(
            text=f'Общие расходы: {total_expenses:,.0f} тг',
            size_hint_y=None,
            height=25,
            font_size=14,
            bold=True,
            color=(0.8, 0.2, 0.2, 1)
        )
        main_container.add_widget(total_label)
        
        # Список подкатегорий
        subcategories = flatten_categories(self.categories, category.id)
        if len(subcategories) > 1:  # Есть подкатегории
            subcat_text = ', '.join([cat.name for cat in subcategories[1:]])  # Пропускаем корневую
            subcat_label = Label(
                text=f'Подкатегории: {subcat_text}',
                size_hint_y=None,
                height=20,
                font_size=12,
                color=(0.4, 0.4, 0.4, 1),
                text_size=(None, None),
                halign='left'
            )
            main_container.add_widget(subcat_label)
        
        # Количество транзакций
        category_transactions = [t for t in self.transactions if t.category == category.id and t.type == 'expense']
        count_label = Label(
            text=f'Транзакций: {len(category_transactions)}',
            size_hint_y=None,
            height=20,
            font_size=12,
            color=(0.6, 0.6, 0.6, 1)
        )
        main_container.add_widget(count_label)
        
        return main_container
    
    def update_report_rect(self, instance, value):
        """Обновляет прямоугольник отчёта."""
        if hasattr(instance, 'rect'):
            instance.rect.pos = instance.pos
            instance.rect.size = instance.size

