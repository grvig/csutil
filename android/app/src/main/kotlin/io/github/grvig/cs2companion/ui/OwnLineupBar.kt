package io.github.grvig.cs2companion.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.fillMaxWidth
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

/** Marks a lineup added on this phone as tested, shares it or deletes it. */
@Composable
fun OwnLineupBar(
    lineup: Lineup,
    onVerified: (Boolean) -> Unit,
    onShare: () -> Unit,
    onDelete: () -> Unit,
) {
    var asking by rememberSaveable(lineup.id) { mutableStateOf(false) }
    var label = "It works in the game"
    if (lineup.verified) {
        label = "Mark as not verified"
    }
    // Wraps, because three buttons do not fit side by side on a narrow phone.
    FlowRow(
        Modifier.fillMaxWidth().padding(top = 8.dp),
        horizontalArrangement = Arrangement.spacedBy(8.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        SquareButton(label, onClick = { onVerified(!lineup.verified) })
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
