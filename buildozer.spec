[app]

# (str) Название приложения (на русском)
title = Калькулятор ППУ ПК-150

# (str) Имя пакета (только латиница и цифры)
package.name = ppucalc

# (str) Домен пакета
package.domain = org.ppucalc

# (str) Папка с main.py
source.dir = .

# (list) Включаемые расширения файлов
source.include_exts = py,png,jpg,kv,atlas,ttf

# (str) Версия приложения
version = 1.0

# (list) Зависимости приложения
requirements = python3,kivy

# (str) Ориентация экрана (портретная — удобнее для калькулятора)
orientation = portrait

# (bool) Полноэкранный режим (0 — оставляет системный статус-бар)
fullscreen = 0

# (string) Цвет загрузочного экрана (под тёмную тему)
android.presplash_color = #0D0F14

# (int) Целевой Android API
android.api = 36

# (int) Минимальный поддерживаемый Android API (Android 7.0+)
android.minapi = 24

# (str) Версия Android NDK
android.ndk = 28c

# (int) Минимальный NDK API (совпадает с android.minapi)
android.ndk_api = 24

# (bool) Автоматически принимать лицензии Android SDK (нужно для GitHub Actions)
android.accept_sdk_license = True

# (list) Целевые архитектуры процессоров
android.archs = arm64-v8a, armeabi-v7a

# (bool) Резервное копирование настроек (выбранная тема)
android.allow_backup = True

# (bool) Копировать библиотеки в APK (стандартно True)
android.copy_libs = 1

# (str) Формат debug-сборки
android.debug_artifact = apk

[buildozer]

# (int) Уровень логирования (0 = error, 1 = info, 2 = debug)
log_level = 2

# (int) Предупреждение при запуске от root
warn_on_root = 0
