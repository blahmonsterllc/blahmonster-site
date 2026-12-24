package com.blahmonster.prooflab.tiles

import android.app.AlarmManager
import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.content.BroadcastReceiver
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import com.blahmonster.prooflab.core.TileItem
import com.blahmonster.prooflab.core.Tiles
import com.blahmonster.prooflab.data.Stores

/**
 * Keeps the home screen widget right with the app closed. The countdown runs by itself; one alarm at
 * a time wakes this when what it says needs to change. The Quick Settings tile needs none of this,
 * as the system asks it afresh each time the panel opens.
 */
object TileUpdater {
	fun items(context: Context, now: Long = System.currentTimeMillis()): List<TileItem> {
		val stores = Stores(context)
		return Tiles.items(stores.batches.load(), stores.starters.load(), now)
	}

	fun refresh(context: Context, now: Long = System.currentTimeMillis()) {
		val stores = Stores(context)
		val batches = stores.batches.load()
		val starters = stores.starters.load()

		val manager = AppWidgetManager.getInstance(context)
		val ids = manager?.getAppWidgetIds(ComponentName(context, ProofWidget::class.java)) ?: IntArray(0)
		if (ids.isNotEmpty()) {
			val items = Tiles.items(batches, starters, now)
			ids.forEach { id ->
				val height = manager.getAppWidgetOptions(id).getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_HEIGHT)
				val views = ProofWidget.views(context, items, now, height.takeIf { it > 0 } ?: ProofWidget.USUAL_HEIGHT)
				manager.updateAppWidget(id, views)
			}
		}

		val alarms = context.getSystemService(AlarmManager::class.java)
		val wake = PendingIntent.getBroadcast(
			context, 0, Intent(context, TileReceiver::class.java),
			PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,
		)
		alarms.cancel(wake)
		val next = Tiles.changes(batches, starters, now).firstOrNull() ?: return
		runCatching { alarms.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, next, wake) }
			.onFailure { alarms.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, next, wake) }
	}
}

class TileReceiver : BroadcastReceiver() {
	override fun onReceive(context: Context, intent: Intent) = TileUpdater.refresh(context.applicationContext)
}
