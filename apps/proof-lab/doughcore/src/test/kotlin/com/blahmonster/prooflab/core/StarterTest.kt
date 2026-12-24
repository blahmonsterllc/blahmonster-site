package com.blahmonster.prooflab.core

import kotlin.math.abs
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertNotNull
import kotlin.test.assertNull
import kotlin.test.assertTrue

class JarDetectorTest {
	private fun check(name: String, jar: SyntheticJar, tolerance: Double = 0.02) {
		val found = assertNotNull(JarDetector.detect(jar.draw()), "$name: found nothing")
		assertTrue(abs(found.bandY - jar.band) < tolerance, "$name: band ${found.bandY} wanted ${jar.band}")
		assertTrue(abs(found.levelY - jar.level) < tolerance, "$name: level ${found.levelY} wanted ${jar.level}")
		assertTrue(abs(found.bottomY - jar.bottom) < tolerance, "$name: bottom ${found.bottomY} wanted ${jar.bottom}")
	}

	@Test
	fun `finds the lines across bands, flours and backgrounds`() {
		val bands = mapOf("red" to 0xC0392B, "blue" to 0x2E5FA3, "green" to 0x3C8D40, "marker" to 0x1B1B1B)
		val flours = mapOf("white" to 0xE8DCC0, "wheat" to 0xC9AE84, "rye" to 0xA98A63)
		val walls = mapOf("grey" to 0x8FA3A8, "dark" to 0x33383B, "white" to 0xF2F4F5, "green" to 0x6F8F72)
		for ((b, band) in bands) for ((f, flour) in flours) for ((w, wall) in walls) for (level in listOf(0.25, 0.4, 0.52)) {
			check("$b/$f/$w/$level", SyntheticJar(level, 0.62, bandColor = band, starterColor = flour, wallColor = wall))
		}
	}

	@Test
	fun `just fed, the starter sits at the band`() {
		check("fresh", SyntheticJar(level = 0.6, band = 0.6))
	}

	@Test
	fun `streaks on the glass above a fallen starter are not its top`() {
		check("smear", SyntheticJar(level = 0.45, band = 0.62, smear = true))
	}

	@Test
	fun `survives grain, glare and strong shadow`() {
		for (seed in 1..20) check("seed $seed", SyntheticJar(0.38, 0.62, noise = 22, shade = 0.45, seed = seed))
	}

	@Test
	fun `says nothing when there is no band`() {
		for (seed in 1..20) assertNull(JarDetector.detect(SyntheticJar(level = 0.4, band = 2.0, seed = seed).draw()))
	}

	@Test
	fun `a blank picture finds nothing`() {
		assertNull(JarDetector.detect(JarRaster(48, 240, ByteArray(48 * 240 * 3) { 120 })))
	}
}

class StarterTest {
	private fun marks(ratio: Double) = JarMarks(0.9 - 0.3 * ratio, 0.6, 0.9)
	private fun photo(hours: Double, ratio: Double?) =
		StarterPhoto("p$hours", hoursToMillis(hours), "", ratio?.let(::marks))
	private fun starter(vararg photos: StarterPhoto, history: List<Feeding> = emptyList()) =
		Starter("s", "Bubbles", 0, history + Feeding("now", 0, 25.0, 25.0, 25.0, 24.0, photos.toList()))

	@Test
	fun `the lines give the rise`() {
		assertEquals(2.0, JarMarks(0.3, 0.6, 0.9).riseRatio!!, 1e-9)
		assertNull(JarMarks(0.3, 0.9, 0.9).riseRatio)
	}

	@Test
	fun `the rise curve runs both ways`() {
		for (i in 0..20) assertEquals(i / 20.0, RiseCurve.timeFor(RiseCurve.riseAt(i / 20.0)), 1e-6)
	}

	@Test
	fun `a bigger feed and a cooler room both take longer`() {
		val base = Feeding("a", 0, 25.0, 25.0, 25.0, 24.0)
		assertEquals(4.5, base.typicalHours, 1e-9)
		assertTrue(base.copy(flourGrams = 125.0).typicalHours in 8.0..9.0)
		assertTrue(base.copy(temperatureC = 20.0).typicalHours > base.typicalHours * 1.2)
	}

	@Test
	fun `it goes from fed to rising to ready to past its peak`() {
		fun phase(now: Double, vararg p: StarterPhoto) = starter(*p).assess(hoursToMillis(now))!!.phase
		assertEquals(StarterPhase.JUST_FED, phase(1.0))
		assertEquals(StarterPhase.NEEDS_PHOTO, phase(5.0))
		assertEquals(StarterPhase.RISING, phase(2.5, photo(2.4, 1.4)))
		assertEquals(StarterPhase.ALMOST, phase(3.5, photo(3.4, 1.8)))
		assertEquals(StarterPhase.READY, phase(4.5, photo(4.4, 2.05)))
		assertEquals(StarterPhase.PAST_PEAK, phase(9.0, photo(5.0, 2.4), photo(8.9, 1.8)))
		assertEquals(StarterPhase.SLUGGISH, phase(4.5, photo(4.4, 1.05)))
	}

