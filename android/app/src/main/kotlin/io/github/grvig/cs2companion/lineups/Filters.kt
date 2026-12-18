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
