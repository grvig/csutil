package io.github.grvig.cs2companion.lineups

import io.github.grvig.cs2companion.live.MatchState
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class BoardTest {
    private val side = SideData("Window", emptyList())
    private val first = MapData("de_one", "One", mapOf("T" to side), emptyList())
    private val second = MapData("de_two", "Two", mapOf("T" to side, "CT" to side), emptyList())
    private val boards = allBoards(listOf(first, second))

    @Test
    fun followsTheMatch() {
        assertEquals(Board(second, "CT"), boardFor(MatchState("de_two", side = "CT"), boards))
    }

    @Test
    fun browsesTheFirstBoardWithoutAMatch() {
        assertEquals(Board(first, "T"), boardFor(MatchState(), boards))
    }

    @Test
    fun leavesOutSidesWithOnlySpawnData() {
        val onlySpawns = MapData("de_four", "Four", mapOf("T" to SideData(null, emptyList())), emptyList())
        assertEquals(emptyList<Board>(), allBoards(listOf(onlySpawns)))
    }

    @Test
    fun showsOnlyTheSpawnsCs2Uses() {
        val spawns = listOf(Spawn(1, 0f, 0f, 0f, 0), Spawn(11, 0f, 0f, 0f, 1))
        val map = MapData("de_five", "Five", mapOf("T" to SideData("Window", spawns)), emptyList())
        assertEquals(listOf(1), Board(map, "T").usedSpawns.map { it.number })
    }

    @Test
    fun hasNothingForOtherMapsAndSides() {
        assertNull(boardFor(MatchState("de_three", side = "T"), boards))
        assertNull(boardFor(MatchState("de_one", side = "CT"), boards))
        assertNull(boardFor(MatchState("de_one"), boards))
    }
}
