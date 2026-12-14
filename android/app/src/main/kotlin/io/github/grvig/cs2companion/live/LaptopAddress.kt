package io.github.grvig.cs2companion.live

import java.net.InetAddress

const val DEFAULT_PORT = 47801

private val addressPattern = Regex("""(\d{1,3}(?:\.\d{1,3}){3})(?::(\d{1,5}))?""")

/**
 * An address on the local network. Android cannot limit unencrypted traffic to local
 * addresses, so [parseAddress] is the only way to make one and refuses all others.
 */
@ConsistentCopyVisibility
data class LaptopAddress internal constructor(val host: String, val port: Int) {
    override fun toString(): String {
        if (port == DEFAULT_PORT) {
            return host
        }
        return "$host:$port"
    }
}

fun parseAddress(text: String): LaptopAddress? {
    val match = addressPattern.matchEntire(text.trim()) ?: return null
    val (host, portText) = match.destructured
    if (host.split(".").any { it.toInt() > 255 }) {
        return null
    }
    // Digits only, so this does not look anything up.
    val ip = InetAddress.getByName(host)
    if (!ip.isSiteLocalAddress && !ip.isLinkLocalAddress && !ip.isLoopbackAddress) {
        return null
    }
    val port = portText.ifEmpty { DEFAULT_PORT.toString() }.toInt()
    if (port !in 1..65535) {
        return null
    }
    return LaptopAddress(host, port)
}
