package com.blahmonster.prooflab.core

import kotlin.math.roundToInt

/** What the dough should be doing right now, going by the time and temperature it has had. */
data class ProofGuidance(
	/** Share of the stage's fermentation done. Goes past 1 when it's running over. */
	val fraction: Double,
	/** How much bigger it should be than at the start of the stage. Null where size isn't the test. */
	val expectedRisePercent: Int?,
	val targetRisePercent: Int?,
	val headline: String,
	val lookFor: String,
)

object ProofGuide {
	/** Shares of a stage at which the wording can change. */
	val turningPoints = listOf(0.25, 0.4, 0.5, 0.85, 1.0, 1.15)

	/** Rise to aim for by the end of a stage. */
	fun targetRisePercent(plan: FermentationPlan, stage: PlanStage): Int? = when (stage.kind) {
		StageKind.BULK -> {
			// A bulk doing most of the work goes most of the way; one before a long retard barely starts.
			val share = if (plan.fermentationLoadHours > 0) stage.equivalentHours / plan.fermentationLoadHours else 1.0
			if (share >= 0.6) 75 else if (share >= 0.25) 50 else 20
		}
		StageKind.COLD_RETARD -> 40
		StageKind.FINAL_PROOF -> 80
		StageKind.PREFERMENT -> when (plan.prefermentKind) {
			PrefermentKind.POOLISH -> 150
			PrefermentKind.BIGA, PrefermentKind.OLD_DOUGH -> 75
			else -> 100
		}
		else -> null
	}

	fun guide(batch: Batch, stage: ScheduledStage, now: Long): ProofGuidance? {
		val kind = stage.stage.kind
		if (!kind.ferments) return null
		val span = (stage.end - stage.start).toDouble()
		if (span <= 0 || now < stage.start) return null

		val fraction = (now - stage.start) / span
		val target = targetRisePercent(batch.plan, stage.stage)
		val expected = target?.let { (it * RiseCurve.riseAt(fraction) / 5).roundToInt() * 5 }
		val (headline, lookFor) = words(kind, fraction)
		return ProofGuidance(fraction, expected, target, headline, lookFor)
	}

	private fun words(kind: StageKind, fraction: Double): Pair<String, String> = when {
		kind == StageKind.COLD_RETARD -> when {
			fraction < 0.25 -> "Cooling down" to "Still rising until the middle is cold. Keep it covered."
			fraction < 1 -> "Slow and steady" to "Small bubbles under the skin. It should look alive, not flat."
			else -> "Cold time done" to "Good to use. It keeps fermenting slowly, so watch the use-by time."
		}
		kind == StageKind.TEMPER -> when {
			fraction < 0.5 -> "Too cold to stretch" to "Firm and springs straight back. Leave it covered."
			fraction < 1 -> "Loosening up" to "Spreading a little and softer at the edges."
			else -> "Ready to stretch" to "Relaxed, and a poke comes back slowly."
		}
		kind == StageKind.BENCH -> when {
			fraction < 1 -> "Resting" to "Wait until it stops springing back when you tug it."
			else -> "Rested" to "Holds its shape without pulling back. Shape it now."
		}
		kind == StageKind.PREFERMENT -> when {
			fraction < 0.4 -> "Getting going" to "A few bubbles, not much height yet."
			fraction < 0.85 -> "Climbing" to "Domed on top and bubbly right through."
			fraction < 1.15 -> "At its best" to "Domed and just starting to dip in the middle. Mix now."
			else -> "Going over" to "Sunk in the middle and sharp-smelling. Use it straight away."
		}
		kind == StageKind.FINAL_PROOF -> when {
			fraction < 0.4 -> "Early" to "A poke springs straight back. It needs longer."
			fraction < 0.85 -> "Coming along" to "Puffy, and a poke fills in quickly."
			fraction < 1.15 -> "Ready to bake" to "A poke comes back slowly and leaves a small dent."
			else -> "Going over" to "If a poke doesn't come back at all, bake it now."
		}
		else -> when {
			fraction < 0.4 -> "Early" to "Dense and tacky, few bubbles. Folds belong here."
			fraction < 0.85 -> "Building" to "Smoother, holding its shape, bubbles at the edges."
			fraction < 1.15 -> "Ready to divide" to "Domed at the edges, jiggles, and pulls away from the tub."
			else -> "Going over" to "Slack and sticky means it's past its best. Divide now and shorten the proof."
		}
	}
}
