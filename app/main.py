"""
Финансовый менеджер - Streamlit приложение
Лабы 1-4: Функциональное программирование
"""

from datetime import datetime

import altair as alt
import pandas as pd
import streamlit as st

from core.domain import Transaction
from core.transforms import (
    account_balance,
    add_transaction,
    count_by_type,
    load_seed,
    total_balance,
    update_budget,
)

# Конфигурация страницы
st.set_page_config(
    page_title="Финансовый менеджер",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Минималистичный CSS дизайн
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Основной фон - чистый светлый */
    .stApp {
        background-color: #f8f9fa;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Боковая панель - светлая минималистичная */
    [data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #e9ecef;
    }
    
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
        color: #495057;
    }
    
    /* Заголовки - простые и четкие */
    h1 {
        color: #1e3a8a !important;
        font-weight: 700 !important;
        font-size: 2.5rem !important;
        letter-spacing: -0.02em;
        margin-bottom: 2rem !important;
    }
    
    h2 {
        color: #1e40af !important;
        font-weight: 600 !important;
        font-size: 1.75rem !important;
        margin-bottom: 1.5rem !important;
    }
    
    h3 {
        color: #495057 !important;
        font-weight: 600 !important;
        font-size: 1.25rem !important;
        margin-bottom: 1rem !important;
    }
    
    /* Метрики - чистые белые карточки */
    [data-testid="stMetric"] {
        background-color: #ffffff;
        border-radius: 8px;
        padding: 1.5rem !important;
        border: 1px solid #e9ecef;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
        transition: box-shadow 0.2s ease;
    }
    
    [data-testid="stMetric"]:hover {
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
    }
    
    [data-testid="stMetricValue"] {
        font-size: 2rem !important;
        font-weight: 700 !important;
        color: #1e3a8a !important;
    }
    
    [data-testid="stMetricLabel"] {
        color: #6c757d !important;
        font-weight: 500 !important;
        font-size: 0.875rem !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    [data-testid="stMetricDelta"] {
        font-weight: 500 !important;
        font-size: 0.875rem !important;
    }
    
    /* Кнопки - минималистичные */
    .stButton button {
        background-color: #2563eb;
        color: white;
        border: none;
        border-radius: 6px;
        padding: 0.625rem 1.5rem;
        font-weight: 500;
        font-size: 0.9375rem;
        transition: all 0.2s ease;
    }
    
    .stButton button:hover {
        background-color: #1d4ed8;
        transform: translateY(-1px);
        box-shadow: 0 2px 8px rgba(37, 99, 235, 0.3);
    }
    
    .stButton button:active {
        transform: translateY(0);
    }
    
    /* Таблицы - чистые */
    [data-testid="stDataFrame"] {
        background-color: #ffffff !important;
        border-radius: 8px;
        overflow: hidden;
        border: 1px solid #e9ecef;
    }
    
    /* Инпуты - простые */
    .stTextInput input, .stNumberInput input, .stSelectbox select {
        background-color: #ffffff;
        border: 1px solid #ced4da;
        border-radius: 6px;
        color: #495057;
        font-weight: 400;
        padding: 0.625rem 1rem;
        transition: border-color 0.2s ease;
    }
    
    .stTextInput input:focus, .stNumberInput input:focus, .stSelectbox select:focus {
        border-color: #495057;
        box-shadow: 0 0 0 3px rgba(73, 80, 87, 0.1);
        outline: none;
    }
    
    /* Вкладки - минималистичные */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0;
        border-bottom: 1px solid #e9ecef;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: transparent;
        color: #6c757d;
        border-radius: 0;
        padding: 12px 24px;
        font-weight: 500;
        border-bottom: 2px solid transparent;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        color: #495057;
    }
    
    .stTabs [aria-selected="true"] {
        color: #2563eb;
        border-bottom-color: #2563eb;
    }
    
    /* Радио кнопки в меню */
    [data-testid="stSidebar"] .stRadio label {
        color: #495057 !important;
        font-weight: 500;
        padding: 12px 16px !important;
        border-radius: 6px;
        transition: all 0.2s ease;
        cursor: pointer;
        margin: 4px 0 !important;
        border: 1px solid transparent;
    }
    
    [data-testid="stSidebar"] .stRadio label:hover {
        background-color: #f8f9fa;
    }
    
    [data-testid="stSidebar"] .stRadio input:checked ~ label {
        background-color: #2563eb !important;
        color: #ffffff !important;
        font-weight: 600 !important;
    }
    
    /* Инфо-блоки - простые */
    .stInfo {
        background-color: #e7f3ff;
        color: #004085;
        border-radius: 6px;
        border-left: 4px solid #0c5cbf;
        padding: 1rem 1.25rem;
    }
    
    .stSuccess {
        background-color: #d4edda;
        color: #155724;
        border-radius: 6px;
        border-left: 4px solid #28a745;
        padding: 1rem 1.25rem;
    }
    
    .stWarning {
        background-color: #fff3cd;
        color: #856404;
        border-radius: 6px;
        border-left: 4px solid #ffc107;
        padding: 1rem 1.25rem;
    }
    
    .stError {
        background-color: #f8d7da;
        color: #721c24;
        border-radius: 6px;
        border-left: 4px solid #dc3545;
        padding: 1rem 1.25rem;
    }
    
    /* Разделители */
    hr {
        border: none;
        height: 1px;
        background-color: #e9ecef;
        margin: 2rem 0;
    }
    
    /* Графики */
    [data-testid="stArrowVegaLiteChart"] {
        background-color: #ffffff;
        border-radius: 8px;
        padding: 1.5rem;
        border: 1px solid #e9ecef;
    }
    
    /* Фон самих графиков Altair */
    [data-testid="stArrowVegaLiteChart"] canvas,
    [data-testid="stArrowVegaLiteChart"] .vega-embed {
        background-color: #ffffff !important;
    }
    
    /* Код блоки */
    code {
        background-color: #f8f9fa !important;
        color: #495057 !important;
        padding: 2px 6px;
        border-radius: 4px;
        font-family: 'Courier New', monospace;
        font-size: 0.875em;
    }
    
    pre {
        background-color: #f8f9fa !important;
        border-radius: 6px;
        padding: 1rem;
        border: 1px solid #e9ecef;
    }
    
    /* Текст */
    p, li, span {
        color: #495057;
        line-height: 1.6;
    }
    
    /* Заголовок в сайдбаре */
    [data-testid="stSidebar"] h1 {
        color: #1e3a8a !important;
        text-align: center;
        font-size: 1.5rem !important;
        font-weight: 700 !important;
        margin-bottom: 2rem !important;
        padding-bottom: 1rem;
        border-bottom: 1px solid #e9ecef;
    }
    
    /* Date Input */
    .stDateInput input {
        background-color: #ffffff;
        border: 1px solid #ced4da;
        border-radius: 6px;
        color: #495057;
        padding: 0.625rem 1rem;
    }
    
    /* Скроллбары */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f8f9fa;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #ced4da;
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #adb5bd;
    }
    
    /* Контейнер */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }
    
    /* Caption */
    .caption {
        color: #6c757d !important;
        font-size: 0.875rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# Вспомогательная функция для перевода типов
def translate_type(type_en: str) -> str:
    """Перевод типа категории/транзакции на русский"""
    translations = {
        "expense": "Расход",
        "income": "Доход",
    }
    return translations.get(type_en, type_en)


# Загрузка данных (кэшируем)
@st.cache_data
def load_data():
    """Загрузка данных из seed.json"""
    return load_seed("data/seed.json")


# Инициализация данных
if "accounts" not in st.session_state:
    accounts, categories, transactions, budgets = load_data()
    st.session_state.accounts = accounts
    st.session_state.categories = categories
    st.session_state.transactions = transactions
    st.session_state.budgets = budgets


# Бургер-меню (боковая панель)
st.sidebar.title("💰 Финансовый менеджер")
st.sidebar.markdown("---")

menu_option = st.sidebar.radio(
    "Навигация",
    [
        "📊 Обзор",
        "📁 Данные",
        "⚙️ Функции",
        "🔄 Фильтры",
        "📈 Отчёты",
        "ℹ️ О проекте",
    ],
)

st.sidebar.markdown("---")
st.sidebar.info("**Лабы 1-4**: Функциональное программирование на Python")


# ===== ОБЗОР =====
if menu_option == "📊 Обзор":
    st.title("📊 Обзор финансов")
    st.markdown("---")

    # Получаем данные из session_state
    accounts = st.session_state.accounts
    categories = st.session_state.categories
    transactions = st.session_state.transactions
    budgets = st.session_state.budgets

    # Метрики (используем чистые функции)
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="📁 Счетов",
            value=count_by_type(accounts),
        )

    with col2:
        st.metric(
            label="🏷️ Категорий",
            value=count_by_type(categories),
        )

    with col3:
        st.metric(
            label="💳 Транзакций",
            value=count_by_type(transactions),
        )

    with col4:
        # Суммарный баланс через reduce
        total_bal = total_balance(accounts, transactions)
        st.metric(
            label="💰 Общий баланс",
            value=f"{total_bal / 100:,.0f} ₸",
        )

    st.markdown("---")

    # Балансы по счетам
    st.subheader("💵 Балансы счетов")

    # Создаём красивые карточки для каждого счёта
    cols = st.columns(len(accounts))
    for idx, acc in enumerate(accounts):
        bal = account_balance(transactions, acc.id)
        with cols[idx]:
            st.metric(
                label=f"💳 {acc.name}",
                value=f"{bal / 100:,.0f} ₸",
                delta=f"{acc.currency}",
            )

    # Добавляем график распределения
    st.markdown("---")
    balance_data = []
    for acc in accounts:
        bal = account_balance(transactions, acc.id)
        balance_data.append(
            {
                "Счёт": acc.name,
                "Баланс": bal / 100,
            }
        )

    if balance_data:
        df = pd.DataFrame(balance_data)
        chart = (
            alt.Chart(df)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X("Счёт:N", title="", axis=alt.Axis(labelAngle=0, labelFontSize=13, labelColor="#495057")),
                y=alt.Y("Баланс:Q", title="Баланс (₸)", axis=alt.Axis(labelFontSize=12, labelColor="#6c757d", gridColor="#e9ecef")),
                color=alt.Color(
                    "Счёт:N",
                    scale=alt.Scale(range=["#3b82f6", "#60a5fa", "#93c5fd"]),
                    legend=None,
                ),
                tooltip=[
                    alt.Tooltip("Счёт:N", title="Счёт"),
                    alt.Tooltip("Баланс:Q", title="Баланс", format=",.0f"),
                ],
            )
            .properties(height=300, background="#ffffff")
            .configure(background="#ffffff")
            .configure_view(strokeWidth=0, fill="#ffffff")
            .configure_axis(
                grid=True, 
                gridColor="#e9ecef", 
                domainColor="#dee2e6", 
                tickColor="#dee2e6",
                labelColor="#495057",
                titleColor="#495057"
            )
        )
        st.altair_chart(chart, use_container_width=True)

    st.markdown("---")

    # Статистика по доходам и расходам
    st.subheader("📈 Доходы и расходы")

    # Считаем итоги
    total_income = sum(t.amount for t in transactions if t.amount > 0)
    total_expenses = sum(abs(t.amount) for t in transactions if t.amount < 0)
    net_balance = total_income - total_expenses

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(
            label="✅ Всего доходов",
            value=f"{total_income / 100:,.0f} ₸",
            delta="За весь период",
        )
    with col2:
        st.metric(
            label="❌ Всего расходов",
            value=f"{total_expenses / 100:,.0f} ₸",
            delta="За весь период",
        )
    with col3:
        status = "Профицит" if net_balance > 0 else "Дефицит"
        st.metric(
            label="📊 Чистый баланс",
            value=f"{net_balance / 100:,.0f} ₸",
            delta=status,
            delta_color="normal" if net_balance > 0 else "inverse",
        )

    # График доходов vs расходов
    st.markdown("---")
    st.subheader("📊 График доходов и расходов")

    comparison_df = pd.DataFrame(
        {
            "Категория": ["Доходы", "Расходы"],
            "Сумма": [total_income / 100, total_expenses / 100],
        }
    )
    chart = (
        alt.Chart(comparison_df)
        .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, size=100)
        .encode(
            x=alt.X("Категория:N", title="", axis=alt.Axis(labelAngle=0, labelFontSize=13, labelColor="#495057")),
            y=alt.Y("Сумма:Q", title="Сумма (₸)", axis=alt.Axis(labelFontSize=12, labelColor="#6c757d", gridColor="#e9ecef")),
            color=alt.Color(
                "Категория:N",
                scale=alt.Scale(domain=["Доходы", "Расходы"], range=["#28a745", "#dc3545"]),
                legend=None,
            ),
            tooltip=[
                alt.Tooltip("Категория:N", title="Тип"),
                alt.Tooltip("Сумма:Q", title="Сумма", format=",.0f"),
            ],
        )
        .properties(height=300, background="#ffffff")
        .configure(background="#ffffff")
        .configure_view(strokeWidth=0, fill="#ffffff")
        .configure_axis(
            grid=True, 
            gridColor="#e9ecef", 
            domainColor="#dee2e6", 
            tickColor="#dee2e6",
            labelColor="#495057",
            titleColor="#495057"
        )
    )
    st.altair_chart(chart, use_container_width=True)


