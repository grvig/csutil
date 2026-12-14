package io.github.grvig.cs2companion.live

import org.junit.Assert.assertEquals
import org.junit.Test

class AddressesToTryTest {
    private val old = LaptopAddress("192.168.0.9", DEFAULT_PORT)
    private val new = LaptopAddress("192.168.0.20", DEFAULT_PORT)
    private val other = LaptopAddress("192.168.0.33", DEFAULT_PORT)
    private val found = listOf(Laptop("mine", listOf(new)), Laptop("roommate", listOf(other)))

    @Test
    fun triesEveryLaptopTheFirstTime() {
        val expected = listOf(SavedLaptop(new, "mine"), SavedLaptop(other, "roommate"))
        assertEquals(expected, addressesToTry(null, found))
    }

    @Test
    fun followsTheSavedLaptopToANewAddress() {
        val saved = SavedLaptop(old, "mine")
        assertEquals(listOf(saved, SavedLaptop(new, "mine")), addressesToTry(saved, found))
    }

    @Test
    fun keepsToATypedAddress() {
        val typed = SavedLaptop(old, null)
        assertEquals(listOf(typed), addressesToTry(typed, found))
    }
}
