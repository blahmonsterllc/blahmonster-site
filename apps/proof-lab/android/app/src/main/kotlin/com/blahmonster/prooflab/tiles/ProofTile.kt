package com.blahmonster.prooflab.tiles

import android.annotation.SuppressLint
import android.content.Intent
import android.os.Build
import android.service.quicksettings.Tile
import android.service.quicksettings.TileService
import com.blahmonster.prooflab.MainActivity
import com.blahmonster.prooflab.R
import com.blahmonster.prooflab.core.Formatting
import com.blahmonster.prooflab.core.HOUR_MILLIS
import com.blahmonster.prooflab.core.TileItem

/** The Quick Settings tile: the one thing that matters most right now. Tapping it opens the app. */
class ProofTile : TileService() {
	override fun onStartListening() {
		val tile = qsTile ?: return
		val now = System.currentTimeMillis()
		val item = TileUpdater.items(this, now).firstOrNull()
		tile.label = item?.status ?: getString(R.string.app_name)
		tile.state = if (item == null) Tile.STATE_INACTIVE else Tile.STATE_ACTIVE
		if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) tile.subtitle = subtitle(item, now)
		tile.updateTile()
	}

	@SuppressLint("StartActivityAndCollapseDeprecated")
	override fun onClick() {
		if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.UPSIDE_DOWN_CAKE) {
			startActivityAndCollapse(ProofWidget.openApp(this))
		} else {
			@Suppress("DEPRECATION")
			startActivityAndCollapse(Intent(this, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
		}
	}

	companion object {
		fun subtitle(item: TileItem?, now: Long): String {
			val until = item?.countdownTo
			return when {
				item == null -> "Nothing proofing"
				until != null -> "${item.name} · ${Formatting.hours((until - now).toDouble() / HOUR_MILLIS)}"
				else -> item.name
			}
		}
	}
}
