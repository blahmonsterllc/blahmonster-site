package com.blahmonster.prooflab.ui.screens

import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectVerticalDragGestures
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.geometry.RoundRect
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.clipPath
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.blahmonster.prooflab.AppViewModel
import com.blahmonster.prooflab.core.Feeding
import com.blahmonster.prooflab.core.Formatting
import com.blahmonster.prooflab.core.HOUR_MILLIS
import com.blahmonster.prooflab.core.JarMarks
import com.blahmonster.prooflab.core.Starter
import com.blahmonster.prooflab.core.StarterAssessment
import com.blahmonster.prooflab.core.StarterPhase
import com.blahmonster.prooflab.core.StarterPhoto
import com.blahmonster.prooflab.ui.BadgePill
import com.blahmonster.prooflab.ui.BlockButton
import com.blahmonster.prooflab.ui.Clock
import com.blahmonster.prooflab.ui.EmptyState
import com.blahmonster.prooflab.ui.FieldLabel
import com.blahmonster.prooflab.ui.Hairline
import com.blahmonster.prooflab.ui.LocalPalette
import com.blahmonster.prooflab.ui.NumberField
import com.blahmonster.prooflab.ui.Panel
import com.blahmonster.prooflab.ui.ProofType
import com.blahmonster.prooflab.ui.SmallButton
import com.blahmonster.prooflab.ui.StatTile
import java.util.UUID
import kotlin.math.abs
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

@Composable
fun StartersScreen(model: AppViewModel, onOpen: (String) -> Unit) {
	val starters by model.starters.collectAsStateWithLifecycle()
	val now = rememberTicker()
	var name by rememberSaveable { mutableStateOf("") }

	LazyColumn(contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
		if (starters.isEmpty()) {
			item {
				EmptyState(
					title = "No starter yet",
					message = "Put a rubber band or a marker line at the top of your starter when you feed it. " +
						"A photo later shows how far past it has climbed, and when it will be ready.",
				)
			}
		}
		items(starters, key = { it.id }) { StarterCard(it, now) { onOpen(it.id) } }
		item {
			Panel(title = if (starters.isEmpty()) "Add yours" else "Add another") {
				OutlinedTextField(
					value = name,
					onValueChange = { name = it },
					modifier = Modifier.fillMaxWidth(),
					textStyle = ProofType.body,
					label = { Text("Name", style = ProofType.label) },
					singleLine = true,
				)
				BlockButton("Add starter", LocalPalette.current.hot) {
					onOpen(model.addStarter(name))
					name = ""
				}
			}
		}
	}
}

@Composable
private fun StarterCard(starter: Starter, now: Long, onClick: () -> Unit) {
	val palette = LocalPalette.current
	val state = starter.assess(now)
	Panel(modifier = Modifier.clickable(onClick = onClick)) {
		Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(16.dp)) {
			JarGauge(state, starter.readyRatio, Modifier.width(44.dp).height(66.dp))
			Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
				Text(starter.name, style = ProofType.title, color = palette.ink)
				Text(state?.phase?.label ?: "Not fed yet", style = ProofType.strong, color = state?.phase.color())
				Text(timing(state, now), style = ProofType.small, color = palette.inkMute)
			}
			if (starter.needsLook(now)) BadgePill("Check")
		}
	}
}

@Composable
private fun StarterPhase?.color(): Color {
	val palette = LocalPalette.current
	return when (this) {
		StarterPhase.READY -> palette.go
		StarterPhase.NEEDS_PHOTO, StarterPhase.SLUGGISH -> palette.hot
		else -> palette.inkSoft
	}
}

private fun timing(state: StarterAssessment?, now: Long): String = when {
	state == null -> "Feed it to start the clock"
	state.phase == StarterPhase.READY || state.phase == StarterPhase.PAST_PEAK -> "Got there ${Clock.dayAndTime(state.readyAt)}"
	state.readyAt > now -> "Ready ${Clock.dayAndTime(state.readyAt)}, in ${Formatting.hours((state.readyAt - now).toDouble() / HOUR_MILLIS)}"
	else -> "Was due ${Clock.dayAndTime(state.readyAt)}"
}

