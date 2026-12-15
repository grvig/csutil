package io.github.grvig.cs2companion.lineups

import io.github.grvig.cs2companion.live.MatchState

/** What was tapped this round. Empty means the spawn picture is showing. */
data class Selection(val spawn: Int? = null, val lineup: Lineup? = null)

/** Clears the choice at the start of every round, because the spawn can change. */
fun Selection.after(previous: MatchState, next: MatchState): Selection {
    val roundStarted = next.phase == "freezetime" && previous.phase != "freezetime"
    if (roundStarted || next.map != previous.map || next.side != previous.side) {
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

/** Lineups one tap away: those thrown from anywhere, and from the tapped spawn. */
fun MapData.otherLineups(side: String, selection: Selection): List<Lineup> =
    lineups.filter {
        val reachable = it.spawn == null || it.spawn == selection.spawn
        it.side == side && reachable && it.id != selection.lineup?.id
    }
