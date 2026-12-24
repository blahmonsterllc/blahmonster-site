import DoughKit
import Foundation
import Observation
import SwiftUI
import WidgetKit

@MainActor
@Observable
final class AppModel {
	private(set) var batches: [Batch] = []
	private(set) var starters: [Starter] = []
	/// Set when a starter alert is tapped, so the app opens on that starter.
	var starterToOpen: UUID?
	var notificationsAuthorized = false

	// Preferences are written straight through to UserDefaults; there are only three of them
	// and they need to survive a relaunch.
	var useFahrenheit: Bool {
		didSet { defaults.set(useFahrenheit, forKey: Keys.fahrenheit) }
	}

	var defaultMixerCapacityKg: Double {
		didSet { defaults.set(defaultMixerCapacityKg, forKey: Keys.mixerCapacity) }
	}

	var defaultMixer: MixerKind {
		didSet { defaults.set(defaultMixer.rawValue, forKey: Keys.mixer) }
	}

	private enum Keys {
		static let fahrenheit = "useFahrenheit"
		static let mixerCapacity = "defaultMixerCapacityKg"
		static let mixer = "defaultMixer"
	}

	private let store: JSONStore<Batch>
	private let starterStore: JSONStore<Starter>
	let photos: StarterPhotos
	private let notifications: NotificationService
	private let defaults: UserDefaults
	private var syncing: Task<Void, Never>?

	init(
		notifications: NotificationService = .shared,
		defaults: UserDefaults = .standard
	) {
		// Falling back to a temporary folder beats crashing on launch; the user still gets a
		// working app for the session and we surface nothing they can't act on.
		let folder = (try? AppFiles.directory()) ?? FileManager.default.temporaryDirectory
		self.store = JSONStore(url: folder.appendingPathComponent("batches.json"))
		self.starterStore = JSONStore(url: folder.appendingPathComponent("starters.json"))
		self.photos = StarterPhotos(folder: folder.appendingPathComponent("starter", isDirectory: true))
		self.notifications = notifications
		self.defaults = defaults
		self.useFahrenheit = defaults.bool(forKey: Keys.fahrenheit)
		// `double(forKey:)` returns 0 for a missing key, which would be a nonsense mixer.
		let storedCapacity = defaults.double(forKey: Keys.mixerCapacity)
		self.defaultMixerCapacityKg = storedCapacity > 0 ? storedCapacity : 20
		self.defaultMixer = defaults.string(forKey: Keys.mixer)
			.flatMap(MixerKind.init(rawValue:)) ?? .spiral
		self.batches = self.store.load()
		self.starters = self.starterStore.load()
	}

	// MARK: - Lifecycle

	/// Has to run as the app launches, not when a screen appears: tapping "Mark done" starts the app
	/// in the background with no screen at all.
	func connectNotifications() {
		notifications.bootstrap()
		notifications.onAction = { [weak self] action, alertID in
			await self?.handleNotificationAction(action, alertID: alertID)
		}
	}

	func bootstrap() async {
		notificationsAuthorized = await notifications.authorizationStatus() == .authorized
		await syncAlerts()
	}

	func requestNotificationPermission() async {
		notificationsAuthorized = await notifications.requestAuthorization()
		await syncAlerts()
	}

	func sendTestAlert() async {
		await notifications.sendTestAlert()
	}

	/// Called whenever the app comes forward — the badge is only ever as good as the last
	/// reconciliation, and stages may have elapsed while we were away.
	func refresh() async {
		await syncAlerts()
	}

	// MARK: - Batches

	var activeBatches: [Batch] {
		batches
			.filter { !$0.isArchived && !$0.isFinished }
			.sorted { $0.readyAt < $1.readyAt }
	}

	var loggedBatches: [Batch] {
		batches
			.filter { $0.isArchived || $0.isFinished }
			.sorted { $0.createdAt > $1.createdAt }
	}

