import Foundation

/// A list kept as flat JSON on disk. The lists are short; a database would be ceremony.
public struct JSONStore<Item: Codable & Sendable>: Sendable {
	public let url: URL

	public init(url: URL) {
		self.url = url
	}

	public func load() -> [Item] {
		guard let data = try? Data(contentsOf: url) else { return [] }
		let decoder = JSONDecoder()
		decoder.dateDecodingStrategy = .iso8601
		do {
			return try decoder.decode([Item].self, from: data)
		} catch {
			// The next save would overwrite it, so keep the unreadable file rather than lose it.
			let kept = url.deletingPathExtension().appendingPathExtension("unreadable.json")
			try? FileManager.default.removeItem(at: kept)
			try? FileManager.default.copyItem(at: url, to: kept)
			return []
		}
	}

	public func save(_ items: [Item]) throws {
		let encoder = JSONEncoder()
		encoder.dateEncodingStrategy = .iso8601
		encoder.outputFormatting = [.prettyPrinted, .sortedKeys]
		try encoder.encode(items).write(to: url, options: .atomic)
	}
}

/// Where everything is kept. The app group is what lets the widgets read the same files.
public enum AppFiles {
	public static let appGroup = "group.com.blahmonster.prooflab"

	public static func directory(fileManager: FileManager = .default) throws -> URL {
		let base: URL
		#if canImport(Darwin)
		if let shared = fileManager.containerURL(forSecurityApplicationGroupIdentifier: appGroup) {
			base = shared
		} else {
			base = try support(fileManager)
		}
		#else
		base = try support(fileManager)
		#endif
		let directory = base.appendingPathComponent("ProofLab", isDirectory: true)
		try fileManager.createDirectory(at: directory, withIntermediateDirectories: true)
		return directory
	}

	private static func support(_ fileManager: FileManager) throws -> URL {
		try fileManager.url(for: .applicationSupportDirectory, in: .userDomainMask, appropriateFor: nil, create: true)
	}
}

// MARK: - Prototyping

/// Side-by-side diff of two runs. The prototyping loop is "change one thing, bake, compare",
/// and this is the compare half.
public struct BatchComparison: Sendable {
	public struct Row: Sendable, Equatable, Identifiable {
		public let id: String
		public let label: String
		public let left: String
		public let right: String
		public let changed: Bool
	}

	public let left: Batch
	public let right: Batch
	public let rows: [Row]

	public init(left: Batch, right: Batch) {
		self.left = left
		self.right = right

		func row(_ id: String, _ label: String, _ a: String, _ b: String) -> Row {
			Row(id: id, label: label, left: a, right: b, changed: a != b)
		}

		let leftResult = left.formula.result()
		let rightResult = right.formula.result()

		var rows: [Row] = [
			row("plan", "Plan", left.plan.name, right.plan.name),
			row(
				"load",
				"Ferment load",
				Formatting.hours(left.fermentationLoadHours),
				Formatting.hours(right.fermentationLoadHours)
			),
			row(
				"hydration",
				"Hydration",
				Formatting.percent(left.formula.hydrationPercent, places: 1),
				Formatting.percent(right.formula.hydrationPercent, places: 1)
			),
			row(
				"salt",
				"Salt",
				Formatting.percent(left.formula.saltPercent, places: 2),
				Formatting.percent(right.formula.saltPercent, places: 2)
			),
			row(
				"leaven",
				"Leaven",
				left.formula.leaven == .sourdough
					? "Levain \(Formatting.percent(left.formula.prefermentedFlourPercent, places: 1)) flour"
					: "\(left.formula.yeastType.shortName) \(Formatting.percent(left.formula.instantYeastPercent, places: 3))",
				right.formula.leaven == .sourdough
					? "Levain \(Formatting.percent(right.formula.prefermentedFlourPercent, places: 1)) flour"
					: "\(right.formula.yeastType.shortName) \(Formatting.percent(right.formula.instantYeastPercent, places: 3))"
			),
			row(
				"preferment",
				"Preferment",
				left.formula.prefermentKind.displayName,
				right.formula.prefermentKind.displayName
			),
			row(
				"ball",
				"Ball weight",
				Formatting.grams(left.formula.ballWeightGrams),
				Formatting.grams(right.formula.ballWeightGrams)
			),
			row(
				"flour",
				"Total flour",
				Formatting.grams(leftResult.totalFlourGrams),
				Formatting.grams(rightResult.totalFlourGrams)
			),
			row("oil", "Oil", Formatting.percent(left.formula.oilPercent, places: 1), Formatting.percent(right.formula.oilPercent, places: 1)),
			row("sugar", "Sugar", Formatting.percent(left.formula.sugarPercent, places: 1), Formatting.percent(right.formula.sugarPercent, places: 1))
		]

		if let a = left.review, let b = right.review {
			for (axisA, axisB) in zip(a.axes, b.axes) {
				rows.append(row("score-\(axisA.id)", axisA.name, "\(axisA.score)/5", "\(axisB.score)/5"))
			}
		}

		self.rows = rows
	}

	public var changedRows: [Row] { rows.filter(\.changed) }
}
