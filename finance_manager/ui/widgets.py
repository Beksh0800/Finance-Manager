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
from kivy.clock import Clock
from kivy.animation import Animation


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
            
            # Определяем тип
            transaction_type = 'income' if '+ Доход' in type_text else 'expense'
            
            # Сохраняем данные
            self.transaction_data = {
                'amount': amount,
                'type': transaction_type,
                'category': category_text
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

