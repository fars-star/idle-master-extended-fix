# Сборка и проверка

Исходный проект — [Idle Master Extended 1.10.0](https://github.com/jonas-med-ett-s/idle_master_extended/tree/v1.10.0). Полный исходный код находится в каталоге `Source` внутри [пакета R2](../packages/IdleMasterExtended-1.10.0-R2-win-x86.zip).

| Компонент | Изменения | Проверка |
| --- | --- | --- |
| Главное окно | [frmMain.cs](gui/frmMain.cs) · [Сравнение с оригиналом](gui/changes.diff) | [Смена настроек, пауза, таймеры](gui/Regression.cs) |
| Помощник | [Изменение конструктора](cover.diff) · [Воспроизведение](reproduce.py) | [Обработка ошибок загрузки обложек](tests.py) |

## Готовая сборка

В корне репозитория запустите `python verify.py` с Python 3.9 или новее. Проверка сверяет хеши, структуру ZIP, исходники и отсутствие заполненных полей авторизации. На Windows доступны также следующие команды.

| Команда | Действие |
| --- | --- |
| `START.cmd --verify` | Проверяет SHA-256 архива |
| `START.cmd --prepare` | Распаковывает программу и проверяет каждый файл без запуска |
| `START.cmd --folder` | Открывает папку приложения |

## Главное окно

Требуются Windows, Visual Studio Build Tools с MSBuild, компилятор C# и .NET Framework 4.8 Targeting Pack. В PowerShell из корня репозитория выполните

```powershell
.\fix\gui\Build.ps1
```

Сценарий использует зависимости из проверенного пакета, собирает WinForms под x86 и запускает тесты во временной папке. Результат — `build\gui\IdleMasterExtended.exe`. Для теста уже упакованной версии выполните `.\fix\gui\Build.ps1 -TestPackage`. В тестах вместо игрового процесса работает [локальная заглушка](gui/FakeIdle.cs). Для тестов не нужен аккаунт Steam.

## Вспомогательный процесс

Поместите исходный `steam-idle.exe` из [оригинального релиза](https://github.com/jonas-med-ett-s/idle_master_extended/releases/tag/v1.10.0) в отдельную пустую папку вместе с `reproduce.py` и `tests.py`. В этой папке выполните

```powershell
New-Item -ItemType Directory -Path dist
python reproduce.py steam-idle.exe dist/steam-idle.exe
python tests.py
```

Сценарий принимает только исходный файл известной версии и записывает результат в новый файл. Подробности и уведомления об авторских правах приведены в `Source/Helper/Build.txt` внутри ZIP.
