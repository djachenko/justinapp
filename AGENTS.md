# JustinApp

iOS 18+ SwiftUI application combining independent feature modules in one installation.

- Open `justinapp.xcodeproj`, scheme `justinapp`.
- `justinapp/` contains the app shell and feature tabs. Keep feature logic in its owning package.
- `justinappWidgets/` is the thin WidgetKit extension using PhotochemWidgetsUI.
- Photochem is a remote Swift package; keep the resolved dependency lockfile committed.
- Create modules when their tab first appears and retain them across view updates.
- Preserve each module's own navigation, dependency container and data store.
- Follow system appearance and use standard SwiftUI navigation and controls.
- Validate app and extension with a simulator build and exercise the affected integration.
- Use task branches and Conventional Commits. Publishing requires an explicit request.