/** A small jar filled to the last measured height, with the band and the ready line marked. */
@Composable
private fun JarGauge(state: StarterAssessment?, readyRatio: Double, modifier: Modifier) {
	val palette = LocalPalette.current
	val ratio = state?.riseRatio ?: 1.0
	// Leaves room above the ready line for a starter that goes past it.
	val full = maxOf(readyRatio * 1.25, ratio * 1.1)
	Canvas(modifier.semantics { contentDescription = "Starter at ${Formatting.rounded(ratio, 1)} times its fed height" }) {
		val line = 2.dp.toPx()
		val jar = Path().apply {
			addRoundRect(RoundRect(Rect(line, line, size.width - line, size.height - line), CornerRadius(8.dp.toPx())))
		}
		fun y(height: Double) = (size.height * (1 - height / full)).toFloat()
		clipPath(jar) {
			if (state != null) drawRect(Color(0xFFE3CFA4), Offset(0f, y(ratio)), Size(size.width, size.height - y(ratio)))
			drawLine(palette.hot, Offset(0f, y(1.0)), Offset(size.width, y(1.0)), 4.dp.toPx())
			drawLine(palette.go, Offset(0f, y(readyRatio)), Offset(size.width, y(readyRatio)), 1.5.dp.toPx())
		}
		drawPath(jar, palette.ink, style = Stroke(line))
	}
}

@Composable
fun StarterScreen(model: AppViewModel, starterId: String, onOpenPhoto: (String) -> Unit, onGone: () -> Unit) {
	val palette = LocalPalette.current
	val starters by model.starters.collectAsStateWithLifecycle()
	val starter = starters.firstOrNull { it.id == starterId }
	val now = rememberTicker()
	var problem by remember { mutableStateOf<String?>(null) }
	var working by remember { mutableStateOf(false) }

	if (starter == null) {
		EmptyState("Gone", "This starter has been deleted.")
		return
	}

	fun bringIn(uri: Uri) {
		working = true
		problem = null
		model.addPhoto(starter.id, uri) { id ->
			working = false
			if (id != null) onOpenPhoto(id) else problem = "That photo wouldn't open. Try another."
		}
	}

	// Kept across the trip to the camera, which can push this app out of memory.
	var capture by rememberSaveable { mutableStateOf<String?>(null) }
	val camera = rememberLauncherForActivityResult(ActivityResultContracts.TakePicture()) { taken ->
		capture?.takeIf { taken }?.let { bringIn(Uri.parse(it)) }
	}
	val gallery = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { it?.let(::bringIn) }

	val feeding = starter.current
	val state = starter.assess(now)

	LazyColumn(contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
		if (feeding != null && state != null) {
			item {
				Panel(title = starter.name, trailing = "Fed ${Clock.dayAndTime(feeding.fedAt)}") {
					Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(20.dp)) {
						JarGauge(state, starter.readyRatio, Modifier.width(84.dp).height(130.dp))
						Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
							Text(state.phase.label, style = ProofType.title, color = state.phase.color())
							Text(state.advice, style = ProofType.body, color = palette.inkSoft)
						}
					}
					Hairline()
					Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
						StatTile(
							"Risen", state.riseRatio?.let { "${Formatting.rounded(it, 1)}×" } ?: "No photo",
							"ready at ${Formatting.rounded(starter.readyRatio, 1)}×",
						)
						StatTile(
							if (state.readyAt <= now) "Was ready" else "Ready about", Clock.dayAndTime(state.readyAt),
							if (state.fromPhoto) "going by your photos" else "typical for this feed",
						)
					}
				}
			}

			item {
				Panel(title = "Photo check") {
					Text(
						"Fill the frame with the jar and hold the phone level with the band.",
						style = ProofType.small, color = palette.inkMute,
					)
					BlockButton(if (working) "Reading photo" else "Take a photo", palette.hot) {
						if (!working) model.photos.newCapture().let { capture = it.toString(); camera.launch(it) }
					}
					BlockButton("Choose from gallery", palette.ink, filled = false) {
						if (!working) gallery.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly))
					}
					problem?.let { Text(it, style = ProofType.small, color = palette.hot) }
					if (feeding.photos.isNotEmpty()) {
						Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
							feeding.photos.sortedByDescending { it.takenAt }.forEach { photo ->
								Thumbnail(model, photo, feeding.fedAt) { onOpenPhoto(photo.id) }
							}
						}
					}
				}
			}
		}

		item { FeedPanel(starter, feeding) { model.feed(starter.id, it) } }

		item {
			Panel(title = "When is it ready?") {
				Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
					listOf(1.75 to "1.75×", 2.0 to "Doubled", 2.5 to "2.5×", 3.0 to "Tripled").forEach { (ratio, label) ->
						SmallButton(label, if (starter.readyRatio == ratio) palette.hot else palette.inkMute) {
							model.setReadyRatio(starter.id, ratio)
						}
					}
				}
				if (starter.feedings.size > 1 && starter.pace != 1.0) {
					val percent = (abs(starter.pace - 1) * 100).toInt()
					Text(
						"Yours runs about $percent % ${if (starter.pace > 1) "slower" else "faster"} than typical, going by past photos.",
						style = ProofType.small, color = palette.inkMute,
					)
				}
			}
		}

		item {
			BlockButton("Delete starter", palette.hot, filled = false) {
				model.deleteStarter(starter)
				onGone()
			}
		}
	}
}

