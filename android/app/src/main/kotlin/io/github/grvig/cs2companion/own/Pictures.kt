package io.github.grvig.cs2companion.own

import android.content.ContentResolver
import android.graphics.Bitmap
import android.graphics.ImageDecoder
import android.net.Uri
import java.io.File
import java.io.IOException
import kotlin.math.max
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

private const val MAX_SIZE = 1920
private const val QUALITY = 85

/** Saves a smaller copy, so the lineup still works if the original is deleted. */
suspend fun copyPicture(resolver: ContentResolver, source: Uri, target: File) {
    withContext(Dispatchers.IO) {
        val decoder = ImageDecoder.createSource(resolver, source)
        val picture = ImageDecoder.decodeBitmap(decoder) { image, info, _ ->
            image.allocator = ImageDecoder.ALLOCATOR_SOFTWARE
            val largest = max(info.size.width, info.size.height)
            if (largest > MAX_SIZE) {
                val scale = MAX_SIZE.toDouble() / largest
                image.setTargetSize(
                    max(1, (info.size.width * scale).toInt()),
                    max(1, (info.size.height * scale).toInt()),
                )
            }
        }
        target.parentFile?.mkdirs()
        val saved = target.outputStream().use {
            picture.compress(Bitmap.CompressFormat.JPEG, QUALITY, it)
        }
        if (!saved) {
            throw IOException("Could not save $target")
        }
    }
}
