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
)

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
    val postPlant: Boolean = false,
)

@Serializable
data class LineupImages(val stand: String, val aim: String)

private val mapJson = Json { ignoreUnknownKeys = true }

fun parseMap(text: String, folder: String, includeUnverified: Boolean): MapData {
    val data = mapJson.decodeFromString<MapData>(text)
    val lineups = data.lineups
        .filter { it.verified || includeUnverified }
        .map { it.copy(images = it.images.inFolder(folder)) }
    return data.copy(lineups = lineups)
}

private fun LineupImages.inFolder(folder: String): LineupImages =
    LineupImages("$folder/$stand", "$folder/$aim")

/** Reads every folder with a map.json, so a new map needs no change here. */
fun loadMaps(assets: AssetManager, includeUnverified: Boolean): List<MapData> {
    val folders = assets.list("").orEmpty().filter { "map.json" in assets.list(it).orEmpty() }
    return folders.map { folder ->
        val text = assets.open("$folder/map.json").bufferedReader().use { it.readText() }
        parseMap(text, folder, includeUnverified)
    }
}