	@Test
	fun `an early flat photo does not call it sluggish hours later`() {
		assertEquals(StarterPhase.NEEDS_PHOTO, starter(photo(0.1, 1.0)).assess(hoursToMillis(6.0))!!.phase)
	}

	@Test
	fun `half way up at three hours means ready at six`() {
		val state = starter(photo(3.0, 1.5)).assess(hoursToMillis(3.0))!!
		assertTrue(state.fromPhoto)
		assertEquals(6.0, state.readyAt.toDouble() / HOUR_MILLIS, 1e-6)
	}

	@Test
	fun `it learns that this starter is slow`() {
		val slow = Feeding("old", -hoursToMillis(48.0), 25.0, 25.0, 25.0, 24.0, listOf(
			StarterPhoto("x", hoursToMillis(3.0) - hoursToMillis(48.0), "", marks(1.5)),
		))
		val starter = starter(history = listOf(slow))
		assertEquals(6.0 / 4.5, starter.pace, 1e-6)
		assertEquals(6.0, starter.assess(0)!!.readyAt.toDouble() / HOUR_MILLIS, 1e-6)
	}

	@Test
	fun `a photo with no lines changes nothing`() {
		assertEquals(starter().assess(0)!!.readyAt, starter(photo(2.0, null)).assess(0)!!.readyAt)
	}

	@Test
	fun `alerts move with the photo and stop once it is ready`() {
		val plain = starter().upcomingAlerts(0)
		assertEquals(listOf(DoughAlert.Kind.STARTER_SOON, DoughAlert.Kind.STARTER_READY), plain.map { it.kind })
		val slower = starter(photo(3.0, 1.5)).upcomingAlerts(hoursToMillis(3.0))
		assertTrue(slower.last().fireAt > plain.last().fireAt)
		assertTrue(starter(photo(4.0, 2.1)).upcomingAlerts(hoursToMillis(4.0)).isEmpty())
	}

	@Test
	fun `the badge counts a starter until someone looks`() {
		val late = hoursToMillis(5.0)
		assertEquals(1, AlertScheduler.currentBadge(emptyList(), late, listOf(starter())))
		assertEquals(0, AlertScheduler.currentBadge(emptyList(), late, listOf(starter(photo(4.9, 2.1)))))
		val badges = AlertScheduler.badgedAlerts(emptyList(), 0, starters = listOf(starter())).map { it.second }
		assertEquals(listOf(0, 1), badges)
	}
}

class ProofGuideTest {
	private fun batch(plan: FermentationPlan, progress: Map<String, StageProgress> = emptyMap()) =
		Batch("b", "b", 0, 0, StyleLibrary.all.first().formula, plan, progress = progress)

	@Test
	fun `a cooler room stretches the bulk to the same fermentation`() {
		val plan = PlanLibrary.sameDayStraight
		val bulk = plan.stages.first { it.id == "bulk" }
		val cool = batch(plan, mapOf("bulk" to StageProgress(measuredTemperatureC = 20.0)))
		val hours = cool.hoursFor(bulk)
		assertTrue(hours > bulk.hours)
		assertEquals(bulk.equivalentHours, Fermentation.equivalentHours(hours, 20.0), 1e-9)
		assertTrue(cool.readyAt > batch(plan).readyAt)
	}

	@Test
	fun `temperature does not change how long mixing takes`() {
		val plan = PlanLibrary.sameDayStraight
		val warm = batch(plan, mapOf("mix" to StageProgress(measuredTemperatureC = 30.0)))
		assertEquals(0.25, warm.hoursFor(plan.stages.first()), 1e-12)
	}

	@Test
	fun `expected rise climbs to the target and stops there`() {
		for (plan in PlanLibrary.all) {
			val batch = batch(plan)
			for (stage in batch.timeline) {
				val span = stage.end - stage.start
				val seen = (0..12).mapNotNull { ProofGuide.guide(batch, stage, stage.start + span * it / 10) }
				if (!stage.stage.kind.ferments) assertTrue(seen.isEmpty())
				else {
					assertEquals(13, seen.size)
					val rises = seen.mapNotNull { it.expectedRisePercent }
					assertEquals(rises.sorted(), rises, "${plan.id}/${stage.id}")
					seen.last().targetRisePercent?.let { assertEquals(it, rises.last()) }
				}
			}
		}
	}

	@Test
	fun `a bulk before a long retard is stopped much earlier`() {
		fun target(plan: FermentationPlan) = ProofGuide.targetRisePercent(plan, plan.stages.first { it.kind == StageKind.BULK })
		assertEquals(20, target(PlanLibrary.coldBallRetard))
		assertEquals(75, target(PlanLibrary.sourdoughCountryLoaf))
	}
}
