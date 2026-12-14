//
//  AppaModule.swift
//  justinapp
//
//  Created by justin on 1/12/26.
//

import SwiftUI


protocol AppaModule: Identifiable {
    var title2: String { get }
    var icon2: String { get }

    func rootView2() -> any View
}

extension AppaModule {
    public var id: String {
        String(describing: Self.self)
    }
}
