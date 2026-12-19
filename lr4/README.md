# ЛР 4 · Вариант 8 · Песни

## Запуск в Windows

Создайте бота командой /newbot в официальном чате [https://t.me/BotFather](https://t.me/BotFather).
Откройте терминал в распакованной папке lr4. Проверено на Python 3.12.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Вставьте токен в терминал и нажмите Enter. Можно задать BOT_TOKEN через переменные окружения.  
Откройте своего бота в Telegram, нажмите /start.  
Команда /artist ищет по исполнителю, /search и обычный текст ищут по каталогу iTunes. В карточке доступны ссылки, которые вернул сервис. Для работы нужен интернет. Через /settings выберите регион и число результатов. Настройки сохраняются отдельно для каждого пользователя в settings.sqlite.

## Дополнительное задание

```powershell
.\.venv\Scripts\python.exe -m pip install -r analysis-requirements.txt
.\.venv\Scripts\python.exe analysis.py
```

В tracks.csv одна строка соответствует одной из 13 песен Deathconsciousness. Поля position, title и streams содержат номер в альбоме, название и суммарные прослушивания Spotify на 26.11.2026. Порядок взят с [Bandcamp](https://haveanicelife.bandcamp.com/album/deathconsciousness), числа и написание названий с [Kworb](https://kworb.net/spotify/artist/0FRKTwQSToXpCxYMhyUzYY_songs.html). Пятый трек на Bandcamp указан как Telefony. Демо и ремастеры исключены.

Проверяем, связана ли позиция песни с числом прослушиваний монотонно. При нулевой гипотезе ранги прослушиваний случайно распределены по позициям. Скрипт очищает данные, вычисляет коэффициент Спирмена, проверяет его двусторонним перестановочным тестом при уровне значимости 0,05 и сохраняет streams.png. Вывод относится только к этому альбому.

## Проверка

Для автономных тестов выполните `.\.venv\Scripts\python.exe -m unittest -v`.
