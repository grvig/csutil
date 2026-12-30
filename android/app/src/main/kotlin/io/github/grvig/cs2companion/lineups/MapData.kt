package io.github.grvig.cs2companion.lineups

import android.content.res.AssetManager
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

/** One map.json from the lineups folder. See lineups/README.md for the fields. */
@Serializable
data class MapData(
    val map: String,
    val name: String,
    val sides: Map<String, SideData>,
    val lineups: List<Lineup>,
    val executes: List<Execute> = emptyList(),
)

/** Lineups thrown together, by id and in order. */
@Serializable
data class Execute(val name: String, val side: String, val lineups: List<String>)

/** Without a spawn target, the side opens on its list of lineups. */
@Serializable
data class SideData(val spawnTarget: String?, val spawns: List<Spawn>)

@Serializable
data class Spawn(
    val number: Int,
    val x: Float,
    val y: Float,
    val yaw: Float,
    val priority: Int,
)

@Serializable
data class Lineup(
    val id: String,
    val side: String,
    val grenade: String,
    val target: String,
    val spawn: Int?,
    @SerialName("throw") val throwType: String,
    val click: String,
    val instructions: String,
    val images: LineupImages,
    val verified: Boolean,
    val position: List<Double> = emptyList(),
    val angle: List<Double> = emptyList(),
    val postPlant: Boolean = false,
    val area: String? = null,
)

/** Changes when the lineup is recorded again, because then it has to be tested again. */
val Lineup.testKey: String
    get() = "$id $position $angle"

/** Marks the lineups that were tested on this phone. */
fun MapData.withTested(tested: Set<String>): MapData =
    copy(lineups = lineups.map { it.copy(verified = it.verified || it.testKey in tested) })

/** The ids of the lineups that only count as tested on this phone. */
fun List<MapData>.testedOnlyHere(tested: Set<String>): List<String> =
    flatMap { it.lineups }.filter { !it.verified && it.testKey in tested }.map { it.id }

/** Marks them as tested for everyone, in the companion folder on the laptop. */
fun verifyCommand(ids: List<String>): String =
    ".venv\\Scripts\\python -m lineup_tools.verify ${ids.joinToString(" ")}"

/** Console command that stands at the lineup, for a server with sv_cheats 1. */
fun Lineup.setposCommand(): String? {
    if (position.size != 3 || angle.size != 2) {
        return null
    }
    val (x, y, z) = position
    val (pitch, yaw) = angle
    return "setpos $x $y $z;setang $pitch $yaw 0"
}

@Serializable
data class LineupImages(val stand: String, val aim: String)

private val mapJson = Json { ignoreUnknownKeys = true }

fun parseMap(text: String, folder: String): MapData {
    val data = mapJson.decodeFromString<MapData>(text)
    val lineups = data.lineups.map { it.copy(images = it.images.inFolder(folder)) }
    return data.copy(lineups = lineups)
}

private fun LineupImages.inFolder(folder: String): LineupImages =
    LineupImages("$folder/$stand", "$folder/$aim")

/** Reads every folder with a map.json, so a new map needs no change here. */
fun loadMaps(assets: AssetManager): List<MapData> {
    val folders = assets.list("").orEmpty().filter { "map.json" in assets.list(it).orEmpty() }
    return folders.map { folder ->
        val text = assets.open("$folder/map.json").bufferedReader().use { it.readText() }
        parseMap(text, folder)
    }
}
