package com.blahmonster.prooflab.core

import kotlin.math.asin
import kotlin.math.ln
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin
import kotlinx.serialization.Serializable

/**
 * The shape a rise follows: slow to start, quickest in the middle, slowing into the peak. Used in
 * both directions, for what a rise should be by now and for how long is left given what it is.
 */
object RiseCurve {
	/** Share of the full rise reached after this share of the time. */
	fun riseAt(timeFraction: Double): Double {
		val x = min(max(timeFraction, 0.0), 1.0)
		return x * x * (3 - 2 * x)
	}

	/** Share of the time used once this share of the rise is reached. */
	fun timeFor(riseFraction: Double): Double {
		val f = min(max(riseFraction, 0.0), 1.0)
		return 0.5 - sin(asin(1 - 2 * f) / 3)
	}
}

/**
 * Three lines across a photo of the jar, as fractions of the photo's height from the top. The band
 * is the rubber band or marker line put on when the starter was fed.
 */
@Serializable
data class JarMarks(val levelY: Double, val bandY: Double, val bottomY: Double) {
	/** Height now over height when fed: 2.0 is doubled. Null when the lines can't make a jar. */
	val riseRatio: Double?
		get() {
			val fed = bottomY - bandY
			val now = bottomY - levelY
			return if (fed < 0.02 || now <= 0) null else now / fed
		}
}

@Serializable
data class StarterPhoto(
	val id: String,
	val takenAt: Long,
	val fileName: String,
	val marks: JarMarks? = null,
)

@Serializable
data class Feeding(
	val id: String,
	val fedAt: Long,
	val starterGrams: Double = 25.0,
	val flourGrams: Double = 50.0,
	val waterGrams: Double = 50.0,
	val temperatureC: Double = 24.0,
	val photos: List<StarterPhoto> = emptyList(),
) {
	/**
	 * Hours to peak from the feed ratio and temperature alone. Growth is exponential, so ten times
	 * the flour adds hours rather than multiplying them: about 4½ h at 24 °C fed 1:1:1, 8½ h at
	 * 1:5:5. A starting guess, corrected by photos and by the starter's own history.
	 */
	val typicalHours: Double
		get() {
			val ratio = if (starterGrams > 0) max(flourGrams, 0.0) / starterGrams else 1.0
			val warm = max(2.5, 4.5 + 2.5 * ln(max(ratio, 0.1)))
			return Fermentation.hoursForEquivalent(warm, temperatureC)
		}

	/** Photos whose lines give a rise, oldest first. */
	val measured: List<Pair<StarterPhoto, Double>>
		get() = photos.sortedBy { it.takenAt }.mapNotNull { photo ->
			photo.marks?.riseRatio?.let { photo to it }
		}
}

enum class StarterPhase(val label: String) {
	JUST_FED("Just fed"),
	RISING("Rising"),
	ALMOST("Almost ready"),
	READY("Ready to use"),
	PAST_PEAK("Past its peak"),
	SLUGGISH("Slow to start"),
	NEEDS_PHOTO("Check it"),
}

data class StarterAssessment(
	val phase: StarterPhase,
	/** 0 when just fed, 1 at the rise the baker calls ready. */
	val readiness: Double,
	val riseRatio: Double?,
	val readyAt: Long,
	/** True when a photo set [readyAt], false when it is only the typical time. */
	val fromPhoto: Boolean,
	val advice: String,
)

