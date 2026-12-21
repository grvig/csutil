package io.github.grvig.cs2companion.lineups

import io.github.grvig.cs2companion.live.MatchState

/** One side of one map, which is what the screen shows. */
data class Board(val map: MapData, val side: String) {
    fun isSameAs(other: Board): Boolean = map.map == other.map.map && side == other.side

    val sideData: SideData
        get() = map.sides.getValue(side)

    val lineups: List<Lineup>
        get() = map.lineups.filter { it.side == side }

    /** An execute with a lineup missing would be misleading, so it is left out. */
    val executes: List<Execute>
        get() = map.executes.filter { it.side == side && lineupsOf(it).size == it.lineups.size }

    fun lineupsOf(execute: Execute): List<Lineup> =
        execute.lineups.mapNotNull { id -> lineups.find { it.id == id } }

    /** Counted over bot rounds on every map, CS2 never used a lower-priority spawn. */
    val usedSpawns: List<Spawn>
        get() = sideData.spawns.filter { it.priority == 0 }

    fun spawnsWithoutLineup(): Set<Int> =
        usedSpawns.map { it.number }
            .filter { map.selectSpawn(side, it).lineup == null }
            .toSet()
}

fun MapData.onlyVerified(): MapData = copy(lineups = lineups.filter { it.verified })

/** Sides that only have spawn data so far are left out. */
fun allBoards(maps: List<MapData>): List<Board> =
    maps.flatMap { map -> map.sides.keys.map { Board(map, it) } }
        .filter { it.sideData.spawnTarget != null || it.lineups.isNotEmpty() }

/**
 * The board for the running match, or the first one for browsing while there is no
 * match. Returns null when there is nothing to show for this map or side.
 */
fun boardFor(match: MatchState, boards: List<Board>): Board? {
    if (match.map == null) {
        return boards.firstOrNull()
    }
    return boards.find { it.map.map == match.map && it.side == match.side }
}
