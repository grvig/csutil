package io.github.grvig.cs2companion.ui

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.size
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp

/** One simple shape per grenade: cloud, burst, flame, or a round body with a lever. */
@Composable
fun GrenadeIcon(grenade: String, modifier: Modifier = Modifier) {
    Canvas(modifier.size(28.dp).semantics { contentDescription = grenadeLabel(grenade) }) {
        when (grenade) {
            "smoke" -> drawCloud()
            "flash" -> drawBurst()
            "molotov" -> drawFlame()
            "he" -> drawBody(filled = true)
            else -> drawBody(filled = false)
        }
    }
}

private fun DrawScope.at(x: Float, y: Float): Offset = Offset(size.width * x, size.height * y)

private fun DrawScope.drawCloud() {
    drawCircle(Ink, size.width * 0.22f, at(0.28f, 0.58f))
    drawCircle(Ink, size.width * 0.28f, at(0.5f, 0.42f))
    drawCircle(Ink, size.width * 0.2f, at(0.74f, 0.58f))
    drawRect(Ink, at(0.28f, 0.5f), Size(size.width * 0.46f, size.height * 0.28f))
}

private fun DrawScope.drawBurst() {
    val line = 2.5.dp.toPx()
    drawCircle(Ink, size.width * 0.17f, center)
    for ((x, y) in listOf(0f to 1f, 1f to 0f, 0.7f to 0.7f, 0.7f to -0.7f)) {
        for (direction in listOf(-1, 1)) {
            val ray = Offset(x * direction, y * direction) * size.width
            drawLine(Ink, center + ray * 0.28f, center + ray * 0.46f, line, StrokeCap.Round)
        }
    }
}

private fun DrawScope.drawFlame() {
    val flame = Path().apply {
        moveTo(size.width * 0.55f, size.height * 0.04f)
        cubicTo(
            size.width * 0.6f, size.height * 0.35f,
            size.width * 0.88f, size.height * 0.42f,
            size.width * 0.82f, size.height * 0.7f,
        )
        cubicTo(
            size.width * 0.76f, size.height,
            size.width * 0.24f, size.height,
            size.width * 0.18f, size.height * 0.68f,
        )
        cubicTo(
            size.width * 0.14f, size.height * 0.45f,
            size.width * 0.48f, size.height * 0.4f,
            size.width * 0.55f, size.height * 0.04f,
        )
        close()
    }
    drawPath(flame, TerroristSand)
}

private fun DrawScope.drawBody(filled: Boolean) {
    val line = Stroke(2.5.dp.toPx())
    if (filled) {
        drawCircle(Ink, size.width * 0.32f, at(0.46f, 0.62f))
    } else {
        drawCircle(Ink, size.width * 0.3f, at(0.46f, 0.62f), style = line)
    }
    drawRoundRect(
        Ink,
        at(0.36f, 0.08f),
        Size(size.width * 0.2f, size.height * 0.2f),
        CornerRadius(line.width),
    )
    drawLine(Ink, at(0.56f, 0.14f), at(0.86f, 0.5f), line.width, StrokeCap.Round)
}
