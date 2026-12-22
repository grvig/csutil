package io.github.grvig.cs2companion.own

import io.github.grvig.cs2companion.lineups.Lineup
import io.github.grvig.cs2companion.lineups.MapData
import java.io.File
import java.nio.file.Files
import java.nio.file.StandardCopyOption
import java.util.zip.ZipEntry
import java.util.zip.ZipOutputStream
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

@Serializable
data class OwnLineup(val map: String, val lineup: Lineup)

/** Lineups added on this phone, with their pictures in the same folder. */
class OwnLineups(private val folder: File) {
    private val file = folder.resolve("lineups.json")
    private val json = Json { ignoreUnknownKeys = true }
    private val current = MutableStateFlow(load())

    val all: StateFlow<List<OwnLineup>> = current.asStateFlow()

    fun picture(id: String, name: String): File = folder.resolve("$id-$name.jpg")

    /** Adds a lineup, or replaces the one with the same id. */
    fun save(own: OwnLineup) {
        store(current.value.filter { it.lineup.id != own.lineup.id } + own)
    }

    fun delete(id: String) {
        store(current.value.filter { it.lineup.id != id })
        picture(id, "stand").delete()
        picture(id, "aim").delete()
    }

    /** Packs a lineup with its pictures, for lineup_tools.add_own on the laptop. */
    fun export(id: String, target: File) {
        val own = current.value.first { it.lineup.id == id }
        target.parentFile?.mkdirs()
        ZipOutputStream(target.outputStream()).use { zip ->
            zip.putNextEntry(ZipEntry("lineup.json"))
            zip.write(json.encodeToString(own).toByteArray())
            for (name in listOf("stand", "aim")) {
                zip.putNextEntry(ZipEntry("$name.jpg"))
                picture(id, name).inputStream().use { it.copyTo(zip) }
            }
        }
    }

    private fun store(lineups: List<OwnLineup>) {
        folder.mkdirs()
        // Written next to the old file first, so a crash cannot leave half a file.
        val next = folder.resolve("lineups.json.new")
        next.writeText(json.encodeToString(lineups))
        Files.move(next.toPath(), file.toPath(), StandardCopyOption.REPLACE_EXISTING)
        current.value = lineups
    }

    private fun load(): List<OwnLineup> {
        if (!file.exists()) {
            return emptyList()
        }
        return json.decodeFromString(file.readText())
    }
}

fun MapData.withOwn(own: List<OwnLineup>): MapData =
    copy(lineups = lineups + own.filter { it.map == map }.map { it.lineup })
