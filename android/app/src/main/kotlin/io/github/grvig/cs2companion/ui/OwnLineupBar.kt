package io.github.grvig.cs2companion.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import io.github.grvig.cs2companion.lineups.Lineup

/** Shares or deletes a lineup added on this phone. */
@Composable
fun OwnLineupBar(
    lineup: Lineup,
    onShare: () -> Unit,
    onDelete: () -> Unit,
) {
    var asking by rememberSaveable(lineup.id) { mutableStateOf(false) }
    Row(Modifier.padding(top = 8.dp), Arrangement.spacedBy(8.dp)) {
        SquareButton("Share", onClick = onShare)
        SquareButton("Delete", onClick = { asking = true })
    }
    if (asking) {
        AlertDialog(
            onDismissRequest = { asking = false },
            title = { Text("Delete ${lineup.target}?") },
            text = { Text("The lineup and its pictures cannot be brought back.") },
            confirmButton = { TextButton(onDelete) { Text("Delete") } },
            dismissButton = { TextButton({ asking = false }) { Text("Keep") } },
        )
    }
}
