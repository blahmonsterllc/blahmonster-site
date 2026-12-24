package com.blahmonster.prooflab.tiles

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.Context
import android.content.Intent
import android.os.Bundle
import android.os.SystemClock
import android.view.View
import android.widget.RemoteViews
import com.blahmonster.prooflab.MainActivity
import com.blahmonster.prooflab.R
import com.blahmonster.prooflab.core.TileItem

/** The home screen tile: what's fermenting, with a live countdown, up to three at once. */
class ProofWidget : AppWidgetProvider() {
	override fun onUpdate(context: Context, manager: AppWidgetManager, ids: IntArray) =
		TileUpdater.refresh(context.applicationContext)

	override fun onAppWidgetOptionsChanged(context: Context, manager: AppWidgetManager, id: Int, options: Bundle) =
		TileUpdater.refresh(context.applicationContext)

	companion object {
		/** What a home screen allows before it says how tall the widget is. */
		const val USUAL_HEIGHT = 110
		private const val ROW_HEIGHT = 46

		/** [heightDp] decides how many fit, and whether there's room to say what to look for. */
		fun views(context: Context, items: List<TileItem>, now: Long, heightDp: Int = USUAL_HEIGHT): RemoteViews {
			val rows = ((heightDp - 16) / ROW_HEIGHT).coerceIn(1, 4)
			val views = RemoteViews(context.packageName, R.layout.widget_proof)
			views.setOnClickPendingIntent(R.id.widget_root, openApp(context))
			views.setViewVisibility(R.id.widget_empty, if (items.isEmpty()) View.VISIBLE else View.GONE)
			views.removeAllViews(R.id.widget_rows)
			items.take(rows).forEach { item ->
				views.addView(R.id.widget_rows, row(context, item, now, showHint = items.size == 1 && rows > 1))
			}
			return views
		}

		private fun row(context: Context, item: TileItem, now: Long, showHint: Boolean): RemoteViews {
			val row = RemoteViews(context.packageName, R.layout.widget_row)
			row.setTextViewText(R.id.row_name, item.name)
			row.setTextViewText(R.id.row_status, item.status)
			row.setTextViewText(R.id.row_hint, item.hint)
			row.setViewVisibility(R.id.row_hint, if (showHint) View.VISIBLE else View.GONE)
			row.setViewVisibility(R.id.row_due, if (item.needsYou) View.VISIBLE else View.GONE)

			val until = item.countdownTo
			row.setViewVisibility(R.id.row_clock, if (until != null) View.VISIBLE else View.GONE)
			if (until != null) {
				row.setChronometer(R.id.row_clock, SystemClock.elapsedRealtime() + (until - now), null, true)
				row.setChronometerCountDown(R.id.row_clock, true)
			}
			return row
		}

		fun openApp(context: Context): PendingIntent = PendingIntent.getActivity(
			context, 0,
			Intent(context, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK),
			PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,
		)
	}
}
