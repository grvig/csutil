package io.github.grvig.cs2companion

import org.junit.Assert.assertEquals
import org.junit.Test

class ThrowsTest {
    @Test
    fun countsWhatLanded() {
        val throws = Throws() + true + false + true
        assertEquals(2, throws.landed)
        assertEquals(3, throws.results.size)
        assertEquals(Throws() + true + false, throws.withoutLast())
        assertEquals(Throws(), Throws().withoutLast())
    }

    @Test
    fun survivesBeingSaved() {
        val throws = Throws() + true + false + false
        assertEquals("100", throws.toText())
        assertEquals(throws, Throws.parse(throws.toText()))
        assertEquals(Throws(), Throws.parse(""))
    }

    @Test
    fun forgetsOldThrows() {
        var throws = Throws() + true
        repeat(Throws.MAX_THROWS) { throws += false }
        assertEquals(Throws.MAX_THROWS, throws.results.size)
        assertEquals(0, throws.landed)
    }
}
