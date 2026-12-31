package io.github.grvig.cs2companion.own

import io.github.grvig.cs2companion.lineups.Board
import io.github.grvig.cs2companion.lineups.LineupImages
import io.github.grvig.cs2companion.lineups.MapData
import io.github.grvig.cs2companion.lineups.SideData
import io.github.grvig.cs2companion.lineups.Spawn
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Test

class DraftTest {
    private val side = SideData(null, listOf(Spawn(1, 0f, 0f, 0f, 0)))
    private val board = Board(MapData("de_fake", "Fake", mapOf("T" to side), emptyList()), "T")
    private val draft = Draft(
        board,
        target = " Window ",
        spawn = "1",
        getpos = "setpos 1 2 3;setang 4 5 0",
        instructions = "Fake.",
    )

    @Test
    fun saysWhatIsMissing() {
        assertEquals("Say where it lands.", Draft(board).problem())
        assertEquals("There is no spawn 9.", draft.copy(spawn = "9").problem())
        val wrongLine = draft.copy(getpos = "getpos")
        assertEquals("Paste the line CS2 prints for getpos.", wrongLine.problem())
        assertEquals("Add short instructions.", draft.copy(instructions = " ").problem())
        assertEquals("Pick a picture of where to stand.", draft.problem())
    }

    @Test
    fun becomesAnUnverifiedLineup() {
        val lineup = draft.toLineup("own-1", LineupImages("stand", "aim"))
        assertFalse(lineup.verified)
        assertEquals("Window", lineup.target)
        assertEquals(1, lineup.spawn)
        assertEquals(listOf(1.0, 2.0, 3.0), lineup.position)
        assertEquals(listOf(4.0, 5.0), lineup.angle)
        assertEquals("T", lineup.side)
        assertEquals(null, lineup.area)
    }

    @Test
    fun keepsThePartOfTheMap() {
        val lineup = draft.copy(area = "Mid").toLineup("own-1", LineupImages("stand", "aim"))
        assertEquals("Mid", lineup.area)
    }
}
