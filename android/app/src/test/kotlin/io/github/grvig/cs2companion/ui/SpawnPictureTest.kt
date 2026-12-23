package io.github.grvig.cs2companion.ui

import io.github.grvig.cs2companion.lineups.Spawn
import org.junit.Assert.assertEquals
import org.junit.Test

class SpawnPictureTest {
    // One north of the other, both facing west.
    private val tall = listOf(Spawn(1, 0f, 300f, 180f, 0), Spawn(2, 0f, 0f, 180f, 0))

    @Test
    fun staysNorthUpOnATallScreen() {
        assertEquals(tall, turnedToFit(tall, width = 300f, height = 600f))
    }

    @Test
    fun putsWestUpOnAWideScreen() {
        val (first, second) = turnedToFit(tall, width = 600f, height = 300f)
        assertEquals(300f, first.x - second.x)
        assertEquals(0f, first.y - second.y)
        assertEquals(90f, first.yaw)
    }
}
