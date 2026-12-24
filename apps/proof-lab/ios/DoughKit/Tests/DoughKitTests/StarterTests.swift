import XCTest
@testable import DoughKit

final class StarterTests: XCTestCase {
	private let fed = Date(timeIntervalSince1970: 1_757_000_000)

	private func photo(_ hours: Double, _ ratio: Double) -> StarterPhoto {
		StarterPhoto(
			takenAt: fed.addingTimeInterval(hours * 3600), fileName: "",
			marks: JarMarks(levelY: 0.9 - 0.3 * ratio, bandY: 0.6, bottomY: 0.9)
		)
	}

	private func starter(_ photos: StarterPhoto..., history: [Feeding] = []) -> Starter {
		Starter(name: "Bubbles", feedings: history + [Feeding(fedAt: fed, flourGrams: 25, photos: photos)])
	}

	func testItLearnsThatThisStarterIsSlow() {
		let long = -48.0 * 3600
		let slow = Feeding(fedAt: fed.addingTimeInterval(long), flourGrams: 25, photos: [photo(3 - 48, 1.5)])
		XCTAssertEqual(starter(history: [slow]).pace, 6 / 4.5, accuracy: 1e-6)
	}

	func testTheBadgeCountsAStarterUntilSomeoneLooks() {
		let late = fed.addingTimeInterval(5 * 3600)
		XCTAssertEqual(AlertScheduler.currentBadge(batches: [], starters: [starter()], at: late), 1)
		XCTAssertEqual(AlertScheduler.currentBadge(batches: [], starters: [starter(photo(4.9, 2.1))], at: late), 0)
	}

	func testStoreRoundTripsAndKeepsAFileItCannotRead() throws {
		let folder = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
		try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
		defer { try? FileManager.default.removeItem(at: folder) }

		let store = JSONStore<Starter>(url: folder.appendingPathComponent("starters.json"))
		var original = starter(photo(3, 1.5))
		original.createdAt = fed
		try store.save([original])
		XCTAssertEqual(store.load(), [original])

		try Data("not json".utf8).write(to: store.url)
		XCTAssertEqual(store.load(), [])
		XCTAssertTrue(FileManager.default.fileExists(atPath: folder.appendingPathComponent("starters.unreadable.json").path))
	}

	func testBatchesSavedBeforeMeasuredTemperaturesStillLoad() throws {
		let old = Data(#"{"adjustmentHours":0.5}"#.utf8)
		XCTAssertNil(try JSONDecoder().decode(StageProgress.self, from: old).measuredTemperatureC)
	}
}

final class TileTests: XCTestCase {
	private let start = Date(timeIntervalSince1970: 1_757_000_000)

	func testEveryTileStaysRightUntilTheNextListedChange() {
		let batch = Batch(name: "Friday", startAt: start, formula: DoughStyle.library[0].formula, plan: .coldBallRetard)
		let starter = Starter(name: "Bubbles", feedings: [Feeding(fedAt: start, flourGrams: 25)])
		func said(_ at: Date) -> [String] {
			Tiles.items(batches: [batch], starters: [starter], at: at).map { "\($0.name) \($0.status) \($0.hint) \($0.needsYou)" }
		}
		var now = start
		for next in Tiles.changes(batches: [batch], starters: [starter], after: start) {
			guard next.timeIntervalSince(now) > 1 else { now = next; continue }
			XCTAssertEqual(said(now), said(next.addingTimeInterval(-0.5)))
			now = next
		}
	}
}