# ===== ДАННЫЕ =====
elif menu_option == "📁 Данные":
    st.title("📁 Данные")
    st.markdown("---")

    # Получаем данные
    accounts = st.session_state.accounts
    categories = st.session_state.categories
    transactions = st.session_state.transactions
    budgets = st.session_state.budgets

    # Вкладки для разных типов данных
    tab1, tab2, tab3, tab4 = st.tabs(["💳 Счета", "🏷️ Категории", "📝 Транзакции", "💰 Бюджеты"])

    with tab1:
        st.subheader("Счета")
        acc_data = [
            {
                "ID": a.id,
                "Название": a.name,
                "Начальный баланс": f"{a.balance / 100:,.0f} ₸",
                "Валюта": a.currency,
            }
            for a in accounts
        ]
        st.dataframe(pd.DataFrame(acc_data), use_container_width=True)

    with tab2:
        st.subheader("Категории")
        cat_data = [
            {
                "ID": c.id,
                "Название": c.name,
                "Родитель": c.parent_id if c.parent_id else "—",
                "Тип": translate_type(c.type),
            }
            for c in categories
        ]
        st.dataframe(pd.DataFrame(cat_data), use_container_width=True)

    with tab3:
        st.subheader("Транзакции")
        trans_data = [
            {
                "ID": t.id,
                "Счёт": t.account_id,
                "Категория": t.cat_id,
                "Сумма": f"{t.amount / 100:,.0f} ₸",
                "Дата": t.ts[:10],
                "Примечание": t.note,
            }
            for t in transactions[:50]  # Показываем первые 50
        ]
        st.dataframe(pd.DataFrame(trans_data), use_container_width=True)
        st.caption(f"Показано 50 из {len(transactions)} транзакций")

    with tab4:
        st.subheader("Бюджеты")
        bud_data = [
            {
                "ID": b.id,
                "Категория": b.cat_id,
                "Лимит": f"{b.limit / 100:,.0f} ₸",
                "Период": "Месяц" if b.period == "month" else "Неделя",
            }
            for b in budgets
        ]
        st.dataframe(pd.DataFrame(bud_data), use_container_width=True)


