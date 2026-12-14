import PhotochemModule
import SwiftUI

@main
struct JustinApp: App {
    private let modules: [any AppaModule] = [
        PhotochemModule(),
    ]

    var body: some Scene {
        WindowGroup {
            ForEach(modules, id: \.id) { module in
                TabView {
                    Tab(module.title2, systemImage: module.icon2) {
                        PhotochemTab()
                    }
                }
                .tabViewStyle(.sidebarAdaptable)
            }
        }
    }
}

extension PhotochemModule: @retroactive Identifiable {}
extension PhotochemModule: @MainActor AppaModule {
    var title2: String {
        PhotochemModule.title
    }

    var icon2: String {
        PhotochemModule.symbol
    }

    func rootView2() -> any View {
        rootView()
    }
}
