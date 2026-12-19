package io.github.grvig.cs2companion.ui

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import io.github.grvig.cs2companion.lineups.Lineup

/** Every lineup as a tall row, for sides that do not start from the spawn picture. */
@Composable
fun LineupList(
    lineups: List<Lineup>,
    favourites: Set<String>,
    onPick: (Lineup) -> Unit,
    modifier: Modifier = Modifier,
) {
    if (lineups.isEmpty()) {
        Message("You have no grenades with a lineup here.")
        return
    }
    LazyVerticalGrid(
        GridCells.Adaptive(300.dp),
        modifier,
        horizontalArrangement = Arrangement.spacedBy(24.dp),
    ) {
        items(lineups, key = { it.id }) { lineup ->
            Column(Modifier.clickable { onPick(lineup) }) {
                Row(
                    Modifier.fillMaxWidth().heightIn(min = 72.dp),
                    Arrangement.spacedBy(12.dp),
                    Alignment.CenterVertically,
                ) {
                    GrenadeIcon(lineup.grenade)
                    Text(
                        listTitle(lineup),
                        Modifier.weight(1f),
                        style = MaterialTheme.typography.headlineSmall,
                    )
                    if (lineup.id in favourites) {
                        Star(filled = true)
                    }
                    Text(
                        throwLabel(lineup.throwType),
                        color = InkQuiet,
                        style = MaterialTheme.typography.bodyMedium,
                    )
                }
                HorizontalDivider(color = Line)
            }
        }
    }
}

fun listTitle(lineup: Lineup): String {
    if (lineup.spawn == null) {
        return lineup.target
    }
    return "${lineup.target}, spawn ${lineup.spawn}"
}
