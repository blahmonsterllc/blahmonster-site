package com.blahmonster.prooflab

import android.app.AlarmManager
import android.app.Application
import android.net.Uri
import android.os.Looper
import android.view.View
import android.view.ViewGroup
import android.widget.FrameLayout
import android.widget.TextView
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.onRoot
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.lifecycle.ViewModelProvider
import androidx.test.core.app.ApplicationProvider
import com.blahmonster.prooflab.core.Batch
import com.blahmonster.prooflab.core.Feeding
import com.blahmonster.prooflab.core.HOUR_MILLIS
import com.blahmonster.prooflab.core.StarterPhase
import com.blahmonster.prooflab.core.StyleLibrary
import com.blahmonster.prooflab.core.Tiles
import com.blahmonster.prooflab.data.Stores
import com.blahmonster.prooflab.tiles.ProofTile
import com.blahmonster.prooflab.tiles.ProofWidget
import com.github.takahirom.roborazzi.captureRoboImage
import java.io.File
import kotlin.math.abs
import kotlin.test.assertEquals
import kotlin.test.assertNotNull
import kotlin.test.assertTrue
import org.junit.Rule
import org.junit.rules.ExternalResource
import org.junit.rules.RuleChain
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.Shadows.shadowOf
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode

@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [34], qualifiers = "w400dp-h860dp-xhdpi")
class AppTest {
	val compose = createAndroidComposeRule<MainActivity>()

	/** Each test starts from an empty app; the activity reads its files as it opens. */
	@get:Rule
	val rules: RuleChain = RuleChain.outerRule(object : ExternalResource() {
		override fun before() {
			val app = ApplicationProvider.getApplicationContext<Application>()
			// AndroidX keeps the first Application it sees for good, and each test has its own.
			ViewModelProvider.AndroidViewModelFactory::class.java.getDeclaredField("_instance").apply { isAccessible = true }.set(null, null)
			shadowOf(app).grantPermissions(android.Manifest.permission.POST_NOTIFICATIONS)
		}
	}).around(compose)

	private val app: Application = ApplicationProvider.getApplicationContext()
	private val model get() = ViewModelProvider(compose.activity)[AppViewModel::class.java]

	private fun waitFor(what: () -> Boolean) {
		val end = System.currentTimeMillis() + 20_000
		while (!what()) {
			check(System.currentTimeMillis() < end) { "timed out" }
			shadowOf(Looper.getMainLooper()).idle()
			Thread.sleep(20)
		}
	}

	private fun photo(name: String): Uri {
		val file = File(app.cacheDir, name)
		javaClass.getResourceAsStream("/$name")!!.use { input -> file.outputStream().use { input.copyTo(it) } }
		return Uri.fromFile(file)
	}

	private fun addPhoto(starter: String, name: String): String {
		var id: String? = null
		var done = false
		compose.runOnUiThread { model.addPhoto(starter, photo(name)) { id = it; done = true } }
		waitFor { done }
		return assertNotNull(id)
	}

	private fun fedStarter(hoursAgo: Double): String {
		lateinit var id: String
		compose.runOnUiThread {
			id = model.addStarter("Bubbles")
			model.feed(id, Feeding("f", System.currentTimeMillis() - (hoursAgo * HOUR_MILLIS).toLong(), 25.0, 50.0, 50.0, 23.0))
		}
		return id
	}

	private fun batch(name: String, style: String, hoursAgo: Double) = Batch(
		id = name, name = name, createdAt = 0,
		startAt = System.currentTimeMillis() - (hoursAgo * HOUR_MILLIS).toLong(),
		formula = StyleLibrary.style(style)!!.formula, plan = StyleLibrary.style(style)!!.plan,
	)

	private fun shot(name: String) {
		compose.waitForIdle()
		compose.onRoot().captureRoboImage("build/shots/$name.png")
	}

	@Test
	fun `a sideways camera photo is turned upright and its lines are found`() {
		val id = fedStarter(4.0)
		addPhoto(id, "jar_risen.jpg")
		val photo = model.starters.value.single().current!!.photos.single()
		val picture = model.photos.load(photo.fileName)!!
		assertTrue(picture.height > picture.width)
		val marks = assertNotNull(photo.marks)
		assertTrue(abs(marks.levelY - 0.40) < 0.03, "level ${marks.levelY}")
		assertTrue(abs(marks.bandY - 0.62) < 0.02, "band ${marks.bandY}")
		assertTrue(abs(marks.bottomY - 0.89) < 0.03, "bottom ${marks.bottomY}")
		assertEquals(photo, Stores(app).starters.load().single().current!!.photos.single())
	}

