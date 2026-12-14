import PhotochemModule
import SwiftUI



struct PhotochemTab: View {
    @State private var module: PhotochemModule?

    var body: some View {
        Group {
            if let module {
                module.rootView()
            } else {
                ProgressView()
            }
        }
        .task {
            if module == nil {
                module = PhotochemModule()
            }
        }
    }
}
