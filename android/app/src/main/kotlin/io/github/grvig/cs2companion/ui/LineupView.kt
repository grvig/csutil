package io.github.grvig.cs2companion.ui

import android.content.res.AssetManager
import android.graphics.BitmapFactory
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.size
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
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import io.github.grvig.cs2companion.lineups.Lineup
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/** Where to stand, where to aim and how to throw, side by side or stacked. */
@Composable
fun LineupView(lineup: Lineup, modifier: Modifier = Modifier) {
    var zoomed by remember(lineup) { mutableStateOf<String?>(null) }
    BoxWithConstraints(modifier) {
        if (maxWidth > maxHeight) {
            Row(Modifier.fillMaxSize(), Arrangement.spacedBy(12.dp)) {
                Photo("Aim", lineup.images.aim, Modifier.weight(3f)) { zoomed = it }
                Column(Modifier.weight(2f).fillMaxHeight(), Arrangement.spacedBy(8.dp)) {
                    ThrowText(lineup)
                    Photo("Stand", lineup.images.stand, Modifier.weight(1f)) { zoomed = it }
                }
            }
        } else {
            Column(Modifier.fillMaxSize(), Arrangement.spacedBy(8.dp)) {
                ThrowText(lineup)
                Photo("Aim", lineup.images.aim, Modifier.weight(1f)) { zoomed = it }
                Photo("Stand", lineup.images.stand, Modifier.weight(1f)) { zoomed = it }
            }
        }
    }
    zoomed?.let { path -> ZoomedImage(path, onClose = { zoomed = null }) }
}

@Composable
private fun ThrowText(lineup: Lineup) {
    Column(Modifier.fillMaxWidth()) {
        if (!lineup.verified) {
            Text("Not verified", color = TerroristSand, style = MaterialTheme.typography.labelLarge)
        }
        Row(
            horizontalArrangement = Arrangement.spacedBy(12.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text(
                throwLabel(lineup.throwType),
                Modifier.weight(1f, fill = false),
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
    Column(modifier) {
        Text(
            label,
            color = InkQuiet,
            style = MaterialTheme.typography.bodyMedium,
            overflow = TextOverflow.Ellipsis,
        )
        val image = rememberPicture(path) ?: return@Column
        Image(
            image,
            contentDescription = label,
            modifier = Modifier.fillMaxSize().clickable { onClick(path) },
            alignment = Alignment.TopStart,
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
