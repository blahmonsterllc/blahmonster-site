package com.blahmonster.prooflab.data

import android.content.Context
import android.util.Log
import com.blahmonster.prooflab.core.Batch
import com.blahmonster.prooflab.core.MixerKind
import com.blahmonster.prooflab.core.Starter
import java.io.File
import kotlinx.serialization.KSerializer
import kotlinx.serialization.builtins.ListSerializer
import kotlinx.serialization.json.Json

/**
 * A list kept as flat JSON in the app's files directory. The lists are short; a database would be
 * ceremony, and a plain file is easy to back up and to read when something looks wrong.
 */
class JsonStore<T>(context: Context, private val name: String, item: KSerializer<T>) {
	private val file = File(context.filesDir, "$name.json")
	private val serializer = ListSerializer(item)

	fun load(): List<T> {
		if (!file.exists()) return emptyList()
		return runCatching { json.decodeFromString(serializer, file.readText()) }.getOrElse {
			// The next save would overwrite it, so keep the unreadable file rather than lose it.
			Log.e("JsonStore", "could not read $name", it)
			runCatching { file.copyTo(File(file.parentFile, "$name.unreadable.json"), overwrite = true) }
			emptyList()
		}
	}

	fun save(items: List<T>) {
		runCatching {
			// Write beside the real file and swap, so a crash mid-write can't lose the lot.
			val temp = File(file.parentFile, "$name.json.tmp")
			temp.writeText(json.encodeToString(serializer, items))
			check(temp.renameTo(file)) { "could not replace $name" }
		}.onFailure { Log.e("JsonStore", "could not save $name", it) }
	}

	private companion object {
		val json = Json {
			prettyPrint = true
			ignoreUnknownKeys = true
			encodeDefaults = true
		}
	}
}

/** Everything on disk that the app, its alarms and its tiles all read. */
class Stores(context: Context) {
	val batches = JsonStore(context, "batches", Batch.serializer())
	val starters = JsonStore(context, "starters", Starter.serializer())
}

/** The handful of preferences that aren't part of a batch. */
class SettingsStore(context: Context) {
	private val prefs = context.getSharedPreferences("settings", Context.MODE_PRIVATE)

	var useFahrenheit: Boolean
		get() = prefs.getBoolean(KEY_FAHRENHEIT, false)
		set(value) = prefs.edit().putBoolean(KEY_FAHRENHEIT, value).apply()

	var mixerCapacityKg: Double
		get() = prefs.getFloat(KEY_CAPACITY, 20f).toDouble()
		set(value) = prefs.edit().putFloat(KEY_CAPACITY, value.toFloat()).apply()

	var mixer: MixerKind
		get() = runCatching {
			MixerKind.valueOf(prefs.getString(KEY_MIXER, MixerKind.SPIRAL.name)!!)
		}.getOrDefault(MixerKind.SPIRAL)
		set(value) = prefs.edit().putString(KEY_MIXER, value.name).apply()

	private companion object {
		const val KEY_FAHRENHEIT = "fahrenheit"
		const val KEY_CAPACITY = "mixerCapacityKg"
		const val KEY_MIXER = "mixer"
	}
}
