package io.github.grvig.cs2companion.live

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class LaptopAddressTest {
    @Test
    fun acceptsLocalAddresses() {
        assertEquals(LaptopAddress("192.168.0.9", DEFAULT_PORT), parseAddress(" 192.168.0.9 "))
        assertEquals(LaptopAddress("10.0.2.2", 5000), parseAddress("10.0.2.2:5000"))
        assertEquals("10.0.2.2:5000", parseAddress("10.0.2.2:5000").toString())
        assertEquals("172.20.10.2", parseAddress("172.20.10.2").toString())
    }

    @Test
    fun refusesAnythingElse() {
        val refused = listOf(
            "",
            "8.8.8.8",
            "172.32.0.1",
            "example.com",
            "192.168.0",
            "192.168.0.999",
            "192.168.0.9:0",
            "192.168.0.9:70000",
            "192.168.0.9/path",
        )
        for (text in refused) {
            assertNull(text, parseAddress(text))
        }
    }
}
