package io.github.grvig.cs2companion

import android.content.Context
import androidx.core.content.edit
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow

/** What the player chose on this phone. */
data class Options(
    val hideMissing: Boolean = true,
    val favourites: Set<String> = emptySet(),
) {
    fun withFavourite(id: String, chosen: Boolean): Options {
        if (chosen) {
            return copy(favourites = favourites + id)
        }
        return copy(favourites = favourites - id)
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
            putStringSet("favourites", options.favourites)
        }
    }

    private fun load(): Options =
        Options(
            hideMissing = preferences.getBoolean("hideMissing", true),
            favourites = preferences.getStringSet("favourites", null).orEmpty().toSet(),
        )
}