	@Test
	fun `something that isn't a picture is refused`() {
		val id = fedStarter(1.0)
		val junk = File(app.cacheDir, "junk.jpg").apply { writeText("nope") }
		var result: String? = "waiting"
		compose.runOnUiThread { model.addPhoto(id, Uri.fromFile(junk)) { result = it } }
		waitFor { result != "waiting" }
		assertEquals(null, result)
		assertTrue(model.starters.value.single().current!!.photos.isEmpty())
	}

	@Test
	fun `feeding a starter sets its alarms and the widget's next change`() {
		fedStarter(0.0)
		val alarms = shadowOf(app.getSystemService(AlarmManager::class.java)).scheduledAlarms
		// Getting close, ready, and the widget waking itself.
		assertEquals(3, alarms.size)
	}

	@Test
	fun `a file that won't read is kept, not overwritten`() {
		File(app.filesDir, "starters.json").writeText("broken")
		assertTrue(Stores(app).starters.load().isEmpty())
		assertEquals("broken", File(app.filesDir, "starters.unreadable.json").readText())
	}

	@Test
	fun `the starter screens`() {
		shot("01-starter-empty-home")
		compose.onNodeWithText("Starter").performClick()
		shot("02-starter-empty")
		val id = fedStarter(4.0)
		addPhoto(id, "jar_early.jpg")
		compose.onNodeWithText("Bubbles").performClick()
		shot("03-starter")
		compose.onNodeWithText("Feed it again".uppercase()).assertExists()
		compose.onNodeWithText("Set lines").assertDoesNotExist()
		compose.onNodeWithText("+4h", substring = true).performScrollTo().performClick()
		waitFor { runCatching { compose.onNodeWithText("Top of starter").assertExists() }.isSuccess }
		Thread.sleep(500)
		shot("04-photo-lines")
		assertEquals(StarterPhase.RISING, model.starters.value.single().assess(System.currentTimeMillis())!!.phase)
	}

	@Test
	fun `the proofing guidance re-times a stage to the real temperature`() {
		compose.runOnUiThread { model.add(batch("Friday dough", "country-loaf", 13.0)) }
		shot("05-proofing")
		compose.onNodeWithText("Friday dough").performClick()
		shot("06-guidance")
		val before = model.batch("Friday dough")!!.readyAt
		compose.onNodeWithText("−").performClick()
		compose.onNodeWithText("−").performClick()
		shot("07-guidance-cooler")
		assertTrue(model.batch("Friday dough")!!.readyAt > before)
	}

	@Test
	@Config(qualifiers = "+night")
	fun `the starter screen at night`() {
		val id = fedStarter(5.0)
		addPhoto(id, "jar_risen.jpg")
		compose.onNodeWithText("Starter").performClick()
		compose.onNodeWithText("Bubbles").performClick()
		shot("08-starter-night")
	}

	@Test
	fun `the widget shows what's running and what needs you`() {
		val now = System.currentTimeMillis()
		val one = Tiles.items(listOf(batch("Friday dough", "country-loaf", 13.0)), emptyList(), now)
		val many = Tiles.items(
			listOf(batch("Friday dough", "country-loaf", 13.0), batch("Slices", "new-york", 2.0)),
			listOf(com.blahmonster.prooflab.core.Starter("s", "Bubbles", 0, listOf(Feeding("f", now - HOUR_MILLIS)))), now,
		)
		for ((name, items) in mapOf("09-widget-one" to one, "10-widget-many" to many, "11-widget-empty" to emptyList())) {
			val tall = if (items.size > 1) 160 else 110
			val holder = FrameLayout(app)
			val view = ProofWidget.views(app, items, now, tall).apply(app, holder)
			holder.addView(view)
			val density = app.resources.displayMetrics.density
			val w = (320 * density).toInt()
			val h = (tall * density).toInt()
			holder.measure(View.MeasureSpec.makeMeasureSpec(w, View.MeasureSpec.EXACTLY), View.MeasureSpec.makeMeasureSpec(h, View.MeasureSpec.EXACTLY))
			holder.layout(0, 0, w, h)
			val picture = android.graphics.Bitmap.createBitmap(w, h, android.graphics.Bitmap.Config.ARGB_8888)
			holder.draw(android.graphics.Canvas(picture))
			File("build/shots").mkdirs()
			File("build/shots/$name.png").outputStream().use { picture.compress(android.graphics.Bitmap.CompressFormat.PNG, 100, it) }
			val said = texts(holder)
			items.forEach { assertTrue(it.status in said, "$name is missing ${it.status}") }
		}
		assertEquals(listOf("Slices", "Friday dough", "Bubbles"), many.map { it.name })
		assertTrue(ProofTile.subtitle(one.first(), now).startsWith("Friday dough · "))
	}

	private fun texts(view: View): List<String> = when (view) {
		is TextView -> if (view.isShown || view.visibility == View.VISIBLE) listOf(view.text.toString()) else emptyList()
		is ViewGroup -> (0 until view.childCount).flatMap { texts(view.getChildAt(it)) }
		else -> emptyList()
	}
}
