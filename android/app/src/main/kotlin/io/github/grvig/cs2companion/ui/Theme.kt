package io.github.grvig.cs2companion.ui

import androidx.compose.material3.LocalContentColor
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Typography
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.DeviceFontFamilyName
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp

val Background = Color(0xFF141311)
val Surface = Color(0xFF22201C)
val Line = Color(0xFF4A463E)
val Ink = Color(0xFFF4F0E8)
val InkQuiet = Color(0xFFB5AFA2)
val TerroristSand = Color(0xFFEDB84C)
val CounterBlue = Color(0xFF8DBBEA)

private val condensed = DeviceFontFamilyName("sans-serif-condensed")
private val AppFont = FontFamily(
    Font(condensed, FontWeight.Normal),
    Font(condensed, FontWeight.Medium),
    Font(condensed, FontWeight.Bold),
)

private fun style(size: Int, weight: FontWeight): TextStyle =
    TextStyle(fontFamily = AppFont, fontSize = size.sp, fontWeight = weight)

private val typography = Typography(
    displaySmall = style(40, FontWeight.Bold),
    headlineMedium = style(30, FontWeight.Bold),
    headlineSmall = style(26, FontWeight.Bold),
    titleLarge = style(24, FontWeight.Bold),
    bodyLarge = style(20, FontWeight.Normal),
    bodyMedium = style(17, FontWeight.Normal),
    labelLarge = style(18, FontWeight.Medium),
)

private val colors = darkColorScheme(
    primary = TerroristSand,
    onPrimary = Background,
    secondaryContainer = Ink,
    onSecondaryContainer = Background,
    background = Background,
    onBackground = Ink,
    surface = Surface,
    onSurface = Ink,
    surfaceVariant = Line,
    onSurfaceVariant = InkQuiet,
    surfaceContainerHigh = Surface,
    surfaceContainerHighest = Line,
    outline = Line,
)

@Composable
fun AppTheme(content: @Composable () -> Unit) {
    MaterialTheme(colorScheme = colors, typography = typography) {
        CompositionLocalProvider(LocalContentColor provides Ink, content = content)
    }
}
