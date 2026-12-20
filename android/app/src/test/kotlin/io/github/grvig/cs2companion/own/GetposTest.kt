package io.github.grvig.cs2companion.own

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class GetposTest {
    @Test
    fun readsTheConsoleLine() {
        val getpos = parseGetpos("> setpos 1216.5 -211 -100.25;setang -12.25 170.0 0.000000")
        assertEquals(Getpos(listOf(1216.5, -211.0, -100.25), listOf(-12.25, 170.0)), getpos)
    }

    @Test
    fun readsTheExactVersion() {
        val getpos = parseGetpos("setpos_exact 1 2 3; setang_exact 4 5 0")
        assertEquals(Getpos(listOf(1.0, 2.0, 3.0), listOf(4.0, 5.0)), getpos)
    }

    @Test
    fun refusesOtherText() {
        assertNull(parseGetpos(""))
        assertNull(parseGetpos("setpos 1 2 3"))
        assertNull(parseGetpos("setpos a b c;setang 1 2 0"))
    }
}
