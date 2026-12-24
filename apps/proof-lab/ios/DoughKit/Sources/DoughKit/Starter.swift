import Foundation

/// The shape a rise follows: slow to start, quickest in the middle, slowing into the peak. Used in
/// both directions, for what a rise should be by now and for how long is left given what it is.
public enum RiseCurve {
	/// Share of the full rise reached after this share of the time.
	public static func rise(at timeFraction: Double) -> Double {
		let x = min(max(timeFraction, 0), 1)
		return x * x * (3 - 2 * x)
	}

	/// Share of the time used once this share of the rise is reached.
	public static func time(for riseFraction: Double) -> Double {
		let f = min(max(riseFraction, 0), 1)
		return 0.5 - sin(asin(1 - 2 * f) / 3)
	}
}

/// Three lines across a photo of the jar, as fractions of the photo's height from the top. The band
/// is the rubber band or marker line put on when the starter was fed.
public struct JarMarks: Codable, Sendable, Equatable {
	public var levelY: Double
	public var bandY: Double
	public var bottomY: Double

	public init(levelY: Double, bandY: Double, bottomY: Double) {
		self.levelY = levelY
		self.bandY = bandY
		self.bottomY = bottomY
	}

	/// Height now over height when fed: 2.0 is doubled. Nil when the lines can't make a jar.
	public var riseRatio: Double? {
		let fed = bottomY - bandY
		let now = bottomY - levelY
		return fed < 0.02 || now <= 0 ? nil : now / fed
	}
}

public struct StarterPhoto: Codable, Sendable, Equatable, Identifiable {
	public var id: UUID
	public var takenAt: Date
	public var fileName: String
	public var marks: JarMarks?

	public init(id: UUID = UUID(), takenAt: Date, fileName: String, marks: JarMarks? = nil) {
		self.id = id
		self.takenAt = takenAt
		self.fileName = fileName
		self.marks = marks
	}
}

public struct Feeding: Codable, Sendable, Equatable, Identifiable {
	public var id: UUID
	public var fedAt: Date
	public var starterGrams: Double
	public var flourGrams: Double
	public var waterGrams: Double
	public var temperatureC: Double
	public var photos: [StarterPhoto]

	public init(
		id: UUID = UUID(),
		fedAt: Date,
		starterGrams: Double = 25,
		flourGrams: Double = 50,
		waterGrams: Double = 50,
		temperatureC: Double = 24,
		photos: [StarterPhoto] = []
	) {
		self.id = id
		self.fedAt = fedAt
		self.starterGrams = starterGrams
		self.flourGrams = flourGrams
		self.waterGrams = waterGrams
		self.temperatureC = temperatureC
		self.photos = photos
	}

	/// Hours to peak from the feed ratio and temperature alone. Growth is exponential, so ten times
	/// the flour adds hours rather than multiplying them: about 4½ h at 24 °C fed 1:1:1, 8½ h at
	/// 1:5:5. A starting guess, corrected by photos and by the starter's own history.
	public var typicalHours: Double {
		let ratio = starterGrams > 0 ? max(flourGrams, 0) / starterGrams : 1
		let warm = max(2.5, 4.5 + 2.5 * log(max(ratio, 0.1)))
		return Fermentation.hours(forEquivalentHours: warm, atC: temperatureC)
	}

	/// Photos whose lines give a rise, oldest first.
	public var measured: [(photo: StarterPhoto, ratio: Double)] {
		photos.sorted { $0.takenAt < $1.takenAt }.compactMap { photo in
			photo.marks?.riseRatio.map { (photo, $0) }
		}
	}
}

public enum StarterPhase: String, Sendable, CaseIterable {
	case justFed, rising, almost, ready, pastPeak, sluggish, needsPhoto

	public var label: String {
		switch self {
		case .justFed: "Just fed"
		case .rising: "Rising"
		case .almost: "Almost ready"
		case .ready: "Ready to use"
		case .pastPeak: "Past its peak"
		case .sluggish: "Slow to start"
		case .needsPhoto: "Check it"
		}
	}

	public var advice: String {
		switch self {
		case .justFed: "Leave it be. A photo is worth taking once it climbs above the band."
		case .rising: "On its way. Look for bubbles against the glass, not just on top."
		case .almost: "Get the flour weighed. It should still be domed when you use it."
		case .ready: "Use it now, while the top is domed. A spoonful should float in water."
		case .pastPeak: "It has started to fall. Usable for a few hours with more tang, or feed it again."
		case .sluggish: "Barely moved for the time it's had. Try somewhere warmer, or feed it again."
		case .needsPhoto: "It should be about ready. Take a photo to be sure."
		}
	}
}

public struct StarterAssessment: Sendable, Equatable {
	public let phase: StarterPhase
	/// 0 when just fed, 1 at the rise the baker calls ready.
	public let readiness: Double
	public let riseRatio: Double?
	public let readyAt: Date
	/// True when a photo set `readyAt`, false when it is only the typical time.
	public let fromPhoto: Bool

	public var advice: String { phase.advice }
}

