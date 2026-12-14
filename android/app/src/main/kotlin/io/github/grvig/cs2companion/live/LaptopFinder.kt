package io.github.grvig.cs2companion.live

import android.content.Context
import android.net.nsd.NsdManager
import android.net.nsd.NsdServiceInfo
import android.net.wifi.WifiManager
import android.os.Build
import androidx.annotation.RequiresApi
import java.net.Inet4Address
import java.net.InetAddress
import java.util.concurrent.ConcurrentHashMap
import kotlinx.coroutines.channels.awaitClose
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.callbackFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

private const val SERVICE_TYPE = "_cs2companion._tcp"

data class Laptop(val name: String, val addresses: List<LaptopAddress>)

/** Looks for laptops on the local network for as long as the flow is collected. */
class LaptopFinder(private val context: Context) {
    private val nsd = context.getSystemService(NsdManager::class.java)

    fun search(): Flow<List<Laptop>> = callbackFlow {
        val laptops = MutableStateFlow(emptyMap<String, Laptop>())
        launch { laptops.collect { send(it.values.toList()) } }

        fun add(service: NsdServiceInfo, hosts: List<InetAddress>) {
            val addresses = hosts.filterIsInstance<Inet4Address>()
                .mapNotNull { parseAddress("${it.hostAddress}:${service.port}") }
            val laptop = Laptop(service.serviceName, addresses)
            laptops.update { it + (laptop.name to laptop) }
        }

        val watchers = ConcurrentHashMap<String, NsdManager.ServiceInfoCallback>()
        val discovery = object : DiscoveryCallback() {
            override fun onServiceFound(service: NsdServiceInfo) {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.UPSIDE_DOWN_CAKE) {
                    watchers.computeIfAbsent(service.serviceName) { watch(service, ::add) }
                } else {
                    resolve(service, ::add)
                }
            }

            override fun onServiceLost(service: NsdServiceInfo) {
                laptops.update { it - service.serviceName }
            }
        }
        val multicast = allowMulticast()
        nsd.discoverServices(SERVICE_TYPE, NsdManager.PROTOCOL_DNS_SD, discovery)
        awaitClose {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.UPSIDE_DOWN_CAKE) {
                watchers.values.forEach(nsd::unregisterServiceInfoCallback)
            }
            if (!discovery.ended) {
                nsd.stopServiceDiscovery(discovery)
            }
            multicast?.release()
        }
    }

    @RequiresApi(Build.VERSION_CODES.UPSIDE_DOWN_CAKE)
    private fun watch(
        service: NsdServiceInfo,
        add: (NsdServiceInfo, List<InetAddress>) -> Unit,
    ): NsdManager.ServiceInfoCallback {
        val callback = object : NsdManager.ServiceInfoCallback {
            override fun onServiceUpdated(serviceInfo: NsdServiceInfo) {
                add(serviceInfo, serviceInfo.hostAddresses)
            }

            override fun onServiceLost() = Unit

            override fun onServiceInfoCallbackRegistrationFailed(errorCode: Int) = Unit

            override fun onServiceInfoCallbackUnregistered() = Unit
        }
        nsd.registerServiceInfoCallback(service, context.mainExecutor, callback)
        return callback
    }

    // The replacement for these calls needs Android 14.
    @Suppress("DEPRECATION")
    private fun resolve(
        service: NsdServiceInfo,
        add: (NsdServiceInfo, List<InetAddress>) -> Unit,
    ) {
        val listener = object : NsdManager.ResolveListener {
            override fun onServiceResolved(serviceInfo: NsdServiceInfo) {
                add(serviceInfo, listOf(serviceInfo.host))
            }

            override fun onResolveFailed(serviceInfo: NsdServiceInfo, errorCode: Int) = Unit
        }
        nsd.resolveService(service, listener)
    }

    /** Older Android versions drop discovery packets unless an app holds this lock. */
    private fun allowMulticast(): WifiManager.MulticastLock? {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.UPSIDE_DOWN_CAKE) {
            return null
        }
        val wifi = context.applicationContext.getSystemService(WifiManager::class.java)
        val lock = wifi.createMulticastLock(SERVICE_TYPE)
        lock.acquire()
        return lock
    }
}

private abstract class DiscoveryCallback : NsdManager.DiscoveryListener {
    /** Stopping a search that already ended would throw. */
    @Volatile
    var ended = false

    override fun onDiscoveryStarted(serviceType: String) = Unit

    override fun onDiscoveryStopped(serviceType: String) {
        ended = true
    }

    override fun onStartDiscoveryFailed(serviceType: String, errorCode: Int) {
        ended = true
    }

    override fun onStopDiscoveryFailed(serviceType: String, errorCode: Int) {
        ended = true
    }
}
