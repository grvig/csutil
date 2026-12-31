package io.github.grvig.cs2companion.lineups

import io.github.grvig.cs2companion.live.MatchState
import io.github.grvig.cs2companion.own.MAX_TARGET
import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

private fun fakeLineup(id: String, target: String, spawn: Int?, verified: Boolean): String =
    """{"id": "$id", "map": "de_fake", "side": "T", "grenade": "smoke",
        "target": "$target", "spawn": $spawn, "position": [0, 0, 0], "angle": [0, 0],
        "throw": "jump", "click": "left", "instructions": "Fake.",
        "images": {"stand": "images/s.png", "aim": "images/a.png"},
        "source": null, "verified": $verified}"""

private val FAKE_MAP = """{"map": "de_fake", "name": "Fake", "sides": {"T": {
    "spawnTarget": "Window", "spawnSource": "Made up", "spawns": []}}, "lineups": [
    ${fakeLineup("window-1", "Window", 1, true)},
    ${fakeLineup("window-2", "Window", 2, false)},
    ${fakeLineup("stairs-1", "Stairs", 1, true)},
    ${fakeLineup("jungle", "Jungle", null, true)}]}"""

class LineupsTest {
    private val map = parseMap(FAKE_MAP, "fake").onlyVerified()
    private val freeze = MatchState(map = "de_fake", side = "T", phase = "freezetime")
    private val live = freeze.copy(phase = "live")

    @Test
    fun hidesUnverifiedLineups() {
        assertEquals(listOf("window-1", "stairs-1", "jungle"), map.lineups.map { it.id })
        assertEquals(4, parseMap(FAKE_MAP, "fake").lineups.size)
        assertEquals("fake/images/a.png", map.lineups.first().images.aim)
    }

    @Test
    fun spawnOpensItsOwnWindowSmoke() {
        assertEquals("window-1", map.selectSpawn("T", 1).lineup?.id)
        assertNull(map.selectSpawn("T", 2).lineup)
        assertEquals(2, map.selectSpawn("T", 2).spawn)
    }

    @Test
    fun knowsWhichSpawnsHaveNoLineupYet() {
        val spawns = (1..3).map { Spawn(it, it * 100f, 0f, 0f, 0) }
        val sides = mapOf("T" to SideData("Window", spawns))
        assertEquals(setOf(2, 3), Board(map.copy(sides = sides), "T").spawnsWithoutLineup())
    }

    @Test
    fun executeNeedsAllOfItsLineups() {
        val hit = Execute("A hit", "T", listOf("jungle", "stairs-1"))
        val incomplete = Execute("B hit", "T", listOf("jungle", "window-2"))
        val board = Board(map.copy(executes = listOf(hit, incomplete)), "T")
        assertEquals(listOf(hit), board.executes)
        assertEquals(hit.lineups, board.lineupsOf(hit).map { it.id })
        assertEquals(Selection(null, map.lineups.last(), hit), board.selectExecute(hit))
    }

    @Test
    fun otherLineupsMustBeReachable() {
        assertEquals(listOf("jungle"), map.lineups.besides(Selection()).map { it.id })
        val fromSpawn = map.lineups.besides(map.selectSpawn("T", 1))
        assertEquals(listOf("stairs-1", "jungle"), fromSpawn.map { it.id })
    }

    @Test
    fun hidesGrenadesNotCarriedOnceTheRoundIsLive() {
        val smoke = mapOf("smoke" to 1)
        assertEquals(map.lineups, map.lineups.carriedIn(freeze))
        assertEquals(map.lineups, map.lineups.carriedIn(MatchState()))
        assertEquals(map.lineups, map.lineups.carriedIn(live.copy(grenades = smoke)))
        assertEquals(emptyList<Lineup>(), map.lineups.carriedIn(live))
    }

    @Test
    fun plantedBombSwitchesToPostPlantLineups() {
        val (first, second, third) = map.lineups
        val molotov = first.copy(id = "default", grenade = "molotov", postPlant = true)
        val lineups = listOf(molotov, second, third)
        val planted = live.copy(bomb = "planted", grenades = mapOf("smoke" to 1))
        val withMolotov = planted.copy(grenades = mapOf("molotov" to 1))
        assertEquals(listOf(second, third), lineups.forMatch(freeze, hideMissing = true))
        assertEquals(listOf(second, third), lineups.forMatch(planted, hideMissing = true))
        assertEquals(listOf(molotov), lineups.forMatch(withMolotov, hideMissing = true))
        assertEquals(listOf(molotov), lineups.forMatch(planted, hideMissing = false))
        assertEquals(lineups, lineups.forMatch(MatchState(), hideMissing = true))
        assertEquals(Selection(), Selection(1, first).after(live, planted, hasPostPlant = true))
    }

