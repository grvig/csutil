package io.github.grvig.cs2companion

import android.app.Application
import android.content.Context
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
import io.github.grvig.cs2companion.lineups.Lineup
import io.github.grvig.cs2companion.lineups.LineupImages
import io.github.grvig.cs2companion.lineups.Selection
import io.github.grvig.cs2companion.lineups.after
import io.github.grvig.cs2companion.lineups.allBoards
import io.github.grvig.cs2companion.lineups.boardFor
import io.github.grvig.cs2companion.lineups.forMatch
import io.github.grvig.cs2companion.lineups.isPostPlant
import io.github.grvig.cs2companion.lineups.loadMaps
import io.github.grvig.cs2companion.lineups.onlyVerified
import io.github.grvig.cs2companion.lineups.testKey
import io.github.grvig.cs2companion.lineups.testedOnlyHere
import io.github.grvig.cs2companion.lineups.withTested
import io.github.grvig.cs2companion.live.LaptopLink
import io.github.grvig.cs2companion.live.MatchState
import io.github.grvig.cs2companion.own.Draft
import io.github.grvig.cs2companion.own.OwnLineup
import io.github.grvig.cs2companion.own.OwnLineups
import io.github.grvig.cs2companion.own.copyPicture
import io.github.grvig.cs2companion.own.shareZip
import io.github.grvig.cs2companion.own.withOwn
import io.github.grvig.cs2companion.ui.AppScreen
import io.github.grvig.cs2companion.ui.AppTheme
import java.io.IOException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

/** Keeps the connection and the chosen lineup when the phone is rotated. */
class MainViewModel(application: Application) : AndroidViewModel(application) {
    val link = LaptopLink(application)
    val optionStore = OptionStore(application)
    val practiceLog = PracticeLog(application)

    val own = OwnLineups(application.filesDir.resolve("own"))
    private val maps = loadMaps(application.assets)

    /** A new lineup can be for any side, also one without lineups yet. */
    val everySide = maps.flatMap { map -> map.sides.keys.map { Board(map, it) } }

    /** The new lineup being filled in, or null when the form is closed. */
    var draft by mutableStateOf<Draft?>(null)

    var draftFailed by mutableStateOf(false)
        private set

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
    fun boards(options: Options, ownLineups: List<OwnLineup>): List<Board> {
        val complete = maps.map { it.withTested(options.tested).withOwn(ownLineups) }
        if (options.practice) {
            return allBoards(complete)
        }
        return allBoards(complete.map { it.onlyVerified() })
    }

    private fun hasPostPlant(match: MatchState): Boolean {
        val options = optionStore.options.value
        val lineups = boardFor(match, boards(options, own.all.value))?.lineups.orEmpty()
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

    /** Starts with the map on screen, or the one being played if it has no lineups yet. */
    fun startDraft(shown: Board?) {
        val board = shown ?: boardFor(link.match.value, everySide) ?: everySide.first()
        draftFailed = false
        draft = Draft(everySide.first { it.isSameAs(board) })
    }

    /** Opens the new lineup in practice mode, because it still has to be tested. */
    fun saveDraft(draft: Draft) {
        val stand = draft.stand ?: return
        val aim = draft.aim ?: return
        val id = "own-${System.currentTimeMillis()}"
        // Closed right away, so a second tap cannot save it twice.
        this.draft = null
        val images = LineupImages(own.picture(id, "stand").path, own.picture(id, "aim").path)
        viewModelScope.launch {
            try {
                val resolver = getApplication<Application>().contentResolver
                copyPicture(resolver, stand, own.picture(id, "stand"))
                copyPicture(resolver, aim, own.picture(id, "aim"))
            } catch (_: IOException) {
                own.delete(id)
                this@MainViewModel.draft = draft
                draftFailed = true
                return@launch
            }
            val lineup = draft.toLineup(id, images)
            own.save(OwnLineup(draft.board.map.map, lineup))
            saveOptions(optionStore.options.value.copy(practice = true))
            pickBoard(draft.board)
            selection = Selection(lineup.spawn, lineup)
        }
    }

    /** Null for a lineup that was tested for everyone, which cannot be changed here. */
    fun worksHere(lineup: Lineup): Boolean? {
        val known = maps.flatMap { it.lineups }.find { it.id == lineup.id }
        if (known?.verified == true) {
            return null
        }
        return lineup.verified
    }

    fun testedOnlyHere(options: Options): List<String> = maps.testedOnlyHere(options.tested)

    /** Counts on this phone only. For everyone, a lineup is marked in the lineups folder. */
    fun setVerified(lineup: Lineup, verified: Boolean) {
        val changed = lineup.copy(verified = verified)
        val saved = own.all.value.find { it.lineup.id == lineup.id }
        if (saved == null) {
            val options = optionStore.options.value
            optionStore.save(options.withTested(lineup.testKey, verified))
        } else {
            own.save(saved.copy(lineup = changed))
        }
        selection = selection.copy(lineup = changed)
    }

    /** Shares the lineup as a zip, which lineup_tools.add_own adds on the laptop. */
    fun shareOwn(context: Context, lineup: Lineup) {
        val zip = context.cacheDir.resolve("shared/${lineup.id}.zip")
        viewModelScope.launch {
            withContext(Dispatchers.IO) { own.export(lineup.id, zip) }
            shareZip(context, zip)
        }
    }

    fun deleteOwn(lineup: Lineup) {
        selection = Selection()
        own.delete(lineup.id)
        practiceLog.delete(lineup.id)
        optionStore.save(optionStore.options.value.withFavourite(lineup.id, chosen = false))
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