@Composable
private fun FeedPanel(starter: Starter, last: Feeding?, onFeed: (Feeding) -> Unit) {
	val palette = LocalPalette.current
	val usual = last ?: Feeding("", 0)
	var seed by remember(starter.id) { mutableStateOf(usual.starterGrams) }
	var flour by remember(starter.id) { mutableStateOf(usual.flourGrams) }
	var water by remember(starter.id) { mutableStateOf(usual.waterGrams) }
	var warmth by remember(starter.id) { mutableStateOf(usual.temperatureC) }
	val planned = Feeding("", 0, seed, flour, water, warmth)

	Panel(title = if (last == null) "First feed" else "Feed it again") {
		NumberField("Starter", seed, { seed = it }, "g", 1.0..2000.0, 0)
		NumberField("Flour", flour, { flour = it }, "g", 1.0..5000.0, 0)
		NumberField("Water", water, { water = it }, "g", 0.0..5000.0, 0)
		NumberField("Room", warmth, { warmth = it }, "°C", 5.0..38.0, 1)
		Text(
			"Should take about ${Formatting.hours(planned.typicalHours * starter.pace)}. Move the band to the new level once it's stirred in.",
			style = ProofType.small, color = palette.inkMute,
		)
		BlockButton("Fed just now", if (last == null) palette.hot else palette.ink, filled = last == null) {
			onFeed(planned.copy(id = UUID.randomUUID().toString(), fedAt = System.currentTimeMillis()))
		}
	}
}

@Composable
private fun rememberPhoto(model: AppViewModel, photo: StarterPhoto, sample: Int): ImageBitmap? {
	val image by produceState<ImageBitmap?>(null, photo.fileName) {
		value = withContext(Dispatchers.IO) { model.photos.load(photo.fileName, sample)?.asImageBitmap() }
	}
	return image
}

@Composable
private fun Thumbnail(model: AppViewModel, photo: StarterPhoto, fedAt: Long, onClick: () -> Unit) {
	val palette = LocalPalette.current
	Column(Modifier.clickable(onClick = onClick), verticalArrangement = Arrangement.spacedBy(3.dp)) {
		Box(Modifier.size(78.dp, 104.dp).background(palette.hairline)) {
			rememberPhoto(model, photo, 4)?.let {
				Image(it, contentDescription = null, Modifier.fillMaxSize(), contentScale = ContentScale.Crop)
			}
		}
		Text(photo.marks?.riseRatio?.let { "${Formatting.rounded(it, 1)}×" } ?: "Set lines", style = ProofType.strong, color = palette.ink)
		Text("+${Formatting.hours((photo.takenAt - fedAt).toDouble() / HOUR_MILLIS)}", style = ProofType.small, color = palette.inkMute)
	}
}

private enum class Line(val label: String) { LEVEL("Top of starter"), BAND("Band"), BOTTOM("Bottom of jar") }

