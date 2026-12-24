import Foundation

/// What the dough should be doing right now, going by the time and temperature it has had.
public struct ProofGuidance: Sendable, Equatable {
	/// Share of the stage's fermentation done. Goes past 1 when it's running over.
	public let fraction: Double
	/// How much bigger it should be than at the start of the stage. Nil where size isn't the test.
	public let expectedRisePercent: Int?
	public let targetRisePercent: Int?
	public let headline: String
	public let lookFor: String
}

public enum ProofGuide {
	/// Shares of a stage at which the wording can change.
	static let turningPoints = [0.25, 0.4, 0.5, 0.85, 1, 1.15]

	/// Rise to aim for by the end of a stage.
	public static func targetRisePercent(plan: FermentationPlan, stage: PlanStage) -> Int? {
		switch stage.kind {
		case .bulk:
			// A bulk doing most of the work goes most of the way; one before a long retard barely starts.
			let load = plan.fermentationLoadHours
			let share = load > 0 ? stage.equivalentHours / load : 1
			return share >= 0.6 ? 75 : share >= 0.25 ? 50 : 20
		case .coldRetard: return 40
		case .finalProof: return 80
		case .preferment:
			switch plan.prefermentKind {
			case .poolish: return 150
			case .biga, .oldDough: return 75
			case .levain, .none: return 100
			}
		default: return nil
		}
	}

	public static func guide(batch: Batch, stage: ScheduledStage, at now: Date = Date()) -> ProofGuidance? {
		let kind = stage.stage.kind
		guard kind.ferments, stage.duration > 0, now >= stage.start else { return nil }

		let fraction = now.timeIntervalSince(stage.start) / stage.duration
		let target = targetRisePercent(plan: batch.plan, stage: stage.stage)
		let expected = target.map { Int((Double($0) * RiseCurve.rise(at: fraction) / 5).rounded()) * 5 }
		let (headline, lookFor) = words(kind, fraction)
		return ProofGuidance(
			fraction: fraction, expectedRisePercent: expected, targetRisePercent: target,
			headline: headline, lookFor: lookFor
		)
	}

	private static func words(_ kind: StageKind, _ fraction: Double) -> (String, String) {
		switch kind {
		case .coldRetard:
			switch fraction {
			case ..<0.25: ("Cooling down", "Still rising until the middle is cold. Keep it covered.")
			case ..<1: ("Slow and steady", "Small bubbles under the skin. It should look alive, not flat.")
			default: ("Cold time done", "Good to use. It keeps fermenting slowly, so watch the use-by time.")
			}
		case .temper:
			switch fraction {
			case ..<0.5: ("Too cold to stretch", "Firm and springs straight back. Leave it covered.")
			case ..<1: ("Loosening up", "Spreading a little and softer at the edges.")
			default: ("Ready to stretch", "Relaxed, and a poke comes back slowly.")
			}
		case .bench:
			fraction < 1
				? ("Resting", "Wait until it stops springing back when you tug it.")
				: ("Rested", "Holds its shape without pulling back. Shape it now.")
		case .preferment:
			switch fraction {
			case ..<0.4: ("Getting going", "A few bubbles, not much height yet.")
			case ..<0.85: ("Climbing", "Domed on top and bubbly right through.")
			case ..<1.15: ("At its best", "Domed and just starting to dip in the middle. Mix now.")
			default: ("Going over", "Sunk in the middle and sharp-smelling. Use it straight away.")
			}
		case .finalProof:
			switch fraction {
			case ..<0.4: ("Early", "A poke springs straight back. It needs longer.")
			case ..<0.85: ("Coming along", "Puffy, and a poke fills in quickly.")
			case ..<1.15: ("Ready to bake", "A poke comes back slowly and leaves a small dent.")
			default: ("Going over", "If a poke doesn't come back at all, bake it now.")
			}
		default:
			switch fraction {
			case ..<0.4: ("Early", "Dense and tacky, few bubbles. Folds belong here.")
			case ..<0.85: ("Building", "Smoother, holding its shape, bubbles at the edges.")
			case ..<1.15: ("Ready to divide", "Domed at the edges, jiggles, and pulls away from the tub.")
			default: ("Going over", "Slack and sticky means it's past its best. Divide now and shorten the proof.")
			}
		}
	}
}