# ===== ФУНКЦИИ =====
elif menu_option == "⚙️ Функции":
    st.title("⚙️ Функциональное ядро")
    st.markdown("---")

    st.subheader("🧪 Демонстрация чистых функций (Лаба №1)")

    # Получаем данные
    accounts = st.session_state.accounts
    categories = st.session_state.categories
    transactions = st.session_state.transactions
    budgets = st.session_state.budgets

    # Демо 1: Добавление транзакции
    st.markdown("### ➕ Добавление транзакции")
    st.code(
        """
# Чистая функция - возвращает новый кортеж
new_trans = add_transaction(transactions, new_transaction)
    """
    )

    col1, col2 = st.columns(2)
    with col1:
        st.info(f"Текущее количество транзакций: **{len(transactions)}**")

    with col2:
        if st.button("Добавить тестовую транзакцию"):
            new_t = Transaction(
                id=f"t_new_{len(transactions)}",
                account_id=accounts[0].id,
                cat_id="cat_food_groceries",
                amount=-500000,
                ts=datetime.now().isoformat(),
                note="Тестовая транзакция",
            )
            st.session_state.transactions = add_transaction(transactions, new_t)
            st.success("✅ Транзакция добавлена!")
            st.rerun()

    st.markdown("---")

    # Демо 2: Обновление бюджета
    st.markdown("### 💰 Обновление бюджета")
    st.code(
        """
# Чистая функция - создаёт новый Budget объект
new_budgets = update_budget(budgets, budget_id, new_limit)
    """
    )

    if budgets:
        selected_budget = st.selectbox(
            "Выберите бюджет",
            options=budgets,
            format_func=lambda b: f"{b.id} - {b.cat_id} (лимит: {b.limit / 100:,.0f})",
        )

        new_limit = st.number_input(
            "Новый лимит (₸)",
            min_value=0,
            value=int(selected_budget.limit / 100),
            step=1000,
        )

        if st.button("Обновить бюджет"):
            new_limit_tiyn = new_limit * 100
            st.session_state.budgets = update_budget(budgets, selected_budget.id, new_limit_tiyn)
            st.success(f"✅ Бюджет {selected_budget.id} обновлён!")
            st.rerun()

    st.markdown("---")

    # Демо 3: Расчёт баланса через reduce
    st.markdown("### 📊 Расчёт баланса (через reduce)")
    st.code(
        """
# Использует functools.reduce для суммирования
balance = account_balance(transactions, account_id)
    """
    )

    selected_acc = st.selectbox(
        "Выберите счёт",
        options=accounts,
        format_func=lambda a: f"{a.name} ({a.currency})",
    )

    if st.button("Рассчитать баланс"):
        bal = account_balance(transactions, selected_acc.id)
        st.success(f"💰 Баланс счёта **{selected_acc.name}**: **{bal / 100:,.0f} ₸**")

    st.markdown("---")

    # Демо 4: Maybe/Either (Лаба №4)
    st.markdown("### 🛡️ Безопасная валидация (Maybe/Either) - Лаба №4")

    st.markdown("**Добавление транзакции с валидацией**")

    # Импорты для Лабы №4
    from core.transforms import (
        check_budget,
        safe_category,
        validate_transaction,
    )

    col1, col2 = st.columns(2)

    with col1:
        # Выбор счёта
        sel_account = st.selectbox(
            "Счёт для транзакции",
            options=accounts,
            format_func=lambda a: f"{a.name}",
            key="new_trans_account",
        )

        # Выбор категории
        sel_category = st.selectbox(
            "Категория",
            options=categories,
            format_func=lambda c: f"{c.name} ({translate_type(c.type)})",
            key="new_trans_category",
        )

    with col2:
        # Сумма
        amount_input = st.number_input(
            "Сумма (₸)", min_value=-1000000, max_value=1000000, value=-1000, step=100
        )

        # Примечание
        note_input = st.text_input("Примечание", value="Тестовая транзакция")

    if st.button("✅ Валидировать и добавить транзакцию", key="validate_trans"):
        from datetime import datetime

        # Создаём новую транзакцию
        new_trans = Transaction(
            id=f"t_validated_{len(transactions)}",
            account_id=sel_account.id,
            cat_id=sel_category.id,
            amount=amount_input * 100,  # В тиыны
            ts=datetime.now().isoformat(),
            note=note_input,
        )

        # Валидация через Either
        validation = validate_transaction(new_trans, accounts, categories)

        if validation.is_right():
            st.success("✅ Транзакция валидна!")

            # Проверяем бюджет
            budgets = st.session_state.budgets
            related_budgets = tuple(filter(lambda b: b.cat_id == sel_category.id, budgets))

            if related_budgets:
                budget_check = check_budget(related_budgets[0], transactions)

                if budget_check.is_left():
                    error = budget_check.left_or_else({})
                    st.warning(
                        f"⚠️ Превышение бюджета: {error.get('spent', 0) / 100:,.0f} ₸ "
                        f"из {error.get('limit', 0) / 100:,.0f} ₸ "
                        f"({error.get('percentage', 0)}%)"
                    )
                else:
                    st.info("💰 Бюджет в норме")

            # Добавляем транзакцию
            st.session_state.transactions = add_transaction(transactions, new_trans)
            st.success("🎉 Транзакция добавлена в систему!")
        else:
            # Показываем ошибку через Either (Left)
            error = validation.left_or_else({})
            error_type = error.get("error", "unknown")

            if error_type == "account_not_found":
                st.error(f"❌ Счёт не найден: {error.get('account_id')}")
            elif error_type == "category_not_found":
                st.error(f"❌ Категория не найдена: {error.get('cat_id')}")
            elif error_type == "invalid_amount":
                st.error("❌ Сумма не может быть нулевой")
            else:
                st.error(f"❌ Ошибка валидации: {error}")

    st.markdown("---")

    # Демонстрация Maybe
    st.markdown("**Демонстрация Maybe: поиск категории**")

    search_cat_id = st.text_input("Введите ID категории для поиска", value="cat_food")

    if st.button("🔍 Найти категорию", key="find_cat"):
        result = safe_category(categories, search_cat_id)

        if result.is_some():
            cat = result.get_or_else(None)
            st.success(f"✅ Найдена: **{cat.name}** ({cat.type})")
        else:
            st.warning(f"⚠️ Категория с ID '{search_cat_id}' не найдена")

    st.code(
        """
# Пример использования Maybe
result = safe_category(categories, "cat_food")

if result.is_some():
    category = result.get_or_else(None)
    print(f"Найдена: {category.name}")
else:
    print("Категория не найдена")
    """
    )


