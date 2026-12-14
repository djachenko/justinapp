# JustinApp

JustinApp объединяет независимые инструменты для iPhone и iPad в одной установке. Первый раздел — Photochem: журнал химии, расчёт времени проявки и таймер с Live Activity.

## Приложения и вкладки

Каждая вкладка объединяет самостоятельное приложение, которое можно использовать отдельно от JustinApp.

### Photochem

Журнал химии, расчёт времени проявки и таймер с Live Activity. [Репозиторий Photochem](https://github.com/djachenko/photochem) · [Релизы и IPA](https://github.com/djachenko/photochem/releases)

[![Photochem в AltStore](https://img.shields.io/badge/AltStore-Photochem-9146FF?style=for-the-badge)](https://djachenko.github.io/altstore/)

Бейдж открывает страницу источника AltStore, где можно добавить каталог и выбрать Photochem.

## Установка

Для запуска из Xcode откройте `justinapp.xcodeproj`, выберите схему `justinapp` и симулятор iOS 18 или новее. Для установки на устройство выберите команду подписи для приложения и расширения `justinappWidgets`.

Неподписанный IPA для AltStore или SideStore можно собрать локально:

```sh
bash scripts/build-release-ipa.sh build/ipa 0.1.0
```

Скрипт собирает `JustinApp.ipa`, проверяет приложение и расширение и записывает метаданные в `altstore.json`. IPA должен быть подписан при установке. Публикация и установка через источник AltStore ещё не проверены.

## Архитектура

Оболочка использует SwiftUI TabView и подключает Photochem как удалённый Swift-пакет. Модуль управляет своими экранами, зависимостями и данными. Расширение содержит виджет Photochem для Live Activity.

| Компонент | Назначение |
|---|---|
| `justinapp/` | Оболочка приложения и вкладка Photochem |
| `Appa/` | Протокол модуля для оболочки |
| `justinappWidgets/` | Расширение виджета |
| `scripts/` | Сборка IPA, проверка метаданных и релизные инструменты |

Приложение использует собственное хранилище. Перенос истории из самостоятельного Photochem пока не реализован.

## Разработка и проверки

Нужны Xcode со Swift 6 и SDK для iOS 18 или новее. Swift Package Manager разрешает зависимость Photochem начиная с версии 0.2.0; зафиксированные версии находятся в `Package.resolved`.

```sh
xcodebuild -project justinapp.xcodeproj -scheme justinapp -destination 'generic/platform=iOS Simulator' CODE_SIGNING_ALLOWED=NO build
python3 -B -m unittest discover -s scripts/tests
swiftlint
```

Собственных Swift-тестов в схеме пока нет. GitHub Actions запускает линтер и тесты скриптов, собирает приложение для симулятора и проверяет IPA в pull request. Релизный workflow подготавливает версию, IPA и метаданные и может запросить обновление источника AltStore; для него нужны настроенные GitHub App, секреты `APP_CLIENT_ID` и `APP_PRIVATE_KEY` и при необходимости переменная `ALTSTORE_FEED_REPO`.
