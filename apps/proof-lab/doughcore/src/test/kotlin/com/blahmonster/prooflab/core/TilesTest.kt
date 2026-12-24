package com.blahmonster.prooflab.core

import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertTrue

class TilesTest {
	private val batch = Batch("b", "Friday", 0, 0, StyleLibrary.all.first().formula, PlanLibrary.coldBallRetard)
	private val starter = Starter("s", "Bubbles", 0, listOf(Feeding("f", 0, 25.0, 25.0, 25.0)))

	private fun tile(now: Double, b: Batch = batch) = Tiles.items(listOf(b), emptyList(), hoursToMillis(now)).single()

	@Test
	fun `counts down the running stage, then asks for you when it's up`() {
		val running = tile(1.0)
		assertEquals("Puntata", running.status)
		assertEquals(hoursToMillis(1.75), running.countdownTo)
		assertTrue(tile(2.0).needsYou)
	}

	@Test
	fun `a batch booked for later counts down to its start`() {
		val later = tile(0.0, batch.copy(startAt = hoursToMillis(5.0)))
		assertEquals("Starts with mix", later.status)
		assertEquals(hoursToMillis(5.0), later.countdownTo)
	}

	@Test
	fun `once time has run out it is the bake that's left, not the mix`() {
		val acknowledged = batch.copy(progress = batch.plan.stages.associate { it.id to StageProgress(acknowledgedAt = 1) })
		assertEquals("bake", acknowledged.currentStage(hoursToMillis(500.0))!!.id)
		assertEquals("All stages done", tile(500.0, acknowledged).status)
	}

	@Test
	fun `an unticked stage gives way once the baker has moved on`() {
		val loaf = Batch("l", "Loaf", 0, 0, StyleLibrary.all.first().formula, PlanLibrary.sourdoughCountryLoaf)
		val bulk = loaf.timeline.first { it.id == "bulk" }
		val item = Tiles.items(listOf(loaf), emptyList(), bulk.start + 60_000).single()
		assertEquals(bulk.stage.title, item.status)
		assertEquals(bulk.end, item.countdownTo)
	}

	@Test
	fun `whatever needs you comes first`() {
		val items = Tiles.items(listOf(batch), listOf(starter), hoursToMillis(5.0))
		assertTrue(items.first().needsYou)
		assertEquals(2, items.size)
	}

	@Test
	fun `every tile stays right until the next listed change`() {
		var now = 0L
		fun said(at: Long) = Tiles.items(listOf(batch), listOf(starter), at).map { listOf(it.id, it.status, it.hint, it.countdownTo) }
		for (next in Tiles.changes(listOf(batch), listOf(starter), 0)) {
			assertEquals(said(now), said(next - 1), "changed between $now and $next")
			now = next
		}
	}

	@Test
	fun `finished and archived batches leave the tiles`() {
		assertTrue(Tiles.items(listOf(batch.copy(isArchived = true)), emptyList(), 0).isEmpty())
	}
}