# ===== ФИЛЬТРЫ =====
elif menu_option == "🔄 Фильтры":
    st.title("🔄 Фильтрация данных")
    st.markdown("---")

    st.subheader("🔍 Фильтры транзакций (Лаба №2)")

    # Импортируем функции для Лабы №2
    from core.transforms import (
        by_account,
        by_amount_range,
        by_category,
        by_date_range,
        by_type,
        combine_filters,
        filter_transactions,
    )

    # Получаем данные
    accounts = st.session_state.accounts
    categories = st.session_state.categories
    transactions = st.session_state.transactions

    # Фильтры
    col1, col2, col3 = st.columns(3)

    with col1:
        # Фильтр по типу
        trans_type = st.selectbox("Тип транзакции", ["Все", "Доходы", "Расходы"])

    with col2:
        # Фильтр по счёту
        selected_account = st.selectbox(
            "Счёт",
            options=["Все"] + list(accounts),
            format_func=lambda a: a.name if a != "Все" else "Все",
        )

    with col3:
        # Фильтр по категории
        selected_category = st.selectbox(
            "Категория",
            options=["Все"] + list(categories),
            format_func=lambda c: c.name if c != "Все" else "Все",
        )

    # Диапазон дат
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Дата от", value=None)
    with col2:
        end_date = st.date_input("Дата до", value=None)

    # Диапазон сумм
    col1, col2 = st.columns(2)
    with col1:
        min_amount = st.number_input("Сумма от (₸)", min_value=0, value=0, step=100)
    with col2:
        max_amount = st.number_input("Сумма до (₸)", min_value=0, value=1000000, step=1000)

    # Применение фильтров через замыкания
    filters = []

    if trans_type == "Доходы":
        filters.append(by_type("income"))
    elif trans_type == "Расходы":
        filters.append(by_type("expense"))

    if selected_account != "Все":
        filters.append(by_account(selected_account.id))

    if selected_category != "Все":
        filters.append(by_category(selected_category.id))

    if start_date and end_date:
        filters.append(
            by_date_range(start_date.isoformat() + "T00:00:00", end_date.isoformat() + "T23:59:59")
        )

    if min_amount > 0 or max_amount < 1000000:
        filters.append(by_amount_range(min_amount * 100, max_amount * 100))

    # Комбинируем фильтры
    if filters:
        combined = combine_filters(*filters)
        filtered = filter_transactions(transactions, combined)
    else:
        filtered = transactions

    # Отображение результатов
    st.markdown("---")
    st.subheader(f"📊 Результаты фильтрации: {len(filtered)} транзакций")

    if filtered:
        trans_data = [
            {
                "ID": t.id,
                "Счёт": t.account_id,
                "Категория": t.cat_id,
                "Сумма": f"{t.amount / 100:,.0f} ₸",
                "Дата": t.ts[:10],
                "Примечание": t.note,
            }
            for t in filtered[:50]
        ]
        st.dataframe(pd.DataFrame(trans_data), use_container_width=True)

        if len(filtered) > 50:
            st.caption(f"Показано 50 из {len(filtered)} транзакций")

        # Статистика
        col1, col2, col3 = st.columns(3)
        with col1:
            total = sum(t.amount for t in filtered)
            st.metric("Итого", f"{total / 100:,.0f} ₸")
        with col2:
            income = sum(t.amount for t in filtered if t.amount > 0)
            st.metric("Доходы", f"{income / 100:,.0f} ₸")
        with col3:
            expenses = sum(abs(t.amount) for t in filtered if t.amount < 0)
            st.metric("Расходы", f"{expenses / 100:,.0f} ₸")
    else:
        st.info("Нет транзакций, соответствующих фильтрам")


