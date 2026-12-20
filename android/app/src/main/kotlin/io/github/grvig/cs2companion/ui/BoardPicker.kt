package io.github.grvig.cs2companion.ui

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import io.github.grvig.cs2companion.lineups.Board

/** One row per map, with a badge to tap for each side. */
@Composable
fun BoardPicker(boards: List<Board>, onPick: (Board) -> Unit, onDismiss: () -> Unit) {
    val maps = boards.groupBy { it.map.name }.toList()
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Maps") },
        text = {
            LazyColumn {
                items(maps, key = { (name, _) -> name }) { (name, sides) ->
                    Row(
                        Modifier.fillMaxWidth().heightIn(min = 72.dp),
                        Arrangement.spacedBy(8.dp),
                        Alignment.CenterVertically,
                    ) {
                        Text(
                            name,
                            Modifier.weight(1f),
                            color = Ink,
                            style = MaterialTheme.typography.titleLarge,
                        )
                        for (board in sides.sortedByDescending { it.side }) {
                            SideButton(board, onPick)
                        }
                    }
                }
            }
        },
        confirmButton = { TextButton(onDismiss) { Text("Close") } },
    )
}

@Composable
private fun SideButton(board: Board, onPick: (Board) -> Unit) {
    Box(
        Modifier
            .size(64.dp)
            .clickable(role = Role.Button) { onPick(board) }
            .semantics { contentDescription = "${board.map.name} ${board.side}" },
        contentAlignment = Alignment.Center,
    ) {
        SideBadge(board.side)
    }
}
