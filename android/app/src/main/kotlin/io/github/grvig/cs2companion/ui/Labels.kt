package io.github.grvig.cs2companion.ui

import io.github.grvig.cs2companion.lineups.Selection
import io.github.grvig.cs2companion.live.MatchState

/** Turns de_mirage into Mirage, for maps we have no data for. */
fun mapLabel(map: String): String =
    map.substringAfter('_').replace('_', ' ').replaceFirstChar { it.uppercase() }

fun phaseLabel(match: MatchState): String {
    if (match.phase == "live" && match.bomb == "planted") {
        return "Bomb planted"
    }
    return when (match.phase) {
        "warmup" -> "Warmup"
        "freezetime" -> "Freeze time"
        "live" -> "Live"
        "over" -> "Round over"
        "halftime" -> "Half time"
        "gameover" -> "Game over"
        else -> ""
    }
}

fun detailLabel(match: MatchState, browsing: Boolean): String {
    if (match.map == null) {
        return "No match"
    }
    if (browsing) {
        return "Browsing"
    }
    return phaseLabel(match)
}

fun throwLabel(throwType: String): String =
    when (throwType) {
        "stand" -> "Standing throw"
        "crouch" -> "Crouch throw"
        "walk" -> "Walking throw"
        "run" -> "Running throw"
        "jump" -> "Jump throw"
        "run jump" -> "Run and jump throw"
        else -> throwType
    }

fun grenadeLabel(grenade: String): String =
    when (grenade) {
        "he" -> "HE grenade"
        else -> grenade.replaceFirstChar { it.uppercase() }
    }

fun clickLabel(click: String): String = click.replaceFirstChar { it.uppercase() }

/** What goes under the title of a lineup, such as "Spawn 7, untested". */
fun selectionDetail(selection: Selection): String {
    val parts = mutableListOf<String>()
    if (selection.execute != null) {
        parts += selection.execute.name
    }
    // A lineup picked from the list can be thrown from somewhere else than the spawn.
    val elsewhere = selection.lineup != null && selection.lineup.spawn == null
    if (selection.spawn != null && !elsewhere) {
        parts += "spawn ${selection.spawn}"
    }
    if (selection.lineup?.verified == false) {
        parts += "untested"
    }
    return parts.joinToString(", ").replaceFirstChar { it.uppercase() }
}
