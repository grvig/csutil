package io.github.grvig.cs2companion

import org.junit.Assert.assertEquals
import org.junit.Test

class OptionsTest {
    @Test
    fun favouritesAreAddedAndRemoved() {
        val one = Options().withFavourite("window", chosen = true)
        val two = one.withFavourite("stairs", chosen = true)
        assertEquals(setOf("window", "stairs"), two.favourites)
        assertEquals(setOf("stairs"), two.withFavourite("window", chosen = false).favourites)
        assertEquals(one, one.withFavourite("window", chosen = true))
    }
}
