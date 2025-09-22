"""
Точка входа в приложение "Финансовый менеджер".
"""

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager
from .ui.screens import MainScreen


class FinanceManagerApp(App):
    """Главный класс приложения."""
    
    def build(self):
        """Создает и возвращает корневой виджет приложения."""
        # Создаем менеджер экранов
        sm = ScreenManager()
        
        # Добавляем главный экран
        main_screen = MainScreen(name='main')
        sm.add_widget(main_screen)
        
        # Переходим на главный экран
        sm.current = 'main'
        
        return sm


def main():
    """Запуск приложения."""
    app = FinanceManagerApp()
    app.run()


if __name__ == '__main__':
    main()

