package io.github.grvig.cs2companion.own

private const val NUMBER = """(-?\d+(?:\.\d+)?)"""
private val GETPOS = Regex(
    """setpos(?:_exact)?\s+$NUMBER\s+$NUMBER\s+$NUMBER\s*;\s*""" +
        """setang(?:_exact)?\s+$NUMBER\s+$NUMBER""",
)

data class Getpos(val position: List<Double>, val angle: List<Double>)

/** Reads the line CS2 prints for getpos. Returns null for anything else. */
fun parseGetpos(text: String): Getpos? {
    val match = GETPOS.find(text) ?: return null
    val numbers = match.groupValues.drop(1).map { it.toDouble() }
    return Getpos(numbers.take(3), numbers.drop(3))
}
