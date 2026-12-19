package io.github.grvig.cs2companion.lineups

import io.github.grvig.cs2companion.live.MatchState

/** What was tapped this round. Empty means the spawn picture is showing. */
data class Selection(
    val spawn: Int? = null,
    val lineup: Lineup? = null,
    val execute: Execute? = null,
)

/**
 * Clears the choice at the start of every round, because the spawn can change, and
 * when the bomb is planted if there are lineups for that.
 */
fun Selection.after(
    previous: MatchState,
    next: MatchState,
    hasPostPlant: Boolean = false,
): Selection {
    val roundStarted = next.phase == "freezetime" && previous.phase != "freezetime"
    val planted = next.bomb == "planted" && previous.bomb != "planted"
    if (roundStarted || (planted && hasPostPlant) || next.map != previous.map || next.side != previous.side) {
        return Selection()
    }
    return this
}

fun MapData.selectSpawn(side: String, spawn: Int): Selection {
    val target = sides.getValue(side).spawnTarget
    val lineup = lineups.find {
        it.side == side && it.spawn == spawn && it.target == target
    }
    return Selection(spawn, lineup)
}

fun Board.selectExecute(execute: Execute): Selection {
    val first = lineupsOf(execute).first()
    return Selection(first.spawn, first, execute)
}

/** Lineups one tap away: those thrown from anywhere, and from the tapped spawn. */
fun List<Lineup>.besides(selection: Selection): List<Lineup> =
    filter {
        val reachable = it.spawn == null || it.spawn == selection.spawn
        reachable && it.id != selection.lineup?.id
    }
