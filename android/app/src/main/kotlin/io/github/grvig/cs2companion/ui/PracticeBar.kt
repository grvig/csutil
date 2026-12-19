package io.github.grvig.cs2companion.ui

import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import io.github.grvig.cs2companion.Throws

/** Counts practice throws of the lineup on screen and copies its setpos command. */
@Composable
fun PracticeBar(command: String?, throws: Throws, onChange: (Throws) -> Unit) {
    val context = LocalContext.current
    FlowRow(
        Modifier.fillMaxWidth(),
        Arrangement.spacedBy(8.dp),
        Arrangement.spacedBy(8.dp),
        Alignment.CenterVertically,
    ) {
        SquareButton("Landed", onClick = { onChange(throws + true) })
        SquareButton("Missed", onClick = { onChange(throws + false) })
        if (throws.results.isNotEmpty()) {
            SquareButton("Undo", onClick = { onChange(throws.withoutLast()) })
        }
        if (command != null) {
            SquareButton("Copy setpos", onClick = { copy(context, command) })
        }
        Text(practiceLabel(throws), style = MaterialTheme.typography.titleLarge)
    }
}

private fun copy(context: Context, command: String) {
    val clipboard = context.getSystemService(ClipboardManager::class.java)
    clipboard.setPrimaryClip(ClipData.newPlainText("setpos", command))
}

fun practiceLabel(throws: Throws): String {
    if (throws.results.isEmpty()) {
        return ""
    }
    return "${throws.landed} of ${throws.results.size} landed"
}
