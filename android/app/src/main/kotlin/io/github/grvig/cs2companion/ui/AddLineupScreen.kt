package io.github.grvig.cs2companion.ui

import android.net.Uri
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts.PickVisualMedia
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import io.github.grvig.cs2companion.lineups.Board
import io.github.grvig.cs2companion.own.Draft
import io.github.grvig.cs2companion.own.MAX_INSTRUCTIONS
import io.github.grvig.cs2companion.own.MAX_TARGET

private val GRENADES = listOf("smoke", "flash", "he", "molotov", "decoy")
private val AREAS = listOf("A", "Mid", "B")
private val THROWS = listOf("stand", "crouch", "walk", "run", "jump", "run jump")
private val CLICKS = listOf("left", "right", "both")

/** The form for a lineup of your own, from a getpos line and two pictures. */
@Composable
fun AddLineupScreen(
    draft: Draft,
    sides: List<Board>,
    failed: Boolean,
    onChange: (Draft) -> Unit,
    onSave: () -> Unit,
    onClose: () -> Unit,
) {
    BackHandler(onBack = onClose)
    var pickingMap by rememberSaveable { mutableStateOf(false) }
    if (pickingMap) {
        BoardPicker(
            sides,
            onPick = {
                pickingMap = false
                onChange(draft.copy(board = it))
            },
            onDismiss = { pickingMap = false },
        )
    }
    val problem = draft.problem()
    Column(
        Modifier
            .fillMaxSize()
            .imePadding()
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 16.dp, vertical = 12.dp),
        Arrangement.spacedBy(16.dp),
    ) {
        Text("New lineup", style = MaterialTheme.typography.headlineMedium)
        SquareButton(
            "${draft.board.map.name} ${draft.board.side}",
            Modifier.fillMaxWidth(),
            onClick = { pickingMap = true },
        )
        Choice("Grenade", GRENADES, draft.grenade, ::grenadeLabel) {
            onChange(draft.copy(grenade = it))
        }
        Choice("Throw", THROWS, draft.throwType, ::throwLabel) {
            onChange(draft.copy(throwType = it))
        }
        Choice("Mouse button", CLICKS, draft.click, ::clickLabel) {
            onChange(draft.copy(click = it))
        }
        Field("Where it lands", draft.target) {
            onChange(draft.copy(target = it.take(MAX_TARGET)))
        }
        Choice("Part of the map, if you like", AREAS, draft.area, { it }) { area ->
            // Tapping the chosen one again takes it back.
            if (area == draft.area) {
                onChange(draft.copy(area = ""))
            } else {
                onChange(draft.copy(area = area))
            }
        }
        Field("Spawn number, if thrown from spawn", draft.spawn, KeyboardType.Number) {
            onChange(draft.copy(spawn = it))
        }
        Field("Line from getpos", draft.getpos) { onChange(draft.copy(getpos = it)) }
        Field("Short instructions", draft.instructions) {
            onChange(draft.copy(instructions = it.take(MAX_INSTRUCTIONS)))
        }
        PictureButton("Stand picture", draft.stand) { onChange(draft.copy(stand = it)) }
        PictureButton("Aim picture", draft.aim) { onChange(draft.copy(aim = it)) }
        if (failed) {
            Text("The pictures could not be read. Pick them again.", color = TerroristSand)
        }
        Row(
            horizontalArrangement = Arrangement.spacedBy(12.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            SquareButton("Cancel", onClick = onClose)
            Button(onSave, Modifier.heightIn(min = 56.dp), enabled = problem == null, ButtonShape) { Text("Save") }
            Text(problem.orEmpty(), color = InkQuiet)
        }
    }
}

@Composable
private fun Choice(
    label: String,
    options: List<String>,
    chosen: String,
    name: (String) -> String,
    onPick: (String) -> Unit,
) {
    Column {
        Text(label, color = InkQuiet, style = MaterialTheme.typography.bodyMedium)
        FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            for (option in options) {
                FilterChip(option == chosen, { onPick(option) }, { Text(name(option)) })
            }
        }
    }
}

@Composable
private fun Field(
    label: String,
    value: String,
    keyboard: KeyboardType = KeyboardType.Text,
    onChange: (String) -> Unit,
) {
    OutlinedTextField(
        value,
        onChange,
        Modifier.fillMaxWidth(),
        label = { Text(label) },
        keyboardOptions = KeyboardOptions(keyboardType = keyboard),
    )
}

@Composable
private fun PictureButton(label: String, picked: Uri?, onPick: (Uri) -> Unit) {
    val picker = rememberLauncherForActivityResult(PickVisualMedia()) { uri ->
        if (uri != null) {
            onPick(uri)
        }
    }
    var text = label
    if (picked != null) {
        text = "$label: picked"
    }
    SquareButton(text, Modifier.fillMaxWidth()) {
        picker.launch(PickVisualMediaRequest(PickVisualMedia.ImageOnly))
    }
}
