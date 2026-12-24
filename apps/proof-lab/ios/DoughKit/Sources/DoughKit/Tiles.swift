import Foundation

/// One line on a widget: what it is, what it's doing, and when that changes.
public struct TileItem: Sendable, Equatable, Identifiable {
	public let id: UUID
	public let isStarter: Bool
	/// The batch or starter.
	public let name: String
	/// The stage or the starter's state.
	public let status: String
	/// What to look for, or what to do.
	public let hint: String
	/// Something is waiting on the baker, so there's nothing to count down to.
	public let needsYou: Bool
	public let countdownTo: Date?
}

/// Decides what the widgets say, so both platforms say the same thing.
public enum Tiles {
	/// Whatever needs the baker first, then whatever changes soonest.
	public static func items(batches: [Batch], starters: [Starter], at now: Date = Date()) -> [TileItem] {
		(batches.filter { !$0.isArchived && !$0.isFinished }.compactMap { item($0, now) }
			+ starters.compactMap { item($0, now) })
			.sorted {
				if $0.needsYou != $1.needsYou { return $0.needsYou }
				return ($0.countdownTo ?? .distantFuture) < ($1.countdownTo ?? .distantFuture)
			}
	}

	private static func item(_ batch: Batch, _ now: Date) -> TileItem? {
		func tile(_ status: String, _ hint: String, needsYou: Bool = false, until: Date? = nil) -> TileItem {
			TileItem(
				id: batch.id, isStarter: false, name: batch.name, status: status, hint: hint,
				needsYou: needsYou, countdownTo: until
			)
		}
		if let due = batch.dueStages(at: now).last, !movedOn(batch, due, now) {
			let hint = ProofGuide.guide(batch: batch, stage: due, at: now)?.lookFor
			return tile("\(due.stage.title) is up", hint ?? "Tick it off when you've dealt with it.", needsYou: true)
		}
		guard let stage = batch.currentStage(at: now) else { return nil }
		if now < stage.start {
			return tile("Starts with \(stage.stage.title.lowercased())", "Not started yet.", until: stage.start)
		}
		if now < stage.end {
			let hint = ProofGuide.guide(batch: batch, stage: stage, at: now)?.lookFor
			return tile(stage.stage.title, hint ?? stage.stage.detail, until: stage.end)
		}
		return tile("All stages done", "Mark the bake done to log it.", needsYou: true)
	}

	/// Whether the baker has plainly carried on without ticking `due` off: the stage after it has
	/// been and gone as well, and something is still running to show instead.
	private static func movedOn(_ batch: Batch, _ due: ScheduledStage, _ now: Date) -> Bool {
		let timeline = batch.timeline
		guard let index = timeline.firstIndex(where: { $0.id == due.id }), index + 1 < timeline.count,
			  let last = timeline.last else { return false }
		return now >= timeline[index + 1].end && now < last.end
	}

	private static func item(_ starter: Starter, _ now: Date) -> TileItem? {
		guard let state = starter.assess(at: now) else { return nil }
		let needsYou = [.ready, .needsPhoto, .sluggish].contains(state.phase)
		// A starter past its peak isn't urgent; it just wants feeding whenever.
		let counting = !needsYou && state.phase != .pastPeak && state.readyAt > now
		return TileItem(
			id: starter.id, isStarter: true, name: starter.name, status: state.phase.label, hint: state.advice,
			needsYou: needsYou, countdownTo: counting ? state.readyAt : nil
		)
	}

	private static func moments(_ stage: ScheduledStage) -> [Date] {
		// A hair late, so that waking at one lands on the new wording rather than just short of it.
		let along = stage.stage.kind.ferments
			? ProofGuide.turningPoints.map { stage.start.addingTimeInterval(stage.duration * $0 + 0.001) }
			: []
		return along + [stage.start, stage.end]
	}

	/// Every moment ahead when a widget would need to say something different.
	public static func changes(batches: [Batch], starters: [Starter], after now: Date = Date()) -> [Date] {
		let stages = batches.filter { !$0.isArchived && !$0.isFinished }.flatMap { $0.timeline.flatMap(moments) }
		let ready = starters.compactMap { $0.assess(at: now)?.readyAt }
		return Set(stages + ready).filter { $0 > now }.sorted()
	}
}
