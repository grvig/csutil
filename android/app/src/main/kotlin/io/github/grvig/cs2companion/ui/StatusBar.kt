package io.github.grvig.cs2companion.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.CutCornerShape
import androidx.compose.foundation.shape.GenericShape
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import io.github.grvig.cs2companion.lineups.Board

private val DiamondShape = CutCornerShape(50)

private val ShieldShape = GenericShape { size, _ ->
    moveTo(0f, 0f)
    lineTo(size.width, 0f)
    lineTo(size.width, size.height * 0.55f)
    lineTo(size.width / 2, size.height)
    lineTo(0f, size.height * 0.55f)
    close()
}

/** T is a sand diamond and CT a blue shield, so the side is clear without colour. */
@Composable
fun SideBadge(side: String, modifier: Modifier = Modifier) {
    if (side == "CT") {
        Box(
            modifier.size(52.dp).background(CounterBlue, ShieldShape),
            contentAlignment = Alignment.TopCenter,
        ) {
            Text("CT", color = Background, style = MaterialTheme.typography.titleLarge)
        }
    } else {
        Box(
            modifier.size(52.dp).background(TerroristSand, DiamondShape),
            contentAlignment = Alignment.Center,
        ) {
            Text("T", color = Background, style = MaterialTheme.typography.titleLarge)
        }
    }
}

@Composable
fun StatusBar(
    side: String?,
    title: String,
    detail: String,
    otherBoards: List<Board>,
    onPickBoard: (Board) -> Unit,
    connection: String,
    connected: Boolean,
    onConnectionClick: () -> Unit,
) {
    Row(
        Modifier.fillMaxWidth().heightIn(min = 64.dp).padding(start = 16.dp, end = 8.dp),
        horizontalArrangement = Arrangement.spacedBy(12.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        if (side != null) {
            SideBadge(side)
        }
        BoardTitle(title, detail, otherBoards, onPickBoard, Modifier.weight(1f))
        Row(
            Modifier.heightIn(min = 48.dp).clickable(onClick = onConnectionClick).padding(8.dp),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text(connection, color = InkQuiet, style = MaterialTheme.typography.bodyMedium)
            ConnectionDot(connected)
        }
    }
}

/** Shows the map and phase. Tapping it lists the other maps and sides. */
@Composable
private fun BoardTitle(
    title: String,
    detail: String,
    otherBoards: List<Board>,
    onPickBoard: (Board) -> Unit,
    modifier: Modifier,
) {
    var open by remember { mutableStateOf(false) }
    Box(modifier) {
        Column(Modifier.clickable(enabled = otherBoards.isNotEmpty()) { open = true }) {
            Text(title, style = MaterialTheme.typography.titleLarge)
            Text(detail, color = InkQuiet, style = MaterialTheme.typography.bodyMedium)
        }
        DropdownMenu(expanded = open, onDismissRequest = { open = false }) {
            for (board in otherBoards) {
                DropdownMenuItem(
                    text = { Text("${board.map.name} ${board.side}") },
                    onClick = {
                        open = false
                        onPickBoard(board)
                    },
                )
            }
        }
    }
}

/** Filled when connected, hollow when not. */
@Composable
private fun ConnectionDot(connected: Boolean) {
    if (connected) {
        Box(Modifier.size(12.dp).background(Ink, CircleShape))
    } else {
        Box(Modifier.size(12.dp).border(2.dp, InkQuiet, CircleShape))
    }
}