    @Test
    fun setposCommandNeedsAPosition() {
        val lineup = map.lineups.first()
        val placed = lineup.copy(position = listOf(1216.5, -211.0, -100.0), angle = listOf(-12.25, 170.0))
        assertEquals("setpos 1216.5 -211.0 -100.0;setang -12.25 170.0 0", placed.setposCommand())
        assertNull(lineup.copy(position = emptyList()).setposCommand())
    }

    @Test
    fun favouritesComeFirst() {
        val sorted = map.lineups.favouritesFirst(setOf("jungle"))
        assertEquals(listOf("jungle", "window-1", "stairs-1"), sorted.map { it.id })
    }

    @Test
    fun areasKeepTheirOrder() {
        val (window, stairs, jungle) = map.lineups
        val lineups = listOf(window.copy(area = "Mid"), stairs, jungle.copy(area = "A"))
        assertEquals(listOf("A", "Mid", null), lineups.byArea().keys.toList())
        assertEquals(listOf(stairs), lineups.byArea()[null])
    }

    @Test
    fun findsLineupsForTheSamePlace() {
        val (window, stairs, jungle) = map.lineups
        val fromMid = stairs.copy(target = "Window from Top Mid")
        val lineups = listOf(jungle, fromMid, window, jungle.copy(target = "Windowsill"))
        assertEquals(listOf(fromMid, window), lineups.landingAt("Window"))
        assertEquals(emptyList<Lineup>(), lineups.landingAt(null))
    }

    @Test
    fun testedLineupCountsUntilItIsRecordedAgain() {
        val untested = parseMap(FAKE_MAP, "fake")
        val lineup = untested.lineups.first { it.id == "window-2" }
        val tested = untested.withTested(setOf(lineup.testKey))
        assertEquals(4, tested.onlyVerified().lineups.size)
        assertEquals(3, map.withTested(emptySet()).onlyVerified().lineups.size)
        val keys = untested.lineups.map { it.testKey }.toSet()
        assertEquals(listOf("window-2"), listOf(untested).testedOnlyHere(keys))

        val moved = untested.copy(lineups = listOf(lineup.copy(angle = listOf(1.0, 0.0))))
        assertEquals(0, moved.withTested(setOf(lineup.testKey)).onlyVerified().lineups.size)
    }

    @Test
    fun verifyCommandNamesEveryLineup() {
        val command = verifyCommand(listOf("window-1", "window-2"))
        assertEquals(".venv\\Scripts\\python -m lineup_tools.verify window-1 window-2", command)
    }

    @Test
    fun goesThroughTheUntestedOnesInACircle() {
        val (first, second, third, fourth) = parseMap(FAKE_MAP, "fake").lineups
        val lineups = listOf(first, second, third, fourth.copy(verified = false))
        assertEquals("window-2", lineups.nextUntested(first)?.id)
        assertEquals("jungle", lineups.nextUntested(second)?.id)
        assertEquals("window-2", lineups.nextUntested(fourth)?.id)
        assertNull(lineups.take(3).nextUntested(second))
    }

    @Test
    fun choiceLastsUntilTheNextRound() {
        val chosen = map.selectSpawn("T", 1)
        assertEquals(chosen, chosen.after(freeze, freeze.copy(grenades = mapOf("smoke" to 1))))
        assertEquals(chosen, chosen.after(freeze, live))
        assertEquals(chosen, chosen.after(live, live.copy(bomb = "planted")))
        assertEquals(chosen, chosen.after(live, live.copy(phase = "over")))
        assertEquals(Selection(), chosen.after(live.copy(phase = "over"), freeze))
        assertEquals(Selection(), chosen.after(live, live.copy(side = "CT")))
        assertEquals(Selection(), chosen.after(live, MatchState()))
    }

    private fun realMap(folder: String): MapData =
        parseMap(File("../../lineups/$folder/map.json").readText(), folder)

    @Test
    fun readsEveryRealMap() {
        val folders = File("../../lineups").listFiles().orEmpty().filter { it.isDirectory }
        assertTrue(folders.isNotEmpty())
        for (folder in folders) {
            val map = realMap(folder.name)
            assertEquals(folder.name, map.map.substringAfter('_'))
            for (lineup in map.lineups) {
                assertNotNull(lineup.id, lineup.setposCommand())
                assertTrue(lineup.id, File("../../lineups", lineup.images.aim).isFile)
                assertTrue(lineup.id, lineup.target.length <= MAX_TARGET)
            }
            for (execute in map.executes) {
                val board = Board(map, execute.side)
                assertEquals(execute.lineups, board.lineupsOf(execute).map { it.id })
            }
        }
    }

    @Test
    fun readsTheRealMirageFile() {
        val mirage = realMap("mirage")
        val numbers = mirage.sides.getValue("T").spawns.map { it.number }
        assertEquals((1..17).toList(), numbers)
    }
}
