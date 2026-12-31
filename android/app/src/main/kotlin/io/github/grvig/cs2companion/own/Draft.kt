package io.github.grvig.cs2companion.own

import android.net.Uri
import io.github.grvig.cs2companion.lineups.Board
import io.github.grvig.cs2companion.lineups.Lineup
import io.github.grvig.cs2companion.lineups.LineupImages

// The same limits as lineups/schema.json.
const val MAX_TARGET = 24
const val MAX_INSTRUCTIONS = 140

/** The form for a new lineup while it is being filled in. */
data class Draft(
    val board: Board,
    val grenade: String = "smoke",
    val target: String = "",
    val area: String = "",
    val spawn: String = "",
    val throwType: String = "stand",
    val click: String = "left",
    val getpos: String = "",
    val instructions: String = "",
    val stand: Uri? = null,
    val aim: Uri? = null,
) {
    /** The first thing that still has to be fixed, or null when it can be saved. */
    fun problem(): String? {
        val spawns = board.usedSpawns.map { it.number.toString() }
        return when {
            target.isBlank() -> "Say where it lands."
            spawn.isNotEmpty() && spawn !in spawns -> "There is no spawn $spawn."
            parseGetpos(getpos) == null -> "Paste the line CS2 prints for getpos."
            instructions.isBlank() -> "Add short instructions."
            stand == null -> "Pick a picture of where to stand."
            aim == null -> "Pick a picture of where to aim."
            else -> null
        }
    }

    /** Every new lineup starts as not verified. */
    fun toLineup(id: String, images: LineupImages): Lineup {
        val (position, angle) = checkNotNull(parseGetpos(getpos))
        return Lineup(
            id = id,
            side = board.side,
            grenade = grenade,
            target = target.trim(),
            spawn = spawn.toIntOrNull(),
            throwType = throwType,
            click = click,
            instructions = instructions.trim(),
            images = images,
            verified = false,
            position = position,
            angle = angle,
            area = area.ifEmpty { null },
        )
    }
}
