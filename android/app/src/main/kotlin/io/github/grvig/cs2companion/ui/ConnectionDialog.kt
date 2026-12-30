package io.github.grvig.cs2companion.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import io.github.grvig.cs2companion.Options
import io.github.grvig.cs2companion.live.Laptop
import io.github.grvig.cs2companion.live.SavedLaptop
import io.github.grvig.cs2companion.live.parseAddress

@Composable
fun ConnectionDialog(
    saved: SavedLaptop?,
    found: List<Laptop>,
    options: Options,
    tested: List<String>,
    onOptions: (Options) -> Unit,
    onUse: (SavedLaptop) -> Unit,
    onAddLineup: () -> Unit,
    onShareTested: () -> Unit,
    onDismiss: () -> Unit,
) {
    var typed by rememberSaveable { mutableStateOf(saved?.address?.toString().orEmpty()) }
    val address = parseAddress(typed)

    fun connect() {
        if (address != null) {
            onUse(SavedLaptop(address, null))
        }
    }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Laptop") },
        text = {
            Column(
                Modifier.verticalScroll(rememberScrollState()),
                Arrangement.spacedBy(12.dp),
            ) {
                if (found.isEmpty()) {
                    Text("None found on this network.", color = InkQuiet)
                }
                for (laptop in found) {
                    val first = laptop.addresses.firstOrNull() ?: continue
                    OutlinedButton(
                        onClick = { onUse(SavedLaptop(first, laptop.name)) },
                        modifier = Modifier.fillMaxWidth().heightIn(min = 56.dp),
                    ) {
                        Text("${laptop.name}  $first")
                    }
                }
                OutlinedTextField(
                    value = typed,
                    onValueChange = { typed = it },
                    label = { Text("Address shown on the laptop") },
                    isError = typed.isNotEmpty() && address == null,
                    singleLine = true,
                    keyboardOptions = KeyboardOptions(
                        keyboardType = KeyboardType.Uri,
                        imeAction = ImeAction.Go,
                    ),
                    keyboardActions = KeyboardActions(onGo = { connect() }),
                    modifier = Modifier.fillMaxWidth(),
                )
                OptionSwitch(
                    "Hide lineups for grenades I don't have",
                    checked = options.hideMissing,
                    onChange = { onOptions(options.copy(hideMissing = it)) },
                )
                OptionSwitch(
                    "Practice: count throws and show untested lineups",
                    checked = options.practice,
                    onChange = { onOptions(options.copy(practice = it)) },
                )
                SquareButton("Add a lineup", Modifier.fillMaxWidth(), onAddLineup)
                if (options.practice && tested.isNotEmpty()) {
                    SquareButton(
                        "Share the ${tested.size} tested here",
                        Modifier.fillMaxWidth(),
                        onShareTested,
                    )
                }
            }
        },
        confirmButton = {
            TextButton(
                onClick = ::connect,
                enabled = address != null,
            ) {
                Text("Connect")
            }
        },
        dismissButton = { TextButton(onClick = onDismiss) { Text("Close") } },
    )
}

@Composable
private fun OptionSwitch(label: String, checked: Boolean, onChange: (Boolean) -> Unit) {
    Row(
        Modifier
            .fillMaxWidth()
            .heightIn(min = 56.dp)
            .toggleable(checked, role = Role.Switch, onValueChange = onChange),
        Arrangement.spacedBy(12.dp),
        Alignment.CenterVertically,
    ) {
        Text(label, Modifier.weight(1f))
        Switch(checked, onCheckedChange = null)
    }
}
