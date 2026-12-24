import DoughKit
import SwiftUI

struct RootView: View {
	@Environment(AppModel.self) private var model
	@State private var selection = Tab.proofing
	@State private var showingNewBatch = false
	@State private var starterPath: [StarterRoute] = []

	enum Tab: Hashable {
		case proofing
		case starters
		case styles
		case log
		case settings
	}

	var body: some View {
		TabView(selection: $selection) {
			NavigationStack {
				ProofingView(showingNewBatch: $showingNewBatch)
			}
			.tabItem { Label("Proofing", systemImage: "timer") }
			.badge(dueCount)
			.tag(Tab.proofing)

			NavigationStack(path: $starterPath) { StartersView(path: $starterPath) }
				.tabItem { Label("Starter", systemImage: "flask") }
				.badge(model.starters.filter { $0.needsLook() }.count)
				.tag(Tab.starters)

			NavigationStack { StyleLibraryView() }
				.tabItem { Label("Styles", systemImage: "books.vertical") }
				.tag(Tab.styles)

			NavigationStack { LogView() }
				.tabItem { Label("Log", systemImage: "chart.bar.doc.horizontal") }
				.tag(Tab.log)

			NavigationStack { SettingsView() }
				.tabItem { Label("Settings", systemImage: "gearshape") }
				.tag(Tab.settings)
		}
		.onChange(of: model.starterToOpen, initial: true) { _, id in
			guard let id else { return }
			model.starterToOpen = nil
			selection = .starters
			starterPath = [.starter(id)]
		}
		.sheet(isPresented: $showingNewBatch) {
			NavigationStack { NewBatchView() }
		}
	}

	private var dueCount: Int {
		AlertScheduler.currentBadge(batches: model.batches)
	}
}
