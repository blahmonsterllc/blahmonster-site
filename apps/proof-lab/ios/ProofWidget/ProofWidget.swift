import DoughKit
import SwiftUI
import WidgetKit

struct ProofEntry: TimelineEntry {
	let date: Date
	let items: [TileItem]
}

/// Reads the app's files from the shared app group. Every change ahead is laid out in advance, so
/// the widgets stay right with the app closed; the app asks for a fresh set when something is edited.
struct ProofProvider: TimelineProvider {
	private static let limit = 40

	func placeholder(in context: Context) -> ProofEntry {
		ProofEntry(date: .now, items: [Self.sample])
	}

	func getSnapshot(in context: Context, completion: @escaping (ProofEntry) -> Void) {
		let (batches, starters) = load()
		let items = Tiles.items(batches: batches, starters: starters)
		completion(ProofEntry(date: .now, items: context.isPreview && items.isEmpty ? [Self.sample] : items))
	}

	func getTimeline(in context: Context, completion: @escaping (Timeline<ProofEntry>) -> Void) {
		let (batches, starters) = load()
		let now = Date()
		let changes = Tiles.changes(batches: batches, starters: starters, after: now)
		let entries = ([now] + changes.prefix(Self.limit)).map {
			ProofEntry(date: $0, items: Tiles.items(batches: batches, starters: starters, at: $0))
		}
		completion(Timeline(entries: entries, policy: changes.count > Self.limit ? .atEnd : .never))
	}

	private func load() -> ([Batch], [Starter]) {
		guard let folder = try? AppFiles.directory() else { return ([], []) }
		return (
			JSONStore<Batch>(url: folder.appendingPathComponent("batches.json")).load(),
			JSONStore<Starter>(url: folder.appendingPathComponent("starters.json")).load()
		)
	}

	private static var sample: TileItem {
		TileItem(
			id: UUID(), isStarter: false, name: "Friday dough", status: "Bulk ferment",
			hint: "Smoother, holding its shape, bubbles at the edges.",
			needsYou: false, countdownTo: Date().addingTimeInterval(2.5 * 3600)
		)
	}
}

struct ProofWidgetView: View {
	@Environment(\.widgetFamily) private var family
	var entry: ProofEntry

	var body: some View {
		content.containerBackground(Palette.paper, for: .widget)
	}

	@ViewBuilder
	private var content: some View {
		if let first = entry.items.first {
			switch family {
			case .accessoryInline: inline(first)
			case .accessoryRectangular: rectangular(first)
			case .systemSmall: small(first)
			default: list
			}
		} else {
			Text("Nothing proofing").font(.mono(13)).foregroundStyle(Palette.inkMute)
		}
	}

	@ViewBuilder
	private func clock(_ item: TileItem) -> some View {
		if let end = item.countdownTo, end > entry.date {
			Text(timerInterval: entry.date...end, countsDown: true).monospacedDigit()
		}
	}

	@ViewBuilder
	private func inline(_ item: TileItem) -> some View {
		if let end = item.countdownTo {
			Text("\(item.status) \(end, style: .time)")
		} else {
			Text(item.status)
		}
	}

	private func rectangular(_ item: TileItem) -> some View {
		VStack(alignment: .leading, spacing: 1) {
			Text(item.status).font(.mono(14, .semibold)).lineLimit(1).widgetAccentable()
			Text(item.name).font(.mono(12)).lineLimit(1)
			if item.needsYou {
				Text("Needs you now").font(.mono(12))
			} else {
				clock(item).font(.mono(15, .semibold))
			}
		}
		.frame(maxWidth: .infinity, alignment: .leading)
	}

	private func small(_ item: TileItem) -> some View {
		VStack(alignment: .leading, spacing: 4) {
			Text(item.name).font(.mono(11)).foregroundStyle(Palette.inkMute).lineLimit(1)
			Text(item.status).font(.mono(15, .semibold)).foregroundStyle(Palette.ink).lineLimit(2)
			Spacer(minLength: 0)
			if item.needsYou {
				Now()
			} else {
				clock(item).font(.mono(22, .medium)).foregroundStyle(Palette.ink).minimumScaleFactor(0.6).lineLimit(1)
			}
			Text(item.hint).font(.mono(10)).foregroundStyle(Palette.inkMute).lineLimit(3)
		}
		.frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .leading)
	}

	private var list: some View {
		VStack(alignment: .leading, spacing: 8) {
			ForEach(entry.items.prefix(3)) { item in
				HStack(spacing: 10) {
					VStack(alignment: .leading, spacing: 1) {
						Text(item.status).font(.mono(14, .semibold)).foregroundStyle(Palette.ink).lineLimit(1)
						Text(item.name).font(.mono(11)).foregroundStyle(Palette.inkMute).lineLimit(1)
					}
					Spacer(minLength: 8)
					if item.needsYou {
						Now()
					} else {
						clock(item)
							.font(.mono(17, .medium))
							.foregroundStyle(Palette.ink)
							.multilineTextAlignment(.trailing)
							.frame(maxWidth: 110, alignment: .trailing)
					}
				}
			}
			if entry.items.count == 1, let only = entry.items.first {
				Text(only.hint).font(.mono(12)).foregroundStyle(Palette.inkMute).lineLimit(3)
			}
		}
		.frame(maxWidth: .infinity, alignment: .leading)
	}
}

private struct Now: View {
	var body: some View {
		Text("Now")
			.font(.mono(12, .semibold))
			.padding(.horizontal, 7)
			.padding(.vertical, 3)
			.foregroundStyle(.black)
			.background(Palette.hot)
	}
}

@main
struct ProofWidget: Widget {
	var body: some WidgetConfiguration {
		StaticConfiguration(kind: "proofing", provider: ProofProvider()) { ProofWidgetView(entry: $0) }
			.configurationDisplayName("Proofing")
			.description("What's proofing, and when it's up.")
			.supportedFamilies([.systemSmall, .systemMedium, .accessoryRectangular, .accessoryInline])
	}
}
