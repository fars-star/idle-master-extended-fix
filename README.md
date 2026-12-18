<p align="center">
  <img src=".github/idle-master.png" width="84" height="84" alt="">
</p>
<h1 align="center">Idle Master Extended Fix</h1>
<p align="center">
  Неофициальная версия <a href="https://github.com/jonas-med-ett-s/idle_master_extended">Idle Master Extended</a> для Windows<br>
  с исправлениями запуска игр и переключения очереди в Fast Mode
</p>
<p align="center">
  <a href="https://github.com/fars-star/idle-master-extended-fix/releases/latest"><img alt="Релиз 1.10.0 R2" src="https://img.shields.io/badge/release-1.10.0%20R2-278653"></a>
  <img alt="Windows x86" src="https://img.shields.io/badge/Windows-x86-2878C8">
  <img alt=".NET Framework 4.8" src="https://img.shields.io/badge/.NET%20Framework-4.8-6540B8">
  <a href="LICENSE"><img alt="GPL v2" src="https://img.shields.io/badge/license-GPL%20v2-53616E"></a>
</p>
<p align="center">
  <strong><a href="https://github.com/fars-star/idle-master-extended-fix/releases/download/v1.10.0-r2/IdleMasterExtended-1.10.0-R2-win-x86.zip">Скачать для Windows (ZIP, 1,84 МиБ)</a></strong>
  &nbsp; · &nbsp; <a href="https://github.com/fars-star/idle-master-extended-fix/releases/latest">Последний релиз</a>
  &nbsp; · &nbsp; <a href="CHANGELOG.md">История изменений</a>
  &nbsp; · &nbsp; <a href="fix/README.md">Сборка из исходников</a>
</p>

Idle Master находит игры, в которых ещё могут выпасть коллекционные карточки Steam, имитирует запуск этих игр и периодически проверяет, сколько карточек осталось. Количество и время выпадения определяет Steam.

> [!WARNING]
> [Раздел 4 соглашения Steam](https://store.steampowered.com/subscriber_agreement/?l=russian#4) запрещает автоматизацию, включая получение наград без участия игрока. Использование программы может привести к ограничению или закрытию аккаунта.

## Быстрый запуск

Понадобятся настольный клиент Steam и .NET Framework 4.8.

1. Войдите в Steam и закройте старую копию Idle Master, в том числе в области уведомлений.
2. В [Releases](https://github.com/fars-star/idle-master-extended-fix/releases/latest) скачайте **IdleMasterExtended-1.10.0-R2-win-x86.zip** из раздела **Assets**. Полностью распакуйте архив в новую папку с правом записи.
3. Откройте **`IdleMasterExtended.exe`**. Программа запустит `steam-idle.exe` автоматически.
4. Если требуется вход в Steam Community, нажмите **«Авторизация»**. См. `00-START-RU.txt` рядом с программой и [инструкцию автора Extended](https://github.com/jonas-med-ett-s/idle_master_extended/wiki/Login-methods).

При первом запуске выбраны русский язык и Fast Mode. При обновлении могут сохраниться прежние настройки. Смена языка по-прежнему требует перезапуска.

## Что изменилось по сравнению с Extended 1.10.0

| Проблема | Изменение в этой сборке |
| --- | --- |
| В программе игры отображались активными, но в Steam сразу закрывались | **R1** · Вспомогательный процесс больше не запрашивает обложку при запуске. Ошибка сервера изображений не завершает процесс. |
| В журнале повторялись ошибки `404` из `PictureBox.Load` | **R2** · Главное окно показывает название игры вместо обложки. Старые записи в журнале сохраняются. |
| После смены настроек список мог остаться пустым до перезапуска | **R2** · При смене режима, сортировки или фильтра уже запущенных игр программа отменяет прежний цикл и загружает список заново. |
| Fast Mode прерывался с ошибкой «Коллекция была изменена» | **R2** · На каждом проходе используется копия очереди. Пауза прерывает ожидание, а прежние таймеры больше не останавливают игры из новой очереди. |

**Как работает Fast Mode.** Интервалы сохранены из Extended. После пяти минут совместной работы программа переключает игры по одной примерно каждые пять секунд. Для последней игры возможен одиночный режим.

[Изменения главного окна](fix/gui/changes.diff) · [Изменение помощника](fix/cover.diff) · [Тесты переключения игр](fix/gui/Regression.cs)

<details>
<summary><strong>Обновление и проверка архива</strong></summary>

Встроенная проверка обновлений относится к исходному проекту Extended. Новые версии Fix ищите на [странице релизов этого проекта](https://github.com/fars-star/idle-master-extended-fix/releases/latest). Для отката сохраните прежнюю папку до первого успешного запуска.

Сборка не подписана. Контрольная сумма SHA-256 опубликована в релизе и в [SHA256SUMS](SHA256SUMS). Если вы клонировали репозиторий, запустите `START.cmd` из корня проекта. Скрипт проверит ZIP и распакует приложение в `%LOCALAPPDATA%\IdleMasterExtended`.

</details>

## История проекта

- **[Idle Master](https://github.com/jshackles/idle_master)** создал [jshackles](https://github.com/jshackles) на основе кода Stumpokapow.
- **[Idle Master Extended](https://github.com/jonas-med-ett-s/idle_master_extended)** — продолжение проекта от Jonas Nilson. 13 мая 2026 года автор перевёл репозиторий в архив.
- **Idle Master Extended Fix** — независимая сборка на основе [релиза 1.10.0](https://github.com/jonas-med-ett-s/idle_master_extended/releases/tag/v1.10.0). [Исходники этой версии](https://github.com/jonas-med-ett-s/idle_master_extended/tree/0d2800e9955d99ba6fd0a8ac56d8ea12cc5859bc) служат точкой отсчёта для [списка исправлений](CHANGELOG.md). Сборка не связана с Valve или авторами оригинала.

## Сообщить об ошибке

В [Issues](https://github.com/fars-star/idle-master-extended-fix/issues) укажите версию Windows и сборки, режим, шаги для воспроизведения и текст ошибки. **Не публикуйте cookie, данные сеанса Steam, `user.config` или полные журналы.** Удалите личные данные со снимков экрана.

## Лицензия и ответственность

Код проекта распространяется на условиях [GNU GPL версии 2](LICENSE). В папке `Source` внутри ZIP находятся исходные файлы, инструкции по сборке и [уведомления о сторонних компонентах](THIRD_PARTY_NOTICES.md).

Программа предоставляется **«как есть», без гарантий**. Вы сами решаете, использовать ли её, и отвечаете за действия со своим аккаунтом. В пределах, допускаемых применимым законодательством, авторы и распространители не несут ответственности за связанные с использованием программы убытки, потерю данных или ограничения аккаунта. См. [разделы 11 и 12 GPL v2](LICENSE#L258-L278).
