package io.github.grvig.cs2companion

import android.content.Context
import androidx.core.content.edit
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow

/** The last throws of one lineup, oldest first. True means it landed. */
data class Throws(val results: List<Boolean> = emptyList()) {
    val landed: Int
        get() = results.count { it }

    operator fun plus(landed: Boolean): Throws = Throws((results + landed).takeLast(MAX_THROWS))

    fun withoutLast(): Throws = Throws(results.dropLast(1))

    fun toText(): String =
        results.joinToString("") { landed ->
            if (landed) {
                "1"
            } else {
                "0"
            }
        }

    companion object {
        // Old throws say little about how well a lineup goes now.
        const val MAX_THROWS = 50

        fun parse(text: String): Throws = Throws(text.map { it == '1' })
    }
}

/** Remembers how practice throws went, by lineup id. */
class PracticeLog(context: Context) {
    private val preferences = context.getSharedPreferences("practice", Context.MODE_PRIVATE)
    private val log = MutableStateFlow(load())

    val throws: StateFlow<Map<String, Throws>> = log.asStateFlow()

    fun save(id: String, throws: Throws) {
        log.value += id to throws
        preferences.edit { putString(id, throws.toText()) }
    }

    fun delete(id: String) {
        log.value -= id
        preferences.edit { remove(id) }
    }

    private fun load(): Map<String, Throws> =
        preferences.all.mapValues { (_, text) -> Throws.parse(text.toString()) }
}