	func batch(id: UUID) -> Batch? {
		batches.first { $0.id == id }
	}

	func add(_ batch: Batch) {
		batches.append(batch)
		persist()
	}

	func update(_ batch: Batch) {
		guard let index = batches.firstIndex(where: { $0.id == batch.id }) else { return }
		batches[index] = batch
		persist()
	}

	func delete(_ batch: Batch) {
		batches.removeAll { $0.id == batch.id }
		persist()
	}

	func archive(_ batch: Batch) {
		mutate(batch.id) { $0.isArchived = true }
	}

	func unarchive(_ batch: Batch) {
		mutate(batch.id) { $0.isArchived = false }
	}

	/// Start again from an existing run, keeping the formula and plan. This is the prototyping
	/// loop: clone, change one thing, bake, compare.
	func clone(_ batch: Batch, startingAt date: Date) -> Batch {
		let copy = Batch(
			name: Self.nextName(after: batch.name),
			startAt: date,
			formula: batch.formula,
			plan: batch.plan,
			mixerCapacityKg: batch.mixerCapacityKg,
			notes: "",
			tags: batch.tags
		)
		add(copy)
		return copy
	}

	static func nextName(after name: String) -> String {
		// "Friday service" → "Friday service 2" → "Friday service 3"
		let parts = name.split(separator: " ")
		if let last = parts.last, let number = Int(last), parts.count > 1 {
			return parts.dropLast().joined(separator: " ") + " \(number + 1)"
		}
		return name + " 2"
	}

	// MARK: - Stage control

	func complete(stageID: String, in batchID: UUID, at date: Date = Date()) {
		mutate(batchID) { batch in
			var state = batch.progress[stageID] ?? StageProgress()
			state.completedAt = date
			state.acknowledgedAt = date
			batch.progress[stageID] = state
		}
	}

	func reopen(stageID: String, in batchID: UUID) {
		mutate(batchID) { batch in
			var state = batch.progress[stageID] ?? StageProgress()
			state.completedAt = nil
			batch.progress[stageID] = state
		}
	}

	func acknowledge(stageID: String, in batchID: UUID, at date: Date = Date()) {
		mutate(batchID) { batch in
			var state = batch.progress[stageID] ?? StageProgress()
			state.acknowledgedAt = date
			batch.progress[stageID] = state
		}
	}

	/// Adds (or removes) time at the bench. Dough doesn't read clocks.
	func adjust(stageID: String, in batchID: UUID, byHours delta: Double) {
		mutate(batchID) { batch in
			var state = batch.progress[stageID] ?? StageProgress()
			state.adjustmentHours += delta
			// Reopening it means the new time is what we're now waiting on.
			state.acknowledgedAt = nil
			batch.progress[stageID] = state
		}
	}

	/// Re-times a stage to the same fermentation at what the thermometer says.
	func setTemperature(_ celsius: Double?, stageID: String, in batchID: UUID) {
		mutate(batchID) { batch in
			var state = batch.progress[stageID] ?? StageProgress()
			state.measuredTemperatureC = celsius
			state.acknowledgedAt = nil
			batch.progress[stageID] = state
		}
	}

	func setStart(_ date: Date, for batchID: UUID) {
		mutate(batchID) { $0.startAt = date }
	}

	func setReview(_ review: BatchReview, for batchID: UUID) {
		mutate(batchID) { $0.review = review }
	}

	func setNotes(_ notes: String, for batchID: UUID) {
		mutate(batchID) { $0.notes = notes }
	}

	// MARK: - Starters

	func starter(id: UUID) -> Starter? {
		starters.first { $0.id == id }
	}

	@discardableResult
	func addStarter(named name: String) -> UUID {
		let trimmed = name.trimmingCharacters(in: .whitespaces)
		let starter = Starter(name: trimmed.isEmpty ? "Starter" : trimmed)
		starters.append(starter)
		persistStarters()
		return starter.id
	}

