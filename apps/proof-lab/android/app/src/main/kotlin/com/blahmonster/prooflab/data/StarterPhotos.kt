package com.blahmonster.prooflab.data

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Matrix
import android.media.ExifInterface
import android.net.Uri
import androidx.core.content.FileProvider
import com.blahmonster.prooflab.core.JarRaster
import java.io.File
import java.util.UUID

/** Jar photos: a smaller, upright copy of each, kept with the app's own files. */
class StarterPhotos(private val context: Context) {
	private val folder = File(context.filesDir, "starter").apply { mkdirs() }

	fun file(name: String) = File(folder, name)

	/** Somewhere for the camera app to write. Emptied again by [import]. */
	fun newCapture(): Uri {
		val file = File(context.cacheDir, "capture").apply { mkdirs() }.resolve("jar.jpg")
		file.delete()
		return FileProvider.getUriForFile(context, "${context.packageName}.files", file)
	}

	/** Copies a photo in. Returns its file name, or null if it can't be read as a picture. */
	fun import(uri: Uri): String? = runCatching {
		val resolver = context.contentResolver
		val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
		resolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it, null, bounds) }
		val longest = maxOf(bounds.outWidth, bounds.outHeight)
		if (longest <= 0) return null

		var sample = 1
		while (longest / (sample * 2) >= MAX_SIDE) sample *= 2
		val decoded = resolver.openInputStream(uri)?.use {
			BitmapFactory.decodeStream(it, null, BitmapFactory.Options().apply { inSampleSize = sample })
		} ?: return null

		// Cameras store the picture sideways with a note saying how to turn it.
		val turn = resolver.openInputStream(uri)?.use {
			when (ExifInterface(it).getAttributeInt(ExifInterface.TAG_ORIENTATION, ExifInterface.ORIENTATION_NORMAL)) {
				ExifInterface.ORIENTATION_ROTATE_90 -> 90f
				ExifInterface.ORIENTATION_ROTATE_180 -> 180f
				ExifInterface.ORIENTATION_ROTATE_270 -> 270f
				else -> 0f
			}
		} ?: 0f
		val scale = minOf(1f, MAX_SIDE.toFloat() / maxOf(decoded.width, decoded.height))
		val matrix = Matrix().apply { postScale(scale, scale); postRotate(turn) }
		val upright = Bitmap.createBitmap(decoded, 0, 0, decoded.width, decoded.height, matrix, true)

		val name = "${UUID.randomUUID()}.jpg"
		file(name).outputStream().use { upright.compress(Bitmap.CompressFormat.JPEG, 88, it) }
		name
	}.getOrNull()

	fun load(name: String, sample: Int = 1): Bitmap? =
		BitmapFactory.decodeFile(file(name).path, BitmapFactory.Options().apply { inSampleSize = sample })

	fun delete(name: String) {
		file(name).delete()
	}

	companion object {
		private const val MAX_SIDE = 1600

		/** Shrinks a photo to what the line finder works on. */
		fun raster(photo: Bitmap): JarRaster {
			val width = JarRaster.WIDTH
			val height = JarRaster.HEIGHT
			// Halve first, so thin lines are averaged in rather than skipped over.
			var small = photo
			while (small.width >= width * 2 && small.height >= height * 2) {
				small = Bitmap.createScaledBitmap(small, small.width / 2, small.height / 2, true)
			}
			small = Bitmap.createScaledBitmap(small, width, height, true)
			val pixels = IntArray(width * height)
			small.getPixels(pixels, 0, width, 0, 0, width, height)
			val rgb = ByteArray(pixels.size * 3)
			pixels.forEachIndexed { i, pixel ->
				rgb[i * 3] = (pixel shr 16).toByte()
				rgb[i * 3 + 1] = (pixel shr 8).toByte()
				rgb[i * 3 + 2] = pixel.toByte()
			}
			return JarRaster(width, height, rgb)
		}
	}
}
