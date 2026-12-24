package com.blahmonster.prooflab

import android.app.Application
import android.net.Uri
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.blahmonster.prooflab.core.Batch
import com.blahmonster.prooflab.core.BatchReview
import com.blahmonster.prooflab.core.MixerKind
import com.blahmonster.prooflab.core.StageProgress
import com.blahmonster.prooflab.core.Feeding
import com.blahmonster.prooflab.core.JarDetector
import com.blahmonster.prooflab.core.JarMarks
import com.blahmonster.prooflab.core.Starter
import com.blahmonster.prooflab.core.StarterPhoto
import com.blahmonster.prooflab.data.StarterPhotos
import com.blahmonster.prooflab.data.Stores
import com.blahmonster.prooflab.tiles.TileUpdater
import com.blahmonster.prooflab.data.SettingsStore
import com.blahmonster.prooflab.notify.Notifier
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import kotlinx.coroutines.Dispatchers
import java.util.UUID

class AppViewModel(application: Application) : AndroidViewModel(application) {
	private val stores = Stores(application)
	val photos = StarterPhotos(application)
	private val notifier = Notifier(application)
	private val settings = SettingsStore(application)

	private val _batches = MutableStateFlow(stores.batches.load())
	val batches: StateFlow<List<Batch>> = _batches.asStateFlow()

	private val _starters = MutableStateFlow(stores.starters.load())
	val starters: StateFlow<List<Starter>> = _starters.asStateFlow()

	private val _notificationsAllowed = MutableStateFlow(notifier.hasPermission())
	val notificationsAllowed: StateFlow<Boolean> = _notificationsAllowed.asStateFlow()

	var useFahrenheit: Boolean
		get() = settings.useFahrenheit
		set(value) {
			settings.useFahrenheit = value
			_settingsRevision.value += 1
		}

	var mixerCapacityKg: Double
		get() = settings.mixerCapacityKg
		set(value) {
			settings.mixerCapacityKg = value
			_settingsRevision.value += 1
		}

	var mixer: MixerKind
		get() = settings.mixer
		set(value) {
			settings.mixer = value
			_settingsRevision.value += 1
		}

	/** Bumped on any settings change so Compose recomposes what reads them. */
	private val _settingsRevision = MutableStateFlow(0)
	val settingsRevision: StateFlow<Int> = _settingsRevision.asStateFlow()

	init {
		notifier.ensureChannels()
		syncAlerts()
	}

	fun onPermissionResult(granted: Boolean) {
		_notificationsAllowed.value = granted
		if (granted) syncAlerts()
	}

	/** Stages elapse while the app is away, so the count is only right after a refresh. */
	fun refresh() {
		_notificationsAllowed.value = notifier.hasPermission()
		notifier.refreshSummary(_batches.value, _starters.value)
	}

	fun sendTestAlert() = notifier.sendTestAlert()

	// MARK: batches

	fun batch(id: String): Batch? = _batches.value.firstOrNull { it.id == id }

	fun activeBatches(): List<Batch> =
		_batches.value.filter { !it.isArchived && !it.isFinished }.sortedBy { it.readyAt }

	fun loggedBatches(): List<Batch> =
		_batches.value.filter { it.isArchived || it.isFinished }.sortedByDescending { it.createdAt }

	fun add(batch: Batch) {
		_batches.value = _batches.value + batch
		persist()
	}

	fun delete(batch: Batch) {
		_batches.value = _batches.value.filterNot { it.id == batch.id }
		persist()
	}

	fun setArchived(batch: Batch, archived: Boolean) = mutate(batch.id) { it.copy(isArchived = archived) }

	fun setNotes(id: String, notes: String) = mutate(id) { it.copy(notes = notes) }

	fun setReview(id: String, review: BatchReview) = mutate(id) { it.copy(review = review) }

	/**
	 * Start again from an existing run, keeping the formula and plan. This is the prototyping
	 * loop: clone, change one thing, bake, compare.
	 */
	fun clone(batch: Batch, startAt: Long): Batch {
		val copy = batch.copy(
			id = java.util.UUID.randomUUID().toString(),
			name = nextName(batch.name),
			createdAt = System.currentTimeMillis(),
			startAt = startAt,
			progress = emptyMap(),
			review = null,
			notes = "",
			isArchived = false,
		)
		add(copy)
		return copy
	}

	// MARK: stage control

	fun complete(batchId: String, stageId: String, at: Long = System.currentTimeMillis()) =
		mutateStage(batchId, stageId) { it.copy(completedAt = at, acknowledgedAt = at) }

	fun reopen(batchId: String, stageId: String) =
		mutateStage(batchId, stageId) { it.copy(completedAt = null) }

