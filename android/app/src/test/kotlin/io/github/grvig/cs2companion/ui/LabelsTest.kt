package io.github.grvig.cs2companion.ui

import io.github.grvig.cs2companion.lineups.Execute
import io.github.grvig.cs2companion.lineups.Selection
import org.junit.Assert.assertEquals
import org.junit.Test

class LabelsTest {
    @Test
    fun saysOnlyWhatIsKnownAboutTheSelection() {
        assertEquals("", selectionDetail(Selection()))
        assertEquals("Spawn 7", selectionDetail(Selection(spawn = 7)))
        val execute = Execute("A hit", "T", listOf("one", "two"))
        assertEquals("A hit, spawn 7", selectionDetail(Selection(spawn = 7, execute = execute)))
    }
}
