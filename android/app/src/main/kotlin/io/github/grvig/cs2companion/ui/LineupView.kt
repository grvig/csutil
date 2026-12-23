package io.github.grvig.cs2companion.ui

import android.content.res.AssetManager
import android.graphics.BitmapFactory
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.ScrollState
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.text.TextAutoSize
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import io.github.grvig.cs2companion.lineups.Lineup
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

// Low enough for both pictures to fit on a phone. A tap shows the whole picture.
private const val PHOTO_SHAPE = 16f / 9

// The crosshair is what matters in the aim picture, so it opens closer to it.
private const val AIM_ZOOM = 2.5f

/**
 * Where to aim, how to throw and where to stand, stacked or side by side. What does not
 * fit scrolls, so the pictures always get the full width. [extra] comes last.
 */
@Composable
fun LineupView(lineup: Lineup, modifier: Modifier = Modifier, extra: @Composable () -> Unit) {
    var zoomed by remember(lineup) { mutableStateOf<String?>(null) }
    val scroll = remember(lineup.id) { ScrollState(0) }
    val photo = Modifier.fillMaxWidth().aspectRatio(PHOTO_SHAPE)
    BoxWithConstraints(modifier) {
        if (maxWidth > maxHeight) {
            Row(Modifier.fillMaxSize(), Arrangement.spacedBy(12.dp)) {
                Photo("Aim", lineup.images.aim, Modifier.weight(3f).fillMaxHeight()) { zoomed = it }
                Column(Modifier.weight(2f).verticalScroll(scroll), Arrangement.spacedBy(8.dp)) {
                    ThrowText(lineup)
                    Photo("Stand", lineup.images.stand, photo) { zoomed = it }
                    extra()
                }
            }
        } else {
            Column(Modifier.fillMaxSize().verticalScroll(scroll), Arrangement.spacedBy(8.dp)) {
                Photo("Aim", lineup.images.aim, photo) { zoomed = it }
                ThrowText(lineup)
                Photo("Stand", lineup.images.stand, photo) { zoomed = it }
                extra()
            }
        }
    }
    zoomed?.let { path ->
        var startZoom = 1f
        if (path == lineup.images.aim) {
            startZoom = AIM_ZOOM
        }
        ZoomedImage(path, startZoom, onClose = { zoomed = null })
    }
}

@Composable
private fun ThrowText(lineup: Lineup) {
    Column(Modifier.fillMaxWidth()) {
        Row(
            horizontalArrangement = Arrangement.spacedBy(12.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text(
                throwLabel(lineup.throwType),
                Modifier.weight(1f, fill = false),
                maxLines = 1,
                autoSize = TextAutoSize.StepBased(minFontSize = 20.sp, maxFontSize = 40.sp),
                style = MaterialTheme.typography.displaySmall,
            )
            MouseIcon(lineup.click)
        }
        Text(lineup.instructions, style = MaterialTheme.typography.bodyLarge)
    }
}

/** A mouse with the buttons to hold filled in. */
@Composable
private fun MouseIcon(click: String) {
    Canvas(Modifier.size(26.dp, 36.dp)) {
        val line = Stroke(2.dp.toPx())
        val button = Size(size.width / 2, size.height * 0.42f)
        if (click != "right") {
            drawRect(TerroristSand, Offset.Zero, button)
        }
        if (click != "left") {
            drawRect(TerroristSand, Offset(button.width, 0f), button)
        }
        drawRoundRect(Ink, cornerRadius = CornerRadius(size.width * 0.2f), style = line)
        drawLine(Ink, Offset(0f, button.height), Offset(size.width, button.height), line.width)
        drawLine(Ink, Offset(button.width, 0f), Offset(button.width, button.height), line.width)
    }
}

@Composable
private fun Photo(label: String, path: String, modifier: Modifier, onClick: (String) -> Unit) {
    Box(modifier.clickable { onClick(path) }) {
        val image = rememberPicture(path)
        // Our own pictures always have the crosshair in the middle. Those added on the
        // phone can be cropped any way.
        val centred = !path.startsWith("/")
        var scale = ContentScale.Fit
        if (centred) {
            scale = ContentScale.Crop
        }
        if (image != null) {
            Image(image, label, Modifier.fillMaxSize(), contentScale = scale)
            if (centred && label == "Aim") {
                CrosshairRing(Modifier.align(Alignment.Center))
                CrosshairCloseUp(image, Modifier.align(Alignment.TopEnd))
            }
        }
        Text(
            label,
            Modifier.background(Background).padding(horizontal = 8.dp, vertical = 2.dp),
            style = MaterialTheme.typography.bodyMedium,
        )
    }
}

/** Leads the eye to the crosshair, which is only a few pixels wide in the picture. */
@Composable
private fun CrosshairRing(modifier: Modifier) {
    Canvas(modifier.size(28.dp)) {
        drawCircle(Background, style = Stroke(5.dp.toPx()))
        drawCircle(TerroristSand, style = Stroke(2.5.dp.toPx()))
    }
}

/** The middle of the picture, enlarged. */
@Composable
private fun CrosshairCloseUp(image: ImageBitmap, modifier: Modifier) {
    val side = image.width / 12
    val corner = IntOffset((image.width - side) / 2, (image.height - side) / 2)
    Canvas(modifier.size(96.dp).border(2.dp, Ink)) {
        drawImage(
            image,
            srcOffset = corner,
            srcSize = IntSize(side, side),
            dstSize = IntSize(size.width.toInt(), size.height.toInt()),
        )
    }
}

@Composable
fun rememberPicture(path: String): ImageBitmap? {
    val assets = LocalContext.current.assets
    val image by produceState<ImageBitmap?>(null, path) {
        value = withContext(Dispatchers.IO) { readImage(assets, path) }
    }
    return image
}

/** Our own pictures ship with the app. Those added on the phone have a full path. */
private fun readImage(assets: AssetManager, path: String): ImageBitmap? {
    if (path.startsWith("/")) {
        return BitmapFactory.decodeFile(path)?.asImageBitmap()
    }
    return assets.open(path).use { BitmapFactory.decodeStream(it) }?.asImageBitmap()
}