@Serializable
data class Starter(
	val id: String,
	val name: String,
	val createdAt: Long,
	val feedings: List<Feeding> = emptyList(),
	/** The rise this baker calls ready. Doubled suits most; a lively starter triples. */
	val readyRatio: Double = 2.0,
) {
	val current: Feeding? get() = feedings.maxByOrNull { it.fedAt }

	private fun readiness(ratio: Double): Double =
		min(max((ratio - 1) / (max(readyRatio, 1.1) - 1), 0.0), 1.0)

	/** Total hours to ready implied by one photo, when it shows enough rise to say. */
	private fun hoursImplied(feeding: Feeding, photo: StarterPhoto, ratio: Double): Double? {
		val share = readiness(ratio)
		val elapsed = (photo.takenAt - feeding.fedAt).toDouble() / HOUR_MILLIS
		if (share < 0.15 || elapsed <= 0) return null
		return elapsed / RiseCurve.timeFor(share)
	}

	/**
	 * How this starter's own past feedings compare with the typical time: 1.2 is 20 % slower. Only
	 * photos caught part-way up count, since one taken after the peak can't say when it got there.
	 */
	val pace: Double
		get() {
			val past = feedings.filter { it.id != current?.id }.mapNotNull { feeding ->
				feeding.measured.lastOrNull { (_, ratio) -> readiness(ratio) in 0.3..0.99 }
					?.let { (photo, ratio) -> hoursImplied(feeding, photo, ratio) }
					?.let { it / feeding.typicalHours }
			}.sorted()
			if (past.isEmpty()) return 1.0
			val middle = past.size / 2
			val median = if (past.size % 2 == 1) past[middle] else (past[middle - 1] + past[middle]) / 2
			return min(max(median, 0.5), 2.0)
		}

	fun assess(now: Long): StarterAssessment? {
		val feeding = current ?: return null
		val typicalReady = feeding.fedAt + hoursToMillis(feeding.typicalHours * pace)
		val measured = feeding.measured
		val latest = measured.lastOrNull()

		if (latest == null) {
			val phase = if (now >= typicalReady) StarterPhase.NEEDS_PHOTO else StarterPhase.JUST_FED
			return StarterAssessment(phase, 0.0, null, typicalReady, false, advice(phase))
		}

		val (photo, ratio) = latest
		val highest = measured.maxOf { it.second }
		val share = readiness(ratio)
		val implied = hoursImplied(feeding, photo, ratio)
		val reached = measured.firstOrNull { it.second >= readyRatio }?.first
		val readyAt = when {
			reached != null -> reached.takenAt
			implied != null -> feeding.fedAt + hoursToMillis(implied)
			else -> typicalReady
		}

		// A flat starter only means something once it has had most of its usual time.
		val lookedLate = photo.takenAt - feeding.fedAt >= (typicalReady - feeding.fedAt) * 0.75
		val phase = when {
			// Height is a share of the photo, so allow a little for where the lines were put.
			highest >= 1.3 && ratio < highest * 0.92 -> StarterPhase.PAST_PEAK
			ratio >= readyRatio -> StarterPhase.READY
			share < 0.15 && lookedLate -> StarterPhase.SLUGGISH
			now >= readyAt -> StarterPhase.NEEDS_PHOTO
			share >= 0.7 -> StarterPhase.ALMOST
			share >= 0.15 -> StarterPhase.RISING
			else -> StarterPhase.JUST_FED
		}
		return StarterAssessment(phase, share, ratio, readyAt, reached != null || implied != null, advice(phase))
	}

	private fun advice(phase: StarterPhase): String = when (phase) {
		StarterPhase.JUST_FED -> "Leave it be. A photo is worth taking once it climbs above the band."
		StarterPhase.RISING -> "On its way. Look for bubbles against the glass, not just on top."
		StarterPhase.ALMOST -> "Get the flour weighed. It should still be domed when you use it."
		StarterPhase.READY -> "Use it now, while the top is domed. A spoonful should float in water."
		StarterPhase.PAST_PEAK ->
			"It has started to fall. Usable for a few hours with more tang, or feed it again."
		StarterPhase.SLUGGISH -> "Barely moved for the time it's had. Try somewhere warmer, or feed it again."
		StarterPhase.NEEDS_PHOTO -> "It should be about ready. Take a photo to be sure."
	}

	/** Ready by the clock, with no photo since to say otherwise. This is what raises the badge. */
	fun needsLook(now: Long): Boolean {
		val feeding = current ?: return false
		val state = assess(now) ?: return false
		val lastLook = feeding.photos.maxOfOrNull { it.takenAt } ?: feeding.fedAt
		return now >= state.readyAt && lastLook < state.readyAt
	}

	fun upcomingAlerts(now: Long): List<DoughAlert> {
		val feeding = current ?: return emptyList()
		val state = assess(now) ?: return emptyList()
		if (state.phase == StarterPhase.READY || state.phase == StarterPhase.PAST_PEAK) return emptyList()

		val nearly = feeding.fedAt + ((state.readyAt - feeding.fedAt) * 0.85).toLong()
		return listOf(
			alert("soon", DoughAlert.Kind.STARTER_SOON, nearly, "$name is getting close", "Take a photo to see how far up the jar it is."),
			alert("ready", DoughAlert.Kind.STARTER_READY, state.readyAt, "$name should be ready", "Take a photo to check it before you mix."),
		).filter { it.fireAt > now }
	}

	private fun alert(suffix: String, kind: DoughAlert.Kind, at: Long, title: String, body: String) =
		DoughAlert("$id|starter|$suffix", id, name, "starter", kind, at, title, body)
}
