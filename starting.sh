
PROJECT_DIR=$(pwd)

echo "--- Активация окружения и запуск ---"

# 1. Запуск Django сервера в фоновой сессии 'django'
screen -dmS django bash -c "source $PROJECT_DIR/venv/bin/activate && python3 manage.py runserver 0.0.0.0:81"
echo "Django запущен на порту 81 (сессия screen: django)"

# 2. Запуск Бота в фоновой сессии 'bot'
screen -dmS telegram_bot bash -c "source $PROJECT_DIR/venv/bin/activate && python3 manage.py run_bot"
echo "Бот запущен (сессия screen: telegram_bot)"

echo "-----------------------------------"
echo "Чтобы посмотреть работу сервера: screen -r django"
echo "Чтобы посмотреть работу бота: screen -r telegram_bot"
echo "Чтобы выйти из просмотра, не выключая процесс: Ctrl+A, затем D"