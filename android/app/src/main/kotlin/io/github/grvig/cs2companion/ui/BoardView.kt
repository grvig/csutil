package io.github.grvig.cs2companion.ui

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.TextAutoSize
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.SegmentedButton
import androidx.compose.material3.SegmentedButtonDefaults
import androidx.compose.material3.SingleChoiceSegmentedButtonRow
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import io.github.grvig.cs2companion.Throws
import io.github.grvig.cs2companion.lineups.Board
import io.github.grvig.cs2companion.lineups.Execute
import io.github.grvig.cs2companion.lineups.Lineup
import io.github.grvig.cs2companion.lineups.Selection
import io.github.grvig.cs2companion.lineups.besides
import io.github.grvig.cs2companion.lineups.byArea
import io.github.grvig.cs2companion.lineups.isPostPlant
import io.github.grvig.cs2companion.lineups.landingAt
import io.github.grvig.cs2companion.lineups.selectExecute
import io.github.grvig.cs2companion.lineups.selectSpawn

val ButtonShape = RoundedCornerShape(6.dp)
private const val FEW_BUTTONS = 4

/**
 * The spawn picture, or the list for sides without one. After a tap, the chosen lineup
 * with the others along the edge.
 */
@Composable
fun BoardView(
    board: Board,
    lineups: List<Lineup>,
    favourites: Set<String>,
    throws: Map<String, Throws>,
    selection: Selection,
    onSelect: (Selection) -> Unit,
    onFavourite: (String, Boolean) -> Unit,
    practice: @Composable (Lineup) -> Unit,
) {
    val content = @Composable { modifier: Modifier ->
        BoardContent(
            board, lineups, favourites, throws, selection, onSelect, onFavourite, practice,
            modifier,
        )
    }
    val noChoice = selection == Selection() && startsFromSpawn(board, lineups)
    val showsList = selection.lineup == null && !noChoice
    var others = emptyList<Lineup>()
    var executes = emptyList<Execute>()
    if (selection.execute != null) {
        others = board.lineupsOf(selection.execute) - setOfNotNull(selection.lineup)
    } else {
        if (!showsList) {
            others = lineups.besides(selection)
        }
        if (!lineups.isPostPlant()) {
            executes = board.executes
        }
    }
    // Too many buttons to look through while playing, so they can be narrowed down.
    var areas = emptyList<String>()
    if (others.size > FEW_BUTTONS && selection.execute == null) {
        areas = others.byArea().keys.filterNotNull()
    }
    var area by rememberSaveable(board.map.map, board.side) { mutableStateOf<String?>(null) }
    if (area in areas) {
        others = others.filter { it.area == area }
    }
    val pickExecute = { execute: Execute -> onSelect(board.selectExecute(execute)) }
    val pick = { lineup: Lineup -> onSelect(selection.copy(lineup = lineup)) }
    BackHandler(enabled = selection != Selection()) { onSelect(Selection()) }
    BoxWithConstraints(Modifier.fillMaxSize().padding(horizontal = 16.dp)) {
        if (maxWidth > maxHeight) {
            Row(Modifier.fillMaxSize(), Arrangement.spacedBy(12.dp)) {
                content(Modifier.weight(1f))
                if (others.isNotEmpty() || executes.isNotEmpty()) {
                    Column(
                        Modifier.width(150.dp).verticalScroll(rememberScrollState()),
                        Arrangement.spacedBy(8.dp),
                    ) {
                        if (areas.size > 1) {
                            AreaButtons(areas, area, Modifier.fillMaxWidth()) { area = it }
                        }
                        for (execute in executes) {
                            ExecuteButton(execute, pickExecute, Modifier.fillMaxWidth())
                        }
                        for (lineup in others) {
                            LineupButton(lineup, pick, Modifier.fillMaxWidth(), selection.execute)
                        }
                    }
                }
            }
        } else {
            Column(Modifier.fillMaxSize()) {
                content(Modifier.weight(1f))
                if (areas.size > 1) {
                    AreaButtons(areas, area, Modifier.padding(top = 8.dp)) { area = it }
                }
                // Keyed, so another area starts from its first button.
                val scroll = key(area) { rememberScrollState() }
                Row(
                    Modifier.horizontalScroll(scroll).padding(vertical = 8.dp),
                    Arrangement.spacedBy(8.dp),
                ) {
                    for (execute in executes) {
                        ExecuteButton(execute, pickExecute)
                    }
                    for (lineup in others) {
                        LineupButton(lineup, pick, execute = selection.execute)
                    }
                }
            }
        }
    }
}

