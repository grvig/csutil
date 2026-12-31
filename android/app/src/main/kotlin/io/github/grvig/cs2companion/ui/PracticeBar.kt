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

/**
 * Counts practice throws of the lineup on screen, copies its setpos command and marks it
 * as tested. [works] is null for a lineup that already counts as tested for everyone, and
 * [onNext] when there is no other one left to test.
 */
@Composable
fun PracticeBar(
    command: String?,
    throws: Throws,
    works: Boolean?,
    onChange: (Throws) -> Unit,
    onWorks: (Boolean) -> Unit,
    onNext: (() -> Unit)?,
) {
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
        if (works == true) {
            SquareButton("Mark as untested", onClick = { onWorks(false) })
        } else if (works == false) {
            SquareButton("It works in the game", onClick = { onWorks(true) })
        }
        if (onNext != null) {
            SquareButton("Next untested", onClick = onNext)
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
