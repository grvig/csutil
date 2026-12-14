package io.github.grvig.cs2companion

import android.app.Application
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.viewModels
import androidx.lifecycle.AndroidViewModel
import io.github.grvig.cs2companion.live.LaptopLink
import io.github.grvig.cs2companion.ui.AppScreen
import io.github.grvig.cs2companion.ui.AppTheme

/** Keeps the connection and the chosen lineup when the phone is rotated. */
class MainViewModel(application: Application) : AndroidViewModel(application) {
    val link = LaptopLink(application)
}

class MainActivity : ComponentActivity() {
    private val viewModel: MainViewModel by viewModels()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val dark = SystemBarStyle.dark(getColor(R.color.background))
        enableEdgeToEdge(statusBarStyle = dark, navigationBarStyle = dark)
        setContent {
            AppTheme {
                AppScreen(viewModel.link)
            }
        }
    }
}
