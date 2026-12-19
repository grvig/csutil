package io.github.grvig.cs2companion.ui

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.size
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathOperation
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.rotate
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import io.github.grvig.cs2companion.lineups.Spawn
import kotlin.math.abs
import kotlin.math.max

/**
 * Draws the spawns where they are on the map, north up like the overview map. The
 * pointed edge of each marker shows which way that spawn faces. Spawns in [empty] have
 * no lineup yet and are dimmed.
 */
@Composable
fun SpawnPicture(
    spawns: List<Spawn>,
    empty: Set<Int>,
    onPick: (Int) -> Unit,
    modifier: Modifier = Modifier,
) {
    val spacing = remember(spawns) { closestSpacing(spawns) }
    BoxWithConstraints(modifier) {
        val left = spawns.minOf { it.x }
        val top = spawns.maxOf { it.y }
        val mapWidth = spawns.maxOf { it.x } - left + spacing
        val mapHeight = top - spawns.minOf { it.y } + spacing
        val scale = minOf(maxWidth / mapWidth, maxHeight / mapHeight, 2.dp)
        val target = scale * spacing
        val startX = (maxWidth - scale * mapWidth) / 2
        val startY = (maxHeight - scale * mapHeight) / 2
        for (spawn in spawns) {
            SpawnMarker(
                spawn,
                onPick,
                Modifier
                    .offset(startX + scale * (spawn.x - left), startY + scale * (top - spawn.y))
                    .size(target)
                    .graphicsLayer { alpha = markerAlpha(spawn.number in empty) },
            )
        }
    }
}

private fun markerAlpha(empty: Boolean): Float {
    if (empty) {
        return 0.45f
    }
    return 1f
}

/** The largest square tap target that fits around every spawn without overlapping. */
fun closestSpacing(spawns: List<Spawn>): Float {
    var closest = Float.MAX_VALUE
    for ((index, spawn) in spawns.withIndex()) {
        for (other in spawns.drop(index + 1)) {
            closest = minOf(closest, max(abs(spawn.x - other.x), abs(spawn.y - other.y)))
        }
    }
    return closest
}

@Composable
private fun SpawnMarker(spawn: Spawn, onPick: (Int) -> Unit, modifier: Modifier) {
    // Spawns the game files rank lower are only outlined.
    val main = spawn.priority == 0
    var numberColor = Ink
    if (main) {
        numberColor = Background
    }
    Box(
        modifier
            .clickable(
                interactionSource = remember { MutableInteractionSource() },
                indication = null,
                role = Role.Button,
                onClick = { onPick(spawn.number) },
            )
            .semantics { contentDescription = "Spawn ${spawn.number}" },
        contentAlignment = Alignment.Center,
    ) {
        Canvas(Modifier.matchParentSize()) { drawMarker(spawn.yaw, filled = main) }
        Text(
            spawn.number.toString(),
            color = numberColor,
            style = MaterialTheme.typography.headlineMedium,
        )
    }
}

private fun DrawScope.drawMarker(yaw: Float, filled: Boolean) {
    val radius = size.minDimension * 0.38f
    val marker = Path().apply {
        addOval(Rect(center, radius))
    }
    val pointer = Path().apply {
        moveTo(center.x + radius * 0.8f, center.y - radius * 0.6f)
        lineTo(center.x + radius * 1.35f, center.y)
        lineTo(center.x + radius * 0.8f, center.y + radius * 0.6f)
        close()
    }
    // Game angles turn left from east. The screen turns right.
    rotate(-yaw) {
        val shape = Path.combine(PathOperation.Union, marker, pointer)
        if (filled) {
            drawPath(shape, TerroristSand)
        } else {
            drawPath(shape, InkQuiet, style = Stroke(2.dp.toPx()))
        }
    }
}
