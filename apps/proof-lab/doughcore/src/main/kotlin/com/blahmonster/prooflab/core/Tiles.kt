package com.blahmonster.prooflab.core

import kotlin.math.ceil

/** One line on a widget or tile: what it is, what it's doing, and when that changes. */
data class TileItem(
	val id: String,
	val isStarter: Boolean,
	/** The batch or starter. */
	val name: String,
	/** The stage or the starter's state. */
	val status: String,
	/** What to look for, or what to do. */
	val hint: String,
	/** Something is waiting on the baker, so there's nothing to count down to. */
	val needsYou: Boolean,
	val countdownTo: Long?,
)

/** Decides what the widgets and tiles say, so both platforms say the same thing. */
object Tiles {
	/** Whatever needs the baker first, then whatever changes soonest. */
	fun items(batches: List<Batch>, starters: List<Starter>, now: Long): List<TileItem> =
		(batches.filterNot { it.isArchived || it.isFinished }.mapNotNull { item(it, now) } +
			starters.mapNotNull { item(it, now) })
			.sortedWith(compareByDescending<TileItem> { it.needsYou }.thenBy { it.countdownTo ?: Long.MAX_VALUE })

	private fun item(batch: Batch, now: Long): TileItem? {
		val due = batch.dueStages(now).lastOrNull()
		if (due != null && !movedOn(batch, due, now)) {
			val hint = ProofGuide.guide(batch, due, now)?.lookFor ?: "Tick it off when you've dealt with it."
			return TileItem(batch.id, false, batch.name, "${due.stage.title} is up", hint, true, null)
		}
		val stage = batch.currentStage(now) ?: return null
		return when {
			now < stage.start -> TileItem(
				batch.id, false, batch.name, "Starts with ${stage.stage.title.lowercase()}", "Not started yet.", false, stage.start,
			)
			now < stage.end -> {
				val hint = ProofGuide.guide(batch, stage, now)?.lookFor ?: stage.stage.detail
				TileItem(batch.id, false, batch.name, stage.stage.title, hint, false, stage.end)
			}
			else -> TileItem(batch.id, false, batch.name, "All stages done", "Mark the bake done to log it.", true, null)
		}
	}

	/**
	 * Whether the baker has plainly carried on without ticking [due] off: the stage after it has
	 * been and gone as well, and something is still running to show instead.
	 */
	private fun movedOn(batch: Batch, due: ScheduledStage, now: Long): Boolean {
		val timeline = batch.timeline
		val next = timeline.getOrNull(timeline.indexOfFirst { it.id == due.id } + 1) ?: return false
		return now >= next.end && now < timeline.last().end
	}

	private fun item(starter: Starter, now: Long): TileItem? {
		val state = starter.assess(now) ?: return null
		val needsYou = state.phase in setOf(StarterPhase.READY, StarterPhase.NEEDS_PHOTO, StarterPhase.SLUGGISH)
		// A starter past its peak isn't urgent; it just wants feeding whenever.
		val counting = !needsYou && state.phase != StarterPhase.PAST_PEAK && state.readyAt > now
		return TileItem(
			starter.id, true, starter.name, state.phase.label, state.advice, needsYou, state.readyAt.takeIf { counting },
		)
	}

	private fun moments(stage: ScheduledStage): List<Long> {
		val along = if (stage.stage.kind.ferments) {
			// Rounded up, so that waking at one lands on the new wording rather than just short of it.
			ProofGuide.turningPoints.map { stage.start + ceil((stage.end - stage.start) * it).toLong() }
		} else {
			emptyList()
		}
		return along + stage.start + stage.end
	}

	/** Every moment ahead when a tile would need to say something different. */
	fun changes(batches: List<Batch>, starters: List<Starter>, now: Long): List<Long> =
		(batches.filterNot { it.isArchived || it.isFinished }.flatMap { b -> b.timeline.flatMap(::moments) } +
			starters.mapNotNull { it.assess(now)?.readyAt })
			.filter { it > now }.distinct().sorted()
}