# ===== ОТЧЁТЫ =====
elif menu_option == "📈 Отчёты":
    st.title("📈 Отчёты")
    st.markdown("---")

    # Вкладки для разных типов отчётов
    tab1, tab2 = st.tabs(["🌳 Иерархия категорий", "🔮 Прогнозы (cached)"])

    # === Лаба №2: Иерархия категорий ===
    with tab1:
        st.subheader("🌳 Отчёт по иерархии категорий (Лаба №2)")

        # Импортируем рекурсивные функции
        from core.domain import Category
        from core.recursion import (
            count_categories_recursive,
            flatten_categories,
            get_category_depth,
            sum_expenses_recursive,
        )
        from core.transforms import by_category, filter_transactions

        # Получаем данные
        categories = st.session_state.categories
        transactions = st.session_state.transactions

        # Выбор корневой категории
        root_categories = tuple(
            filter(lambda c: c.parent_id is None and c.type == "expense", categories)
        )

        selected_root = st.selectbox(
            "Выберите категорию",
            options=root_categories,
            format_func=lambda c: f"🏷️ {c.name}",
        )

        if selected_root:
            st.markdown("---")

            # Получаем дерево категорий через рекурсию
            subtree = flatten_categories(categories, selected_root.parent_id)
            subtree_for_root = [
                c
                for c in subtree
                if c.id == selected_root.id
                or c.parent_id == selected_root.id
                or any(
                    parent.parent_id == selected_root.id
                    for parent in subtree
                    if parent.id == c.parent_id
                )
            ]

            # Подсчёт расходов через рекурсию
            total_expenses = sum_expenses_recursive(categories, transactions, selected_root.id)

            # Метрики
            col1, col2, col3 = st.columns(3)

            with col1:
                count = count_categories_recursive(categories, selected_root.id)
                st.metric("Подкатегорий", count)

            with col2:
                depth = get_category_depth(categories, selected_root.id)
                st.metric("Глубина", depth)

            with col3:
                st.metric("Расходы", f"{total_expenses / 100:,.0f} ₸")

            st.markdown("---")

            # Дерево категорий
            st.subheader("🌳 Структура категорий")

            # Отображаем дерево
            def display_category_tree(cat: Category, level: int = 0):
                indent = "  " * level
                expenses = sum_expenses_recursive(categories, transactions, cat.id)
                prefix = "└─ " if level > 0 else ""
                st.write(f"{indent}{prefix}📁 **{cat.name}** — {expenses / 100:,.0f} ₸")

                # Рекурсивно отображаем детей
                children = tuple(filter(lambda c: c.parent_id == cat.id, categories))
                for child in children:
                    display_category_tree(child, level + 1)

            display_category_tree(selected_root)

            st.markdown("---")

            # Транзакции категории
            st.subheader("📝 Транзакции категории")

            cat_filter = by_category(selected_root.id)
            cat_trans = filter_transactions(transactions, cat_filter)
            expense_trans = tuple(filter(lambda t: t.amount < 0, cat_trans))

            if expense_trans:
                trans_data = [
                    {
                        "Дата": t.ts[:10],
                        "Сумма": f"{abs(t.amount) / 100:,.0f} ₸",
                        "Примечание": t.note,
                    }
                    for t in expense_trans[:20]
                ]
                st.dataframe(pd.DataFrame(trans_data), use_container_width=True)

                if len(expense_trans) > 20:
                    st.caption(f"Показано 20 из {len(expense_trans)} транзакций")
            else:
                st.info("Нет транзакций в этой категории")

    # === Лаба №3: Прогнозы с мемоизацией ===
    with tab2:
        st.subheader("🔮 Прогнозы расходов (Лаба №3)")

        # Импортируем функции мемоизации
        from core.memo import benchmark_forecast, clear_cache, forecast_expenses, get_cache_info

        # Получаем данные
        categories = st.session_state.categories
        transactions = st.session_state.transactions

        # Выбор категории для прогноза
        expense_cats = tuple(filter(lambda c: c.type == "expense", categories))

        selected_cat = st.selectbox(
            "Выберите категорию для прогноза",
            options=expense_cats,
            format_func=lambda c: f"🏷️ {c.name}",
            key="forecast_cat",
        )

        periods = st.slider("Количество месяцев для анализа", min_value=1, max_value=6, value=3)

        col1, col2 = st.columns(2)

        with col1:
            if st.button("📊 Рассчитать прогноз"):
                # Простой прогноз с кэшем
                result = forecast_expenses(selected_cat.id, transactions, periods)
                st.success(f"💰 Прогноз расходов: **{result / 100:,.0f} ₸/месяц**")

                # Показываем информацию о кэше
                cache_info = get_cache_info()
                st.info(
                    f"🗃️ Кэш: {cache_info['hits']} попаданий, "
                    f"{cache_info['misses']} промахов, "
                    f"{cache_info['currsize']}/{cache_info['maxsize']} записей"
                )

        with col2:
            if st.button("🗑️ Очистить кэш"):
                clear_cache()
                st.success("✅ Кэш очищен!")

        st.markdown("---")

        # Бенчмарк производительности
        st.subheader("⚡ Бенчмарк производительности кэша")

        iterations = st.number_input(
            "Количество повторных вызовов", min_value=2, max_value=20, value=5
        )

        if st.button("🚀 Запустить бенчмарк"):
            with st.spinner("Выполняется бенчмарк..."):
                benchmark = benchmark_forecast(selected_cat.id, transactions, periods, iterations)

            st.markdown("---")

            # Результаты бенчмарка
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Без кэша", f"{benchmark['time_no_cache_ms']:.2f} ms")

            with col2:
                st.metric("С кэшем", f"{benchmark['time_cached_ms']:.2f} ms")

            with col3:
                st.metric(
                    "Ускорение",
                    f"{benchmark['speedup']:.2f}x",
                    delta=f"-{100 - (100 / benchmark['speedup']):.0f}% времени",
                )

            st.markdown("---")

            # График сравнения
            chart_data = pd.DataFrame(
                {
                    "Метод": ["Без кэша", "С кэшем"],
                    "Время (ms)": [
                        benchmark["time_no_cache_ms"],
                        benchmark["time_cached_ms"],
                    ],
                }
            )

            chart = (
                alt.Chart(chart_data)
                .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, size=100)
                .encode(
                    x=alt.X("Метод:N", title="", axis=alt.Axis(labelAngle=0, labelFontSize=13, labelColor="#495057")),
                    y=alt.Y("Время (ms):Q", title="Время (ms)", axis=alt.Axis(labelFontSize=12, labelColor="#6c757d", gridColor="#e9ecef")),
                    color=alt.Color(
                        "Метод:N",
                        scale=alt.Scale(
                            domain=["Без кэша", "С кэшем"], range=["#dc3545", "#28a745"]
                        ),
                        legend=None,
                    ),
                    tooltip=[
                        alt.Tooltip("Метод:N", title="Метод"),
                        alt.Tooltip("Время (ms):Q", title="Время", format=".2f"),
                    ],
                )
                .properties(height=300, background="#ffffff")
                .configure(background="#ffffff")
                .configure_view(strokeWidth=0, fill="#ffffff")
                .configure_axis(
                    grid=True, 
                    gridColor="#e9ecef", 
                    domainColor="#dee2e6", 
                    tickColor="#dee2e6",
                    labelColor="#495057",
                    titleColor="#495057"
                )
            )
            st.altair_chart(chart, use_container_width=True)

            # Детали
            st.markdown("### 📋 Детали")
            st.write(f"- **Результат прогноза**: {benchmark['result'] / 100:,.0f} ₸")
            st.write(f"- **Попаданий в кэш**: {benchmark['cache_hits']}")
            st.write(f"- **Промахов кэша**: {benchmark['cache_misses']}")
            st.write(f"- **Размер кэша**: {benchmark['cache_size']}")

            st.success(f"✅ Кэш ускорил выполнение в **{benchmark['speedup']:.2f} раз**!")


