package io.github.grvig.cs2companion.live

import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

/** What the laptop sends. Every field is empty while no match is running. */
@Serializable
data class MatchState(
    val map: String? = null,
    val mode: String? = null,
    val side: String? = null,
    val phase: String? = null,
    val bomb: String? = null,
    val grenades: Map<String, Int> = emptyMap(),
)

private val matchJson = Json { ignoreUnknownKeys = true }

fun parseMatchState(text: String): MatchState = matchJson.decodeFromString(text)
