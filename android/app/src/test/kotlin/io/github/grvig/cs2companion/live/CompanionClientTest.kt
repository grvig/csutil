package io.github.grvig.cs2companion.live

import kotlinx.coroutines.flow.toList
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.withTimeout
import mockwebserver3.MockResponse
import mockwebserver3.MockWebServer
import okhttp3.Response
import okhttp3.WebSocket
import okhttp3.WebSocketListener
import org.junit.Assert.assertEquals
import org.junit.Test

private const val FREEZE_TIME = """{"map": "de_mirage", "mode": "competitive", "side": "T",
    "phase": "freezetime", "bomb": null, "grenades": {"smoke": 1}, "added_later": true}"""

class CompanionClientTest {
    @Test
    fun readsStatesUntilTheLaptopStops() = runBlocking {
        val laptop = object : WebSocketListener() {
            override fun onOpen(webSocket: WebSocket, response: Response) {
                webSocket.send("{}")
                webSocket.send(FREEZE_TIME)
                webSocket.close(1001, null)
            }
        }
        val server = MockWebServer()
        server.enqueue(MockResponse.Builder().webSocketUpgrade(laptop).build())
        server.start()
        val address = LaptopAddress("127.0.0.1", server.port)

        val states = withTimeout(5000) { CompanionClient().connect(address).toList() }

        val freezeTime = MatchState(
            map = "de_mirage",
            mode = "competitive",
            side = "T",
            phase = "freezetime",
            grenades = mapOf("smoke" to 1),
        )
        assertEquals(listOf(MatchState(), freezeTime), states)
        server.close()
    }

    @Test
    fun completesWhenNothingIsListening() = runBlocking {
        val server = MockWebServer()
        server.start()
        val address = LaptopAddress("127.0.0.1", server.port)
        server.close()
        val states = withTimeout(5000) { CompanionClient().connect(address).toList() }
        assertEquals(emptyList<MatchState>(), states)
    }
}
