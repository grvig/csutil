package io.github.grvig.cs2companion.ui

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
