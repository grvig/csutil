package io.github.grvig.cs2companion

import android.content.Context
import androidx.core.content.edit
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow

/** What the player chose on this phone. */
data class Options(
    val hideMissing: Boolean = true,
    val practice: Boolean = false,
    val favourites: Set<String> = emptySet(),
    val tested: Set<String> = emptySet(),
) {
    fun withFavourite(id: String, chosen: Boolean): Options {
        if (chosen) {
            return copy(favourites = favourites + id)
        }
        return copy(favourites = favourites - id)
    }

    fun withTested(key: String, works: Boolean): Options {
        if (works) {
            return copy(tested = tested + key)
        }
        return copy(tested = tested - key)
    }
}

/** Keeps the options after the app is closed. */
class OptionStore(context: Context) {
    private val preferences = context.getSharedPreferences("options", Context.MODE_PRIVATE)
    private val current = MutableStateFlow(load())

    val options: StateFlow<Options> = current.asStateFlow()

    fun save(options: Options) {
        current.value = options
        preferences.edit {
            putBoolean("hideMissing", options.hideMissing)
            putBoolean("practice", options.practice)
            putStringSet("favourites", options.favourites)
            putStringSet("tested", options.tested)
        }
    }

    private fun load(): Options =
        Options(
            hideMissing = preferences.getBoolean("hideMissing", true),
            practice = preferences.getBoolean("practice", false),
            favourites = preferences.getStringSet("favourites", null).orEmpty().toSet(),
            tested = preferences.getStringSet("tested", null).orEmpty().toSet(),
        )
}
