package io.github.grvig.cs2companion.ui

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.selection.toggleable
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin

private const val POINTS = 5

/** A filled star for a favourite and an outlined one for the rest. */
@Composable
fun Star(filled: Boolean, modifier: Modifier = Modifier) {
    Canvas(modifier.size(28.dp)) {
        val outer = size.minDimension / 2
        val star = Path()
        for (corner in 0 until POINTS * 2) {
            var radius = outer
            if (corner % 2 == 1) {
                radius = outer * 0.45f
            }
            val angle = PI * corner / POINTS - PI / 2
            val x = center.x + radius * cos(angle).toFloat()
            val y = center.y + radius * sin(angle).toFloat()
            if (corner == 0) {
                star.moveTo(x, y)
            } else {
                star.lineTo(x, y)
            }
        }
        star.close()
        if (filled) {
            drawPath(star, TerroristSand)
        } else {
            drawPath(star, InkQuiet, style = Stroke(2.dp.toPx(), join = StrokeJoin.Round))
        }
    }
}

@Composable
fun FavouriteButton(chosen: Boolean, onChange: (Boolean) -> Unit) {
    Box(
        Modifier
            .size(56.dp)
            .toggleable(chosen, role = Role.Checkbox, onValueChange = onChange)
            .semantics { contentDescription = "Favourite" },
        contentAlignment = Alignment.Center,
    ) {
        Star(chosen)
    }
}