public struct Starter: Codable, Sendable, Equatable, Identifiable {
	public var id: UUID
	public var name: String
	public var createdAt: Date
	public var feedings: [Feeding]
	/// The rise this baker calls ready. Doubled suits most; a lively starter triples.
	public var readyRatio: Double

	public init(
		id: UUID = UUID(),
		name: String,
		createdAt: Date = Date(),
		feedings: [Feeding] = [],
		readyRatio: Double = 2
	) {
		self.id = id
		self.name = name
		self.createdAt = createdAt
		self.feedings = feedings
		self.readyRatio = readyRatio
	}

	public var current: Feeding? { feedings.max { $0.fedAt < $1.fedAt } }

	private func readiness(_ ratio: Double) -> Double {
		min(max((ratio - 1) / (max(readyRatio, 1.1) - 1), 0), 1)
	}

	/// Total hours to ready implied by one photo, when it shows enough rise to say.
	private func hoursImplied(_ feeding: Feeding, _ photo: StarterPhoto, _ ratio: Double) -> Double? {
		let share = readiness(ratio)
		let elapsed = photo.takenAt.timeIntervalSince(feeding.fedAt) / 3600
		guard share >= 0.15, elapsed > 0 else { return nil }
		return elapsed / RiseCurve.time(for: share)
	}

	/// How this starter's own past feedings compare with the typical time: 1.2 is 20 % slower. Only
	/// photos caught part-way up count, since one taken after the peak can't say when it got there.
	public var pace: Double {
		let latest = current?.id
		let past = feedings.filter { $0.id != latest }.compactMap { feeding -> Double? in
			guard let (photo, ratio) = feeding.measured.last(where: { (0.3...0.99).contains(readiness($0.ratio)) }),
				  let hours = hoursImplied(feeding, photo, ratio) else { return nil }
			return hours / feeding.typicalHours
		}.sorted()
		guard !past.isEmpty else { return 1 }
		let middle = past.count / 2
		let median = past.count % 2 == 1 ? past[middle] : (past[middle - 1] + past[middle]) / 2
		return min(max(median, 0.5), 2)
	}

	public func assess(at now: Date = Date()) -> StarterAssessment? {
		guard let feeding = current else { return nil }
		let typicalReady = feeding.fedAt.addingTimeInterval(feeding.typicalHours * pace * 3600)
		let measured = feeding.measured

		guard let (photo, ratio) = measured.last else {
			return StarterAssessment(
				phase: now >= typicalReady ? .needsPhoto : .justFed,
				readiness: 0, riseRatio: nil, readyAt: typicalReady, fromPhoto: false
			)
		}

		let highest = measured.map(\.ratio).max() ?? ratio
		let share = readiness(ratio)
		let implied = hoursImplied(feeding, photo, ratio)
		let reached = measured.first { $0.ratio >= readyRatio }?.photo
		let readyAt = reached?.takenAt
			?? implied.map { feeding.fedAt.addingTimeInterval($0 * 3600) }
			?? typicalReady

		// A flat starter only means something once it has had most of its usual time.
		let lookedLate = photo.takenAt.timeIntervalSince(feeding.fedAt)
			>= typicalReady.timeIntervalSince(feeding.fedAt) * 0.75
		let phase: StarterPhase = if highest >= 1.3, ratio < highest * 0.92 {
			// Height is a share of the photo, so allow a little for where the lines were put.
			.pastPeak
		} else if ratio >= readyRatio {
			.ready
		} else if share < 0.15, lookedLate {
			.sluggish
		} else if now >= readyAt {
			.needsPhoto
		} else if share >= 0.7 {
			.almost
		} else if share >= 0.15 {
			.rising
		} else {
			.justFed
		}
		return StarterAssessment(
			phase: phase, readiness: share, riseRatio: ratio, readyAt: readyAt,
			fromPhoto: reached != nil || implied != nil
		)
	}

	/// Ready by the clock, with no photo since to say otherwise. This is what raises the badge.
	public func needsLook(at now: Date = Date()) -> Bool {
		guard let feeding = current, let state = assess(at: now) else { return false }
		let lastLook = feeding.photos.map(\.takenAt).max() ?? feeding.fedAt
		return now >= state.readyAt && lastLook < state.readyAt
	}

	public func upcomingAlerts(from now: Date = Date()) -> [DoughAlert] {
		guard let feeding = current, let state = assess(at: now),
			  state.phase != .ready, state.phase != .pastPeak else { return [] }

		func alert(_ suffix: String, _ kind: DoughAlert.Kind, _ at: Date, _ title: String, _ body: String) -> DoughAlert {
			DoughAlert(
				id: "\(id.uuidString)|starter|\(suffix)", batchID: id, batchName: name,
				stageID: "starter", kind: kind, fireAt: at, title: title, body: body
			)
		}
		let nearly = feeding.fedAt.addingTimeInterval(state.readyAt.timeIntervalSince(feeding.fedAt) * 0.85)
		return [
			alert("soon", .starterSoon, nearly, "\(name) is getting close", "Take a photo to see how far up the jar it is."),
			alert("ready", .starterReady, state.readyAt, "\(name) should be ready", "Take a photo to check it before you mix.")
		].filter { $0.fireAt > now }
	}
}