	func deleteStarter(_ starter: Starter) {
		starters.removeAll { $0.id == starter.id }
		persistStarters()
		starter.feedings.flatMap(\.photos).forEach { photos.delete($0.fileName) }
	}

	func feed(_ id: UUID, _ feeding: Feeding) {
		mutateStarter(id) { $0.feedings.append(feeding) }
	}

	func setReadyRatio(_ ratio: Double, for id: UUID) {
		mutateStarter(id) { $0.readyRatio = ratio }
	}

	/// Brings a photo in and finds the lines on it. Nil when it won't open as a picture.
	func addPhoto(_ data: Data, to id: UUID) async -> UUID? {
		guard let fed = starter(id: id)?.current else { return nil }
		let photos = self.photos
		guard let imported = await Task.detached(operation: { photos.importPhoto(data) }).value else { return nil }
		let photo = StarterPhoto(takenAt: Date(), fileName: imported.fileName, marks: imported.marks)
		mutateStarter(id) { starter in
			guard let index = starter.feedings.firstIndex(where: { $0.id == fed.id }) else { return }
			starter.feedings[index].photos.append(photo)
		}
		return photo.id
	}

	func setMarks(_ marks: JarMarks, photoID: UUID, starterID: UUID) {
		mutateStarter(starterID) { starter in
			for f in starter.feedings.indices {
				for p in starter.feedings[f].photos.indices where starter.feedings[f].photos[p].id == photoID {
					starter.feedings[f].photos[p].marks = marks
				}
			}
		}
	}

	func deletePhoto(_ photo: StarterPhoto, starterID: UUID) {
		mutateStarter(starterID) { starter in
			for f in starter.feedings.indices {
				starter.feedings[f].photos.removeAll { $0.id == photo.id }
			}
		}
		photos.delete(photo.fileName)
	}

	private func mutateStarter(_ id: UUID, _ change: (inout Starter) -> Void) {
		guard let index = starters.firstIndex(where: { $0.id == id }) else { return }
		change(&starters[index])
		persistStarters()
	}

	private func persistStarters() {
		try? starterStore.save(starters)
		dataChanged()
	}

	// MARK: - Internals

	private func mutate(_ id: UUID, _ change: (inout Batch) -> Void) {
		guard let index = batches.firstIndex(where: { $0.id == id }) else { return }
		change(&batches[index])
		persist()
	}

	private func persist() {
		try? store.save(batches)
		dataChanged()
	}

	private func dataChanged() {
		WidgetCenter.shared.reloadAllTimelines()
		// One at a time: two running at once would leave alerts from both sets of times.
		let previous = syncing
		syncing = Task {
			await previous?.value
			await syncAlerts()
		}
	}

	private func syncAlerts() async {
		guard notificationsAuthorized else {
			await notifications.setBadge(AlertScheduler.currentBadge(batches: batches, starters: starters))
			return
		}
		await notifications.reschedule(batches: batches, starters: starters)
	}

	private func handleNotificationAction(_ action: String, alertID: String) async {
		// Alert identifiers are "<batchUUID>|<stageID>|<kind>[|index]".
		let parts = alertID.split(separator: "|", omittingEmptySubsequences: false)
		guard parts.count >= 2,
			  let batchID = UUID(uuidString: String(parts[0])) else { return }
		let stageID = String(parts[1])

		if stageID == "starter" {
			starterToOpen = batchID
			return
		}

		// Launched in the background, permission hasn't been looked up yet.
		notificationsAuthorized = await notifications.authorizationStatus() == .authorized

		switch action {
		case NotificationService.markDoneAction:
			complete(stageID: stageID, in: batchID)
		case NotificationService.snoozeAction:
			adjust(stageID: stageID, in: batchID, byHours: 0.25)
		default:
			acknowledge(stageID: stageID, in: batchID)
		}
		// iOS may suspend the app as soon as this returns, so see the new alerts in first.
		await syncing?.value
	}
}
