package io.github.grvig.cs2companion.ui

import io.github.grvig.cs2companion.Throws
import io.github.grvig.cs2companion.lineups.Execute
import io.github.grvig.cs2companion.lineups.Lineup
import io.github.grvig.cs2companion.lineups.LineupImages
import io.github.grvig.cs2companion.lineups.Selection
import org.junit.Assert.assertEquals
import org.junit.Test

class LabelsTest {
    private val images = LineupImages("stand", "aim")
    private val fromSpawn =
        Lineup("a", "T", "smoke", "Window", 7, "jump", "left", "", images, false)

    @Test
    fun rowShowsPracticeOnceThereIsSome() {
        assertEquals("Jump throw", rowDetail(fromSpawn, null))
        assertEquals("Jump throw", rowDetail(fromSpawn, Throws()))
        assertEquals("1 of 2 landed", rowDetail(fromSpawn, Throws(listOf(true, false))))
    }

    @Test
    fun saysOnlyWhatIsKnownAboutTheSelection() {
        assertEquals("", selectionDetail(Selection()))
        assertEquals("Spawn 7", selectionDetail(Selection(spawn = 7)))
        val execute = Execute("A hit", "T", listOf("one", "two"))
        assertEquals("A hit, spawn 7", selectionDetail(Selection(spawn = 7, execute = execute)))
    }

    @Test
    fun leavesOutTheSpawnForALineupFromElsewhere() {
        assertEquals("Spawn 7, untested", selectionDetail(Selection(7, fromSpawn)))
        assertEquals("Untested", selectionDetail(Selection(7, fromSpawn.copy(spawn = null))))
    }
}
