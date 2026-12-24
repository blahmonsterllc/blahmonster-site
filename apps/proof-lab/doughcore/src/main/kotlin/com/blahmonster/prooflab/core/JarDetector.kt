package com.blahmonster.prooflab.core

import kotlin.math.abs
import kotlin.math.max
import kotlin.math.min
import kotlin.math.roundToInt
import kotlin.math.sqrt

/** A small upright RGB picture of the jar: three bytes a pixel, row by row from the top. */
class JarRaster(val width: Int, val height: Int, val rgb: ByteArray) {
	init {
		require(width > 0 && height > 0 && rgb.size == width * height * 3) { "raster size mismatch" }
	}

	companion object {
		/** What the apps shrink a photo to before detection. Bigger only adds noise. */
		const val WIDTH = 48
		const val HEIGHT = 240
	}
}

/** Where the detector thinks the lines are, as fractions of the picture height from the top. */
data class JarDetection(val levelY: Double, val bandY: Double, val bottomY: Double)

/**
 * Finds the rubber band (or marker line), the top of the starter and the bottom of the jar in a
 * photo of a jar standing upright in the middle of the frame.
 *
 * It starts from the band, because a thin line that differs from what is both above and below it
 * is the most distinctive thing in the picture. Whatever sits just under the band has to be
 * starter, since the band marks where the starter was when it was fed. That gives a colour to
 * follow up to the top of the starter and down to the bottom of the jar.
 *
 * It returns null rather than guess when no line stands out. The apps show the lines for the
 * baker to correct either way, so this only has to save dragging, never to be trusted blindly.
 */
object JarDetector {
	private const val MIN_LINE_CONTRAST = 14.0
	private const val MIN_STARTER_TOLERANCE = 9.0

	private class Rows(val l: DoubleArray, val b: DoubleArray, val r: DoubleArray) {
		val size get() = l.size

		fun mean(from: Int, to: Int): DoubleArray {
			val a = max(0, from)
			val z = min(size, max(to, a + 1))
			var sl = 0.0
			var sb = 0.0
			var sr = 0.0
			for (i in a until z) {
				sl += l[i]; sb += b[i]; sr += r[i]
			}
			val n = (z - a).toDouble()
			return doubleArrayOf(sl / n, sb / n, sr / n)
		}

		fun distance(row: Int, to: DoubleArray) = distance(doubleArrayOf(l[row], b[row], r[row]), to)
	}

	/** Colour counts for more than brightness, which glare and shadow change along the jar. */
	private fun distance(a: DoubleArray, b: DoubleArray): Double {
		val dl = 0.6 * (a[0] - b[0])
		val db = 1.4 * (a[1] - b[1])
		val dr = 1.4 * (a[2] - b[2])
		return sqrt(dl * dl + db * db + dr * dr)
	}

	/** One colour per row: the median of the middle of the picture, which ignores glare streaks. */
	private fun rows(raster: JarRaster): Rows {
		val from = (raster.width * 0.34).toInt()
		val to = max(from + 1, (raster.width * 0.66).toInt())
		val l = DoubleArray(raster.height)
		val b = DoubleArray(raster.height)
		val r = DoubleArray(raster.height)
		val channel = IntArray(to - from)
		val median = DoubleArray(3)
		for (y in 0 until raster.height) {
			for (c in 0..2) {
				for (x in from until to) {
					channel[x - from] = raster.rgb[(y * raster.width + x) * 3 + c].toInt() and 0xFF
				}
				channel.sort()
				median[c] = channel[channel.size / 2].toDouble()
			}
			val luma = 0.299 * median[0] + 0.587 * median[1] + 0.114 * median[2]
			l[y] = luma
			b[y] = 0.564 * (median[2] - luma)
			r[y] = 0.713 * (median[0] - luma)
		}
		return Rows(l, b, r)
	}

	/** The row's colour averaged with its neighbours, to take the edge off grain. */
	private fun Rows.smooth(row: Int, to: DoubleArray) = distance(mean(row - 1, row + 2), to)

	fun detect(raster: JarRaster): JarDetection? {
		val rows = rows(raster)
		val h = raster.height
		fun part(fraction: Double) = max(1, (h * fraction).roundToInt())

		// 1. The line. A window straddling an ordinary edge is a blend of the two sides and lies
		// between them, so score only how far off that path the colour is.
		val gap = part(0.012)
		val side = part(0.035)
		var best = 0.0
		var bandTop = -1
		var bandBottom = -1
		for (thickness in intArrayOf(part(0.008), part(0.015), part(0.025), part(0.04))) {
			for (top in part(0.12)..(part(0.92) - thickness)) {
				val line = rows.mean(top, top + thickness)
				val above = rows.mean(top - gap - side, top - gap)
				val below = rows.mean(top + thickness + gap, top + thickness + gap + side)
				val score = (distance(line, above) + distance(line, below) - distance(above, below)) / 2
				if (score > best) {
					best = score
					bandTop = top
					bandBottom = top + thickness
				}
			}
		}
		if (best < MIN_LINE_CONTRAST) return null

		// 2. What starter looks like in this light, taken from just under the line.
		val sampleFrom = bandBottom + gap
		val sampleTo = min(h, sampleFrom + part(0.05))
		if (sampleTo - sampleFrom < 2) return null
		val starter = rows.mean(sampleFrom, sampleTo)
		var spread = 0.0
		for (y in sampleFrom until sampleTo) spread += rows.distance(y, starter)
		spread /= (sampleTo - sampleFrom)

		// 3. Follow that colour each way, stepping over short interruptions such as big bubbles.
		val patience = part(0.02)
		fun follow(start: Int, step: Int): Int {
			// How different things get beyond the starter sets how strict to be about its edge.
			var furthest = 0.0
			var y = start
			while (y in 0 until h) {
				furthest = max(furthest, rows.smooth(y, starter))
				y += step
			}
			val tolerance = max(min(max(MIN_STARTER_TOLERANCE, spread * 4), furthest * 0.5), furthest * 0.35)
			var edge = start
			var misses = 0
			y = start
			while (y in 0 until h && misses <= patience) {
				if (rows.smooth(y, starter) <= tolerance) {
					edge = y + step
					misses = 0
				} else {
					misses += 1
				}
				y += step
			}
			return edge
		}

		val bandY = (bandTop + bandBottom) / 2.0
		val aboveBand = bandTop - gap - 1
		val top = follow(aboveBand, -1)
		// Nothing starter-coloured above the line means it hasn't risen past it yet.
		val level = if (abs(top - aboveBand) <= gap) bandY else top + 1.0
		val bottom = follow(sampleFrom, 1).toDouble()
		if (bottom - bandY < h * 0.05) return null

		return JarDetection(level / h, bandY / h, min(bottom / h, 1.0))
	}
}