# ===== О ПРОЕКТЕ =====
elif menu_option == "ℹ️ О проекте":
    st.title("ℹ️ О проекте")
    st.markdown("---")

    st.markdown(
        """
    ## 💰 Финансовый менеджер

    **Описание**: Одностраничное веб-приложение (SPA) для управления личными финансами.

    ### Функционал
    - 📊 Управление счетами, категориями, транзакциями
    - 💰 Бюджетирование и контроль расходов
    - 📈 Отчёты и аналитика
    - 🔍 Фильтрация и поиск транзакций
    - 🔮 Прогнозирование расходов

    ### Технологии
    - **Python 3.11+**: Функциональное программирование
    - **Streamlit**: Веб-интерфейс
    - **pytest**: Тестирование
    - **black/ruff**: Форматирование и линтинг

    ### Принципы функционального программирования
    - ✅ Чистые функции
    - ✅ Иммутабельные данные
    - ✅ Higher-Order Functions (HOF)
    - ✅ Замыкания (Closures)
    - ✅ Рекурсия
    - ✅ Мемоизация
    - ✅ Монады (Maybe/Either)

    ### Реализованные лабораторные работы
    - **Лаба №1**: Чистые функции + неизменяемость + HOF
    - **Лаба №2**: Лямбда и замыкания + рекурсия
    - **Лаба №3**: Продвинутая рекурсия + мемоизация
    - **Лаба №4**: Функциональные паттерны (Maybe/Either)

    ### Статистика
    - **Тестов**: 41 (все проходят ✅)
    - **Модулей**: 8 основных файлов
    - **Качество кода**: 100% (black + ruff)

    ---

    🇰🇿 **Валюта**: Казахстанский тенге (KZT)

    📅 **Данные**: 2025 год
    """
    )
