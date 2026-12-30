import SwiftUI

@main
struct PocketPlot: App {
    var body: some Scene {
        WindowGroup { GardenView() }
    }
}

struct GardenView: View {
    @State private var watered: Set<String> = ["Mint"]
    private let plants = ["Basil", "Mint", "Rosemary"]

    var body: some View {
        NavigationStack {
            List {
                Section("Today") {
                    ForEach(plants, id: \.self) { plant in
                        Button {
                            if watered.contains(plant) { watered.remove(plant) }
                            else { watered.insert(plant) }
                        } label: {
                            HStack {
                                Image(systemName: "leaf").foregroundStyle(.green)
                                Text(plant).foregroundStyle(.primary)
                                Spacer()
                                Text(watered.contains(plant) ? "Watered" : "Mark watered")
                            }
                        }
                    }
                }
            }
            .navigationTitle("Pocket Plot")
        }
    }
}
