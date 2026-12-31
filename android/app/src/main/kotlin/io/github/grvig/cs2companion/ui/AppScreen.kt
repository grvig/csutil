package io.github.grvig.cs2companion.ui

import android.Manifest
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.provider.Settings
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalView
import androidx.core.content.ContextCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleResumeEffect
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.repeatOnLifecycle
import io.github.grvig.cs2companion.MainViewModel
import io.github.grvig.cs2companion.Throws
import io.github.grvig.cs2companion.lineups.Board
import io.github.grvig.cs2companion.lineups.Selection
import io.github.grvig.cs2companion.lineups.boardFor
import io.github.grvig.cs2companion.lineups.favouritesFirst
import io.github.grvig.cs2companion.lineups.forMatch
import io.github.grvig.cs2companion.lineups.nextUntested
import io.github.grvig.cs2companion.lineups.setposCommand
import io.github.grvig.cs2companion.lineups.verifyCommand
import io.github.grvig.cs2companion.live.LaptopLink
import io.github.grvig.cs2companion.live.MatchState
import io.github.grvig.cs2companion.own.shareText

@Composable
fun AppScreen(viewModel: MainViewModel) {
    val link = viewModel.link
    val match by link.match.collectAsStateWithLifecycle()
    val connected by link.connected.collectAsStateWithLifecycle()
    val options by viewModel.optionStore.options.collectAsStateWithLifecycle()
    val throws by viewModel.practiceLog.throws.collectAsStateWithLifecycle()
    var showConnection by rememberSaveable { mutableStateOf(false) }
    val view = LocalView.current
    val context = LocalContext.current
    val ownLineups by viewModel.own.all.collectAsStateWithLifecycle()
    val boards = remember(options.practice, options.tested, ownLineups) {
        viewModel.boards(options, ownLineups)
    }
    val matchBoard = boardFor(match, boards)
    // Picking the board of the running match is the same as not picking one.
    val picked =
        viewModel.pickedBoard
            ?.let { picked -> boards.find { it.isSameAs(picked) } }
            ?.takeUnless { matchBoard != null && it.isSameAs(matchBoard) }
    val board = picked ?: matchBoard

    SideEffect { view.keepScreenOn = match.map != null }
    val allowed = rememberNetworkPermission()
    RunWhileVisible(link, allowed)

    val draft = viewModel.draft
    if (draft != null) {
        Box(Modifier.fillMaxSize().background(Background).safeDrawingPadding()) {
            AddLineupScreen(
                draft,
                viewModel.everySide,
                failed = viewModel.draftFailed,
                onChange = { viewModel.draft = it },
                onSave = { viewModel.saveDraft(draft) },
                onClose = { viewModel.draft = null },
            )
        }
        return
    }

    Column(Modifier.fillMaxSize().background(Background).safeDrawingPadding()) {
        StatusBar(
            side = board?.side ?: match.side,
            title = board?.map?.name ?: mapLabel(match.map.orEmpty()),
            detail = detailLabel(match, browsing = picked != null),
            boards = boards,
            onPickBoard = viewModel::pickBoard,
            connection = connectionLabel(connected, allowed),
            connected = connected,
            onConnectionClick = {
                if (allowed) {
                    showConnection = true
                } else {
                    openAppSettings(context)
                }
            },
        )
        if (board == null) {
            Message(nothingToShow(match, boards))
        } else {
            var lineups = board.lineups
            var shownThrows = emptyMap<String, Throws>()
            if (options.practice) {
                shownThrows = throws
            }
            if (picked == null && !options.practice) {
                lineups = lineups.forMatch(match, options.hideMissing)
            }
            BoardView(
                board,
                lineups.favouritesFirst(options.favourites),
                options.favourites,
                shownThrows,
                viewModel.selection,
                onSelect = viewModel::select,
                onFavourite = { id, chosen ->
                    viewModel.optionStore.save(options.withFavourite(id, chosen))
                },
                practice = { lineup ->
                    if (options.practice) {
                        val next = lineups.nextUntested(lineup)
                        var onNext: (() -> Unit)? = null
                        if (next != null) {
                            onNext = { viewModel.select(Selection(next.spawn, next)) }
                        }
                        PracticeBar(
                            lineup.setposCommand(),
                            throws[lineup.id] ?: Throws(),
                            works = viewModel.worksHere(lineup),
                            onChange = { viewModel.practiceLog.save(lineup.id, it) },
                            onWorks = { viewModel.setVerified(lineup, it) },
                            onNext = onNext,
                        )
                        if (ownLineups.any { it.lineup.id == lineup.id }) {
                            OwnLineupBar(
                                lineup,
                                onShare = { viewModel.shareOwn(context, lineup) },
                                onDelete = { viewModel.deleteOwn(lineup) },
                            )
                        }
                    }
                },
            )
        }
    }
    if (showConnection) {
        val saved by link.saved.collectAsStateWithLifecycle()
        val found by link.found.collectAsStateWithLifecycle()
        val tested = viewModel.testedOnlyHere(options)
        ConnectionDialog(
            saved = saved,
            found = found,
            options = options,
            tested = tested,
            onOptions = viewModel::saveOptions,
            onUse = {
                link.use(it)
                showConnection = false
            },
            onAddLineup = {
                showConnection = false
                viewModel.startDraft(board)
            },
            onShareTested = { shareText(context, verifyCommand(tested)) },
            onDismiss = { showConnection = false },
        )
    }
}

private fun nothingToShow(match: MatchState, boards: List<Board>): String {
    val board = boards.find { it.map.map == match.map }
    if (board == null) {
        return "${mapLabel(match.map.orEmpty())} is not supported yet."
    }
    if (match.side == null) {
        return "Waiting for your side."
    }
    return "No ${board.map.name} ${match.side} lineups yet."
}

private fun connectionLabel(connected: Boolean, allowed: Boolean): String {
    if (!allowed) {
        return "No network access"
    }
    if (connected) {
        return "Laptop"
    }
    return "Laptop not connected"
}

/** Connects while the app is on screen, and again when the permission changes. */
@Composable
private fun RunWhileVisible(link: LaptopLink, allowed: Boolean) {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    LaunchedEffect(link, allowed) {
        if (allowed) {
            lifecycle.repeatOnLifecycle(Lifecycle.State.STARTED) { link.run() }
        }
    }
}

/** Android 17 asks before an app may reach the local network. */
@Composable
private fun rememberNetworkPermission(): Boolean {
    if (Build.VERSION.SDK_INT < Build.VERSION_CODES.CINNAMON_BUN) {
        return true
    }
    val permission = Manifest.permission.ACCESS_LOCAL_NETWORK
    val context = LocalContext.current
    val request = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestPermission(),
    ) {}
    var allowed by remember { mutableStateOf(false) }
    var asked by rememberSaveable { mutableStateOf(false) }
    // Also runs after the prompt closes and after a visit to the settings.
    LifecycleResumeEffect(Unit) {
        val granted = ContextCompat.checkSelfPermission(context, permission)
        allowed = granted == PackageManager.PERMISSION_GRANTED
        if (!allowed && !asked) {
            asked = true
            request.launch(permission)
        }
        onPauseOrDispose {}
    }
    return allowed
}

private fun openAppSettings(context: Context) {
    val app = Uri.fromParts("package", context.packageName, null)
    context.startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, app))
}
