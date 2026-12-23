package io.github.grvig.cs2companion.ui

import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.gestures.detectTransformGestures
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties

private const val MAX_ZOOM = 6f

/**
 * Fills the screen with one picture, starting on its middle when [startZoom] is above 1.
 * Pinch and drag to look around, tap to close.
 */
@Composable
fun ZoomedImage(path: String, startZoom: Float, onClose: () -> Unit) {
    var zoom by remember { mutableFloatStateOf(startZoom) }
    var shift by remember { mutableStateOf(Offset.Zero) }
    Dialog(onClose, DialogProperties(usePlatformDefaultWidth = false)) {
        Box(
            Modifier
                .fillMaxSize()
                .background(Background)
                .pointerInput(Unit) { detectTapGestures { onClose() } }
                .pointerInput(Unit) {
                    detectTransformGestures { _, pan, change, _ ->
                        zoom = (zoom * change).coerceIn(1f, MAX_ZOOM)
                        val limitX = size.width * (zoom - 1) / 2
                        val limitY = size.height * (zoom - 1) / 2
                        shift = Offset(
                            (shift.x + pan.x).coerceIn(-limitX, limitX),
                            (shift.y + pan.y).coerceIn(-limitY, limitY),
                        )
                    }
                },
        ) {
            val image = rememberPicture(path) ?: return@Box
            Image(
                image,
                contentDescription = null,
                modifier = Modifier.fillMaxSize().graphicsLayer {
                    scaleX = zoom
                    scaleY = zoom
                    translationX = shift.x
                    translationY = shift.y
                },
            )
        }
    }
}
