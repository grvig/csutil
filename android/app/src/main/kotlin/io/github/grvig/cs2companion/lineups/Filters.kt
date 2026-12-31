package io.github.grvig.cs2companion.lineups

import io.github.grvig.cs2companion.live.MatchState

/**
 * Leaves out grenades that are not carried. Only once the round is live, because
 * they can still be bought before that.
 */
fun List<Lineup>.carriedIn(match: MatchState): List<Lineup> {
    if (match.phase != "live") {
        return this
    }
    return filter { it.grenade in match.grenades }
}

/** Keeps the order of the file apart from that. */
fun List<Lineup>.favouritesFirst(favourites: Set<String>): List<Lineup> =
    sortedByDescending { it.id in favourites }

/**
 * What to show right now. While the bomb is planted that is only the post-plant
 * lineups, if there are any. Without a match everything can be browsed.
 */
fun List<Lineup>.forMatch(match: MatchState, hideMissing: Boolean): List<Lineup> {
    if (match.map == null) {
        return this
    }
    var usable = this
    if (hideMissing) {
        usable = carriedIn(match)
    }
    val (postPlant, others) = usable.partition { it.postPlant }
    if (match.phase == "live" && match.bomb == "planted" && postPlant.isNotEmpty()) {
        return postPlant
    }
    return others
}

/** Parts of the map in a fixed order, so a lineup is always found in the same place. */
fun List<Lineup>.byArea(): Map<String?, List<Lineup>> =
    groupBy { it.area }.toSortedMap(nullsLast(naturalOrder()))

/** Targets start with the place, such as "Window from Top Mid". */
fun List<Lineup>.landingAt(place: String?): List<Lineup> {
    if (place == null) {
        return emptyList()
    }
    return filter { it.target == place || it.target.startsWith("$place from ") }
}

/** The one to test after [current], starting over at the end. Null when none is left. */
fun List<Lineup>.nextUntested(current: Lineup): Lineup? {
    val start = indexOfFirst { it.id == current.id } + 1
    return (drop(start) + take(start)).find { !it.verified && it.id != current.id }
}

fun List<Lineup>.isPostPlant(): Boolean = isNotEmpty() && all { it.postPlant }
