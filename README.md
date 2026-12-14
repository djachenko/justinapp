# JustinApp

Личное iOS-приложение, объединяющее инструменты в одной установке. Первый раздел — Photochem: журнал химии, расчёт времени проявки и таймер с Live Activity.

Откройте `justinapp.xcodeproj`, выберите схему `justinapp` и запустите на iOS 18+. Для установки на устройство выберите свою команду подписи для приложения и расширения `justinappWidgets`.

Оболочка использует SwiftUI TabView. Photochem подключается удалённым SPM-пакетом и самостоятельно управляет экранами, зависимостями и данными. Расширение содержит только WidgetBundle из PhotochemWidgetsUI.

Photochem подключён как SPM-зависимость начиная с версии 0.2.0.

У приложения собственный контейнер данных. Перенос истории из самостоятельного Photochem пока не реализован.

Проверка сборки:

```sh
xcodebuild -project justinapp.xcodeproj -scheme justinapp -destination 'generic/platform=iOS Simulator' CODE_SIGNING_ALLOWED=NO build
```
