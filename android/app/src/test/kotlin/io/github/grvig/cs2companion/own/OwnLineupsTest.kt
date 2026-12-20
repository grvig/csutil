package io.github.grvig.cs2companion.own

import io.github.grvig.cs2companion.lineups.Lineup
import io.github.grvig.cs2companion.lineups.LineupImages
import io.github.grvig.cs2companion.lineups.MapData
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder

class OwnLineupsTest {
    @get:Rule
    val folder = TemporaryFolder()

    private val fake = OwnLineup(
        "de_fake",
        Lineup(
            id = "own-1",
            side = "T",
            grenade = "smoke",
            target = "Fake",
            spawn = null,
            throwType = "jump",
            click = "left",
            instructions = "Fake.",
            images = LineupImages("stand.jpg", "aim.jpg"),
            verified = false,
        ),
    )

    @Test
    fun keepsLineupsAfterARestart() {
        OwnLineups(folder.root).save(fake)
        assertEquals(listOf(fake), OwnLineups(folder.root).all.value)
    }

    @Test
    fun replacesTheOneWithTheSameId() {
        val own = OwnLineups(folder.root)
        val tested = fake.copy(lineup = fake.lineup.copy(verified = true))
        own.save(fake)
        own.save(tested)
        assertEquals(listOf(tested), own.all.value)
    }

    @Test
    fun deletesThePicturesToo() {
        val own = OwnLineups(folder.root)
        own.save(fake)
        own.picture("own-1", "aim").writeText("picture")
        own.delete("own-1")
        assertEquals(emptyList<OwnLineup>(), OwnLineups(folder.root).all.value)
        assertFalse(own.picture("own-1", "aim").exists())
    }

    @Test
    fun joinsTheLineupsOfTheSameMap() {
        val map = MapData("de_fake", "Fake", emptyMap(), emptyList())
        assertEquals(listOf(fake.lineup), map.withOwn(listOf(fake)).lineups)
        assertEquals(emptyList<Lineup>(), map.copy(map = "de_two").withOwn(listOf(fake)).lineups)
    }
}