@Composable
private fun BoardContent(
    board: Board,
    lineups: List<Lineup>,
    favourites: Set<String>,
    throws: Map<String, Throws>,
    selection: Selection,
    onSelect: (Selection) -> Unit,
    onFavourite: (String, Boolean) -> Unit,
    practice: @Composable (Lineup) -> Unit,
    modifier: Modifier,
) {
    val hasSpawnPicture = startsFromSpawn(board, lineups)
    if (selection == Selection()) {
        if (hasSpawnPicture) {
            SpawnPicture(
                board.usedSpawns,
                empty = board.spawnsWithoutLineup(),
                onPick = { onSelect(board.map.selectSpawn(board.side, it)) },
                modifier = modifier.fillMaxSize(),
            )
        } else {
            LineupList(
                lineups,
                favourites,
                throws,
                onPick = { onSelect(Selection(it.spawn, it)) },
                modifier = modifier.fillMaxSize(),
            )
        }
        return
    }
    var startLabel = "List"
    if (hasSpawnPicture) {
        startLabel = "Spawns"
    }
    val lineup = selection.lineup
    Column(modifier.fillMaxSize(), Arrangement.spacedBy(8.dp)) {
        Row(
            horizontalArrangement = Arrangement.spacedBy(12.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Column(Modifier.weight(1f)) {
                Text(
                    selectionTitle(board, selection),
                    maxLines = 2,
                    overflow = TextOverflow.Ellipsis,
                    autoSize = TextAutoSize.StepBased(minFontSize = 16.sp, maxFontSize = 24.sp),
                    style = MaterialTheme.typography.headlineSmall,
                )
                val detail = selectionDetail(selection)
                if (detail.isNotEmpty()) {
                    Text(detail, color = InkQuiet, style = MaterialTheme.typography.bodyMedium)
                }
            }
            if (lineup != null) {
                FavouriteButton(
                    chosen = lineup.id in favourites,
                    onChange = { onFavourite(lineup.id, it) },
                )
            }
            SquareButton(startLabel, onClick = { onSelect(Selection()) })
        }
        if (lineup == null) {
            val elsewhere = lineups.besides(selection)
            val sameTarget = elsewhere.landingAt(board.sideData.spawnTarget)
            var text = "No ${board.sideData.spawnTarget} lineup from here yet."
            if (sameTarget.isNotEmpty()) {
                text += " These are thrown from somewhere else, the same target first."
            }
            Text(
                text,
                color = InkQuiet,
                style = MaterialTheme.typography.bodyLarge,
            )
            if (elsewhere.isNotEmpty()) {
                LineupList(
                    elsewhere,
                    favourites,
                    throws,
                    onPick = { onSelect(selection.copy(lineup = it)) },
                    modifier = Modifier.weight(1f),
                    first = sameTarget,
                )
            }
        } else {
            LineupView(lineup, Modifier.weight(1f)) { practice(lineup) }
        }
    }
}

private fun startsFromSpawn(board: Board, lineups: List<Lineup>): Boolean =
    board.sideData.spawnTarget != null && !lineups.isPostPlant()

private fun selectionTitle(board: Board, selection: Selection): String {
    if (selection.lineup == null) {
        return board.sideData.spawnTarget.orEmpty()
    }
    return stepLabel(selection.lineup, selection.execute)
}

/** Numbers the lineups of an execute in the order they are thrown. */
private fun stepLabel(lineup: Lineup, execute: Execute?): String {
    if (execute == null) {
        return lineup.target
    }
    return "${execute.lineups.indexOf(lineup.id) + 1}. ${lineup.target}"
}

/** Shows the lineups of one part of the map. Tapping it again shows all of them. */
@Composable
private fun AreaButtons(
    areas: List<String>,
    chosen: String?,
    modifier: Modifier,
    onChange: (String?) -> Unit,
) {
    SingleChoiceSegmentedButtonRow(modifier) {
        for ((index, area) in areas.withIndex()) {
            SegmentedButton(
                selected = area == chosen,
                onClick = {
                    if (area == chosen) {
                        onChange(null)
                    } else {
                        onChange(area)
                    }
                },
                shape = SegmentedButtonDefaults.itemShape(index, areas.size, ButtonShape),
                modifier = Modifier.heightIn(min = 56.dp),
                colors = SegmentedButtonDefaults.colors(
                    activeContainerColor = Ink,
                    activeContentColor = Background,
                ),
                // The usual padding leaves too little room for Mid in the landscape column.
                contentPadding = PaddingValues(horizontal = 4.dp),
                icon = {},
            ) {
                Text(area, maxLines = 1, style = MaterialTheme.typography.labelLarge)
            }
        }
    }
}

/** Filled, so an execute stands out from the single lineups next to it. */
@Composable
private fun ExecuteButton(
    execute: Execute,
    onPick: (Execute) -> Unit,
    modifier: Modifier = Modifier,
) {
    Button(
        { onPick(execute) },
        modifier.heightIn(min = 56.dp),
        shape = ButtonShape,
        colors = ButtonDefaults.buttonColors(Ink, Background),
        contentPadding = PaddingValues(horizontal = 12.dp),
    ) {
        Text(
            "${execute.name} (${execute.lineups.size})",
            style = MaterialTheme.typography.labelLarge,
        )
    }
}

@Composable
private fun LineupButton(
    lineup: Lineup,
    onPick: (Lineup) -> Unit,
    modifier: Modifier = Modifier,
    execute: Execute? = null,
) {
    OutlinedButton(
        { onPick(lineup) },
        modifier.heightIn(min = 56.dp),
        shape = ButtonShape,
        contentPadding = PaddingValues(horizontal = 12.dp),
    ) {
        GrenadeIcon(lineup.grenade)
        Spacer(Modifier.width(8.dp))
        Text(stepLabel(lineup, execute), color = Ink, style = MaterialTheme.typography.labelLarge)
    }
}

@Composable
fun SquareButton(text: String, modifier: Modifier = Modifier, onClick: () -> Unit) {
    OutlinedButton(onClick, modifier.heightIn(min = 56.dp), shape = ButtonShape) {
        Text(text, color = Ink, style = MaterialTheme.typography.labelLarge)
    }
}

@Composable
fun Message(text: String) {
    Box(Modifier.fillMaxSize().padding(32.dp), contentAlignment = Alignment.Center) {
        Text(
            text,
            color = InkQuiet,
            style = MaterialTheme.typography.titleLarge,
            textAlign = TextAlign.Center,
        )
    }
}