	fun acknowledge(batchId: String, stageId: String, at: Long = System.currentTimeMillis()) =
		mutateStage(batchId, stageId) { it.copy(acknowledgedAt = at) }

	/** Adds (or removes) time at the bench. Dough doesn't read clocks. */
	fun adjust(batchId: String, stageId: String, hours: Double) =
		mutateStage(batchId, stageId) {
			it.copy(adjustmentHours = it.adjustmentHours + hours, acknowledgedAt = null)
		}

	/** Re-times a stage to the same fermentation at what the thermometer says. */
	fun setTemperature(batchId: String, stageId: String, temperatureC: Double?) =
		mutateStage(batchId, stageId) { it.copy(measuredTemperatureC = temperatureC, acknowledgedAt = null) }

	// MARK: starters

	fun addStarter(name: String): String {
		val now = System.currentTimeMillis()
		val starter = Starter(UUID.randomUUID().toString(), name.ifBlank { "Starter" }, now)
		saveStarters(_starters.value + starter)
		return starter.id
	}

	fun deleteStarter(starter: Starter) {
		saveStarters(_starters.value.filterNot { it.id == starter.id })
		starter.feedings.flatMap { it.photos }.forEach { photos.delete(it.fileName) }
	}

	fun feed(starterId: String, feeding: Feeding) = mutateStarter(starterId) { it.copy(feedings = it.feedings + feeding) }

	fun setReadyRatio(starterId: String, ratio: Double) = mutateStarter(starterId) { it.copy(readyRatio = ratio) }

	/** Brings a photo in and finds the lines on it. Calls back with its id, or null if it won't open. */
	fun addPhoto(starterId: String, uri: Uri, onDone: (String?) -> Unit) {
		viewModelScope.launch {
			val fed = _starters.value.firstOrNull { it.id == starterId }?.current
			val photo = withContext(Dispatchers.IO) {
				val name = photos.import(uri) ?: return@withContext null
				val found = photos.load(name, sample = 2)?.let { JarDetector.detect(StarterPhotos.raster(it)) }
				StarterPhoto(
					UUID.randomUUID().toString(), System.currentTimeMillis(), name,
					found?.let { JarMarks(it.levelY, it.bandY, it.bottomY) },
				)
			}
			if (photo == null || fed == null) return@launch onDone(null)
			mutatePhotos(starterId, fed.id) { it + photo }
			onDone(photo.id)
		}
	}

	fun setMarks(starterId: String, photoId: String, marks: JarMarks) = mutateStarter(starterId) { starter ->
		starter.copy(feedings = starter.feedings.map { feeding ->
			feeding.copy(photos = feeding.photos.map { if (it.id == photoId) it.copy(marks = marks) else it })
		})
	}

	fun deletePhoto(starterId: String, photo: StarterPhoto) {
		mutateStarter(starterId) { starter ->
			starter.copy(feedings = starter.feedings.map { f -> f.copy(photos = f.photos.filterNot { it.id == photo.id }) })
		}
		photos.delete(photo.fileName)
	}

	private fun mutatePhotos(starterId: String, feedingId: String, change: (List<StarterPhoto>) -> List<StarterPhoto>) =
		mutateStarter(starterId) { starter ->
			starter.copy(feedings = starter.feedings.map { if (it.id == feedingId) it.copy(photos = change(it.photos)) else it })
		}

	private fun mutateStarter(id: String, change: (Starter) -> Starter) =
		saveStarters(_starters.value.map { if (it.id == id) change(it) else it })

	private fun saveStarters(starters: List<Starter>) {
		_starters.value = starters
		stores.starters.save(starters)
		syncAlerts()
	}

	private fun mutateStage(batchId: String, stageId: String, change: (StageProgress) -> StageProgress) {
		mutate(batchId) { batch ->
			val current = batch.progress[stageId] ?: StageProgress()
			batch.copy(progress = batch.progress + (stageId to change(current)))
		}
	}

	private fun mutate(id: String, change: (Batch) -> Batch) {
		_batches.value = _batches.value.map { if (it.id == id) change(it) else it }
		persist()
	}

	private fun persist() {
		stores.batches.save(_batches.value)
		syncAlerts()
	}

	private fun syncAlerts() {
		TileUpdater.refresh(getApplication())
		if (_notificationsAllowed.value) {
			notifier.reschedule(_batches.value, _starters.value)
		} else {
			notifier.refreshSummary(_batches.value, _starters.value)
		}
	}

	companion object {
		/** "Friday service" → "Friday service 2" → "Friday service 3" */
		fun nextName(name: String): String {
			val parts = name.trim().split(" ")
			val last = parts.lastOrNull()?.toIntOrNull()
			return if (last != null && parts.size > 1) {
				parts.dropLast(1).joinToString(" ") + " " + (last + 1)
			} else {
				"$name 2"
			}
		}
	}
}
