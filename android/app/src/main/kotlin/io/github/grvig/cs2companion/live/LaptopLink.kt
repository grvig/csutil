package io.github.grvig.cs2companion.live

import android.content.Context
import androidx.core.content.edit
import kotlin.time.Duration.Companion.seconds
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.launch

private val RETRY_DELAY = 1.seconds

// A short network drop should not take the lineup off the screen.
private val KEEP_MATCH_FOR = 60.seconds

/** The laptop used last. The name is missing when the address was typed. */
data class SavedLaptop(val address: LaptopAddress, val name: String?)

/** Addresses worth trying. A saved laptop is never swapped for someone else's. */
fun addressesToTry(saved: SavedLaptop?, found: List<Laptop>): List<SavedLaptop> {
    if (saved == null) {
        return found.flatMap { it.saved() }
    }
    val sameLaptop = found.filter { it.name == saved.name }.flatMap { it.saved() }
    return (listOf(saved) + sameLaptop).distinct()
}

private fun Laptop.saved(): List<SavedLaptop> = addresses.map { SavedLaptop(it, name) }

/** Keeps the phone connected to the laptop and holds the last state it sent. */
class LaptopLink(context: Context) {
    private val preferences = context.getSharedPreferences("laptop", Context.MODE_PRIVATE)
    private val finder = LaptopFinder(context)
    private val client = CompanionClient()

    private val savedLaptop = MutableStateFlow(load())

    // Goes up when a laptop is chosen by hand, which restarts the connection.
    private val choices = MutableStateFlow(0)
    private val foundLaptops = MutableStateFlow(emptyList<Laptop>())
    private val isConnected = MutableStateFlow(false)
    private val matchState = MutableStateFlow(MatchState())

    val saved: StateFlow<SavedLaptop?> = savedLaptop.asStateFlow()
    val found: StateFlow<List<Laptop>> = foundLaptops.asStateFlow()
    val connected: StateFlow<Boolean> = isConnected.asStateFlow()
    val match: StateFlow<MatchState> = matchState.asStateFlow()

    /** Runs until cancelled. */
    suspend fun run(): Unit = coroutineScope {
        launch { finder.search().collect { foundLaptops.value = it } }
        launch {
            isConnected.collectLatest { connected ->
                if (!connected) {
                    delay(KEEP_MATCH_FOR)
                    matchState.value = MatchState()
                }
            }
        }
        choices.collectLatest {
            while (true) {
                for (laptop in addressesToTry(savedLaptop.value, foundLaptops.value)) {
                    follow(laptop)
                }
                delay(RETRY_DELAY)
            }
        }
    }

    private suspend fun follow(laptop: SavedLaptop) {
        try {
            client.connect(laptop.address).collect { state ->
                matchState.value = state
                isConnected.value = true
                save(laptop)
            }
        } finally {
            isConnected.value = false
        }
    }

    fun use(laptop: SavedLaptop) {
        save(laptop)
        choices.value += 1
    }

    private fun save(laptop: SavedLaptop) {
        if (savedLaptop.value == laptop) {
            return
        }
        savedLaptop.value = laptop
        preferences.edit {
            putString("address", laptop.address.toString())
            putString("name", laptop.name)
        }
    }

    private fun load(): SavedLaptop? {
        val address = parseAddress(preferences.getString("address", null).orEmpty())
        if (address == null) {
            return null
        }
        return SavedLaptop(address, preferences.getString("name", null))
    }
}
