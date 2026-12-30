package io.github.grvig.cs2companion.own

import android.content.Context
import android.content.Intent
import androidx.core.content.FileProvider
import java.io.File

/** Lets the app that receives a shared zip read it. Android advises a subclass. */
class SharedFiles : FileProvider()

fun shareText(context: Context, text: String) {
    val send = Intent(Intent.ACTION_SEND)
    send.type = "text/plain"
    send.putExtra(Intent.EXTRA_TEXT, text)
    context.startActivity(Intent.createChooser(send, null))
}

/** Opens the share sheet for a zip in the shared folder of the cache. */
fun shareZip(context: Context, zip: File) {
    val uri = FileProvider.getUriForFile(context, "${context.packageName}.files", zip)
    val send = Intent(Intent.ACTION_SEND)
    send.type = "application/zip"
    send.putExtra(Intent.EXTRA_STREAM, uri)
    send.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
    context.startActivity(Intent.createChooser(send, null))
}