/** The photo with its three lines. They start where the app found them, and drag from anywhere near. */
@Composable
fun JarPhotoScreen(model: AppViewModel, starterId: String, photoId: String, onDone: () -> Unit) {
	val palette = LocalPalette.current
	val starters by model.starters.collectAsStateWithLifecycle()
	val starter = starters.firstOrNull { it.id == starterId }
	val feeding = starter?.feedings?.firstOrNull { f -> f.photos.any { it.id == photoId } }
	val photo = feeding?.photos?.firstOrNull { it.id == photoId }
	if (starter == null || feeding == null || photo == null) {
		EmptyState("Gone", "This photo has been deleted.")
		return
	}

	val found = remember(photoId) { photo.marks != null }
	var marks by remember(photoId) {
		// With nothing found, the last photo's lines are the best guess: same jar, same shelf.
		val previous = feeding.photos.filter { it.id != photoId }.maxByOrNull { it.takenAt }?.marks
		mutableStateOf(photo.marks ?: previous ?: JarMarks(0.45, 0.6, 0.85))
	}
	val image = rememberPhoto(model, photo, 1)
	val ratio = marks.riseRatio

	LazyColumn(contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
		item {
			Text(
				if (found) "Drag any line that isn't quite right." else "Couldn't pick out the band. Drag the three lines into place.",
				style = ProofType.body, color = palette.ink,
			)
		}
		item {
			val shape = image?.let { it.width.toFloat() / it.height } ?: 0.75f
			// Short enough that the rise stays on screen while dragging.
			Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.Center) {
			Box(Modifier.heightIn(max = 480.dp).aspectRatio(shape, matchHeightConstraintsFirst = shape < 0.7f).background(palette.hairline).border(1.dp, palette.hairline)) {
				if (image != null) Image(image, "Jar photo", Modifier.fillMaxSize(), contentScale = ContentScale.FillBounds)
				JarLines(marks) { marks = it }
			}
			}
		}
		item {
			Panel(title = "Rise") {
				Text(ratio?.let { "${Formatting.rounded(it, 2)}×" } ?: "Check the lines", style = ProofType.clock, color = palette.ink)
				Text(
					when {
						ratio == null -> "The bottom line needs to sit below the band."
						ratio >= starter.readyRatio -> "Past your ready line of ${Formatting.rounded(starter.readyRatio, 2)}×."
						else -> "You use it at ${Formatting.rounded(starter.readyRatio, 2)}×."
					},
					style = ProofType.small, color = palette.inkMute,
				)
			}
		}
		if (ratio != null) {
			item {
				BlockButton("Save", palette.hot) {
					model.setMarks(starter.id, photo.id, marks)
					onDone()
				}
			}
		}
		item {
			BlockButton("Delete photo", palette.inkMute, filled = false) {
				model.deletePhoto(starter.id, photo)
				onDone()
			}
		}
	}
}

@Composable
private fun JarLines(marks: JarMarks, onChange: (JarMarks) -> Unit) {
	val palette = LocalPalette.current
	val latest by rememberUpdatedState(marks)
	val change by rememberUpdatedState(onChange)
	fun at(line: Line) = when (line) {
		Line.LEVEL -> latest.levelY
		Line.BAND -> latest.bandY
		Line.BOTTOM -> latest.bottomY
	}

	Box(
		Modifier.fillMaxSize().pointerInput(Unit) {
			var held: Line? = null
			detectVerticalDragGestures(
				onDragStart = { start ->
					val y = start.y / size.height
					// Just after feeding the top and band lines coincide; the top is the one that moves.
					held = Line.entries.minByOrNull { abs(at(it) - y) + if (it == Line.BAND) 0.004 else 0.0 }
				},
				onDragEnd = { held = null },
				onDragCancel = { held = null },
			) { input, amount ->
				input.consume()
				val step = amount.toDouble() / size.height
				change(
					when (held) {
						Line.LEVEL -> latest.copy(levelY = (latest.levelY + step).coerceIn(0.0, 1.0))
						Line.BAND -> latest.copy(bandY = (latest.bandY + step).coerceIn(0.0, 1.0))
						Line.BOTTOM -> latest.copy(bottomY = (latest.bottomY + step).coerceIn(0.0, 1.0))
						null -> latest
					},
				)
			}
		},
	) {
		val colors = mapOf(Line.LEVEL to palette.go, Line.BAND to palette.hot, Line.BOTTOM to palette.cold)
		Canvas(Modifier.fillMaxSize()) {
			colors.forEach { (line, color) ->
				val y = (at(line) * size.height).toFloat()
				drawLine(Color.Black.copy(alpha = 0.45f), Offset(0f, y), Offset(size.width, y), 5.dp.toPx())
				drawLine(color, Offset(0f, y), Offset(size.width, y), 2.5.dp.toPx())
			}
		}
		androidx.compose.ui.layout.Layout(
			content = {
				colors.forEach { (line, color) ->
					Box(Modifier.background(color).padding(horizontal = 7.dp, vertical = 3.dp)) {
						Text(line.label, style = ProofType.label, color = Color.White)
					}
				}
			},
			modifier = Modifier.fillMaxSize(),
		) { tags, space ->
			val placed = tags.map { it.measure(androidx.compose.ui.unit.Constraints()) }
			layout(space.maxWidth, space.maxHeight) {
				// One tag left, one right, one in the middle, so they stay readable when lines meet.
				placed.forEachIndexed { i, tag ->
					val x = listOf(0, space.maxWidth - tag.width, (space.maxWidth - tag.width) / 2)[i]
					val y = (at(Line.entries[i]) * space.maxHeight).toInt()
					tag.place(x, (y - tag.height).coerceAtLeast(0))
				}
			}
		}
	}
}
