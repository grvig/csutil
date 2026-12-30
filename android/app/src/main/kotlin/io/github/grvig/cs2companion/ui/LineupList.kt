package io.github.grvig.cs2companion.ui

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.GridItemSpan
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import io.github.grvig.cs2companion.Throws
import io.github.grvig.cs2companion.lineups.Lineup
import io.github.grvig.cs2companion.lineups.byArea

/** Every lineup as a tall row, with the ones in [first] above the parts of the map. */
@Composable
fun LineupList(
    lineups: List<Lineup>,
    favourites: Set<String>,
    throws: Map<String, Throws>,
    onPick: (Lineup) -> Unit,
    modifier: Modifier = Modifier,
    first: List<Lineup> = emptyList(),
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
        items(first, key = { it.id }) { lineup ->
            LineupRow(lineup, lineup.id in favourites, throws[lineup.id], onPick)
        }
        val areas = (lineups - first.toSet()).byArea()
        for ((area, group) in areas) {
            if (area != null && areas.size > 1) {
                item(span = { GridItemSpan(maxLineSpan) }) { AreaHeading(area) }
            }
            items(group, key = { it.id }) { lineup ->
                LineupRow(lineup, lineup.id in favourites, throws[lineup.id], onPick)
            }
        }
    }
}

@Composable
private fun AreaHeading(area: String) {
    Text(
        area,
        Modifier.padding(top = 16.dp),
        color = InkQuiet,
        style = MaterialTheme.typography.titleLarge,
    )
}

@Composable
private fun LineupRow(
    lineup: Lineup,
    favourite: Boolean,
    throws: Throws?,
    onPick: (Lineup) -> Unit,
) {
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
            if (favourite) {
                Star(filled = true)
            }
            Text(
                rowDetail(lineup, throws),
                color = InkQuiet,
                style = MaterialTheme.typography.bodyMedium,
            )
        }
        HorizontalDivider(color = Line)
    }
}

/** How to throw it, or in practice how that has gone so far. */
fun rowDetail(lineup: Lineup, throws: Throws?): String {
    if (throws == null || throws.results.isEmpty()) {
        return throwLabel(lineup.throwType)
    }
    return practiceLabel(throws)
}

fun listTitle(lineup: Lineup): String {
    if (lineup.spawn == null) {
        return lineup.target
    }
    return "${lineup.target}, spawn ${lineup.spawn}"
}
