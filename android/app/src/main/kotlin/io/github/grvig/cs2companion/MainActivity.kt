package io.github.grvig.cs2companion

import android.app.Application
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.viewModels
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import io.github.grvig.cs2companion.lineups.Board
import io.github.grvig.cs2companion.lineups.Selection
import io.github.grvig.cs2companion.lineups.after
import io.github.grvig.cs2companion.lineups.allBoards
import io.github.grvig.cs2companion.lineups.boardFor
import io.github.grvig.cs2companion.lineups.forMatch
import io.github.grvig.cs2companion.lineups.isPostPlant
import io.github.grvig.cs2companion.lineups.loadMaps
import io.github.grvig.cs2companion.lineups.onlyVerified
import io.github.grvig.cs2companion.live.LaptopLink
import io.github.grvig.cs2companion.live.MatchState
import io.github.grvig.cs2companion.ui.AppScreen
import io.github.grvig.cs2companion.ui.AppTheme
import kotlinx.coroutines.launch

/** Keeps the connection and the chosen lineup when the phone is rotated. */
class MainViewModel(application: Application) : AndroidViewModel(application) {
    val link = LaptopLink(application)
    val optionStore = OptionStore(application)
    val practiceLog = PracticeLog(application)

    private val maps = loadMaps(application.assets)
    private val verifiedBoards = allBoards(maps.map { it.onlyVerified() })
    private val everyBoard = allBoards(maps)

    var selection by mutableStateOf(Selection())
        private set

    /** A map picked by hand. It is dropped when the match moves to another map or side. */
    var pickedBoard by mutableStateOf<Board?>(null)
        private set

    init {
        viewModelScope.launch {
            var previous = link.match.value
            link.match.collect { next ->
                selection = selection.after(previous, next, hasPostPlant(next))
                if (next.map != previous.map || next.side != previous.side) {
                    pickedBoard = null
                }
                previous = next
            }
        }
    }

    /** Practice mode also shows unverified lineups, so they can be tested in the game. */
    fun boards(options: Options): List<Board> {
        if (options.practice) {
            return everyBoard
        }
        return verifiedBoards
    }

    private fun hasPostPlant(match: MatchState): Boolean {
        val options = optionStore.options.value
        val lineups = boardFor(match, boards(options))?.lineups.orEmpty()
        return lineups.forMatch(match, options.hideMissing).isPostPlant()
    }

    fun select(choice: Selection) {
        selection = choice
    }

    /** Starts over when practice mode changes, because that changes what can be shown. */
    fun saveOptions(options: Options) {
        if (options.practice != optionStore.options.value.practice) {
            pickedBoard = null
            selection = Selection()
        }
        optionStore.save(options)
    }

    fun pickBoard(board: Board) {
        pickedBoard = board
        selection = Selection()
    }
}

class MainActivity : ComponentActivity() {
    private val viewModel: MainViewModel by viewModels()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val dark = SystemBarStyle.dark(getColor(R.color.background))
        enableEdgeToEdge(statusBarStyle = dark, navigationBarStyle = dark)
        setContent {
            AppTheme {
                AppScreen(viewModel)
            }
        }
    }
}
