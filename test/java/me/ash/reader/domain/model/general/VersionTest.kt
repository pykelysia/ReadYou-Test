package me.ash.reader.domain.model.general

import org.junit.Assert
import org.junit.Test

class VersionTest {

    // --- Construction & toString ---

    @Test
    fun testParseFullVersion() {
        val version = Version("1.2.3")
        Assert.assertEquals("1.2.3", version.toString())
    }

    @Test
    fun testParseTwoParts() {
        val version = Version("1.2")
        Assert.assertEquals("1.2.0", version.toString())
    }

    @Test
    fun testParseSinglePart() {
        val version = Version("1")
        Assert.assertEquals("1.0.0", version.toString())
    }

    @Test
    fun testParseNull() {
        val version = Version(null)
        Assert.assertEquals("0.0.0", version.toString())
    }

    @Test
    fun testParseEmpty() {
        val version = Version("")
        Assert.assertEquals("0.0.0", version.toString())
    }

    @Test
    fun testParseInvalidString() {
        val version = Version("abc.def")
        Assert.assertEquals("0.0.0", version.toString())
    }

    @Test
    fun testDefaultConstructor() {
        val version = Version()
        Assert.assertEquals("0.0.0", version.toString())
    }

    @Test
    fun testParsePartialInvalid() {
        val version = Version("1.x.3")
        Assert.assertEquals("1.0.3", version.toString())
    }

    // --- compareTo ---

    @Test
    fun testCompareEqual() {
        Assert.assertTrue(Version("1.0.0") == Version("1.0.0"))
        Assert.assertEquals(0, Version("1.0.0").compareTo(Version("1.0.0")))
    }

    @Test
    fun testCompareMajorGreater() {
        Assert.assertTrue(Version("2.0.0") > Version("1.9.9"))
    }

    @Test
    fun testCompareMajorLess() {
        Assert.assertTrue(Version("1.0.0") < Version("2.0.0"))
    }

    @Test
    fun testCompareMinorGreater() {
        Assert.assertTrue(Version("1.2.0") > Version("1.1.9"))
    }

    @Test
    fun testCompareMinorLess() {
        Assert.assertTrue(Version("1.1.0") < Version("1.2.0"))
    }

    @Test
    fun testComparePointGreater() {
        Assert.assertTrue(Version("1.0.3") > Version("1.0.2"))
    }

    @Test
    fun testComparePointLess() {
        Assert.assertTrue(Version("1.0.1") < Version("1.0.2"))
    }

    // --- whetherNeedUpdate() ---

    @Test
    fun testNeedUpdateWhenNewerThanBoth() {
        val latest = Version("2.0.0")
        val current = Version("1.0.0")
        val skip = Version("1.5.0")
        Assert.assertTrue(latest.whetherNeedUpdate(current, skip))
    }

    @Test
    fun testNoUpdateWhenEqualToCurrent() {
        val latest = Version("1.0.0")
        val current = Version("1.0.0")
        val skip = Version("0.9.0")
        Assert.assertFalse(latest.whetherNeedUpdate(current, skip))
    }

    @Test
    fun testNoUpdateWhenEqualToSkip() {
        val latest = Version("1.5.0")
        val current = Version("1.0.0")
        val skip = Version("1.5.0")
        Assert.assertFalse(latest.whetherNeedUpdate(current, skip))
    }

    @Test
    fun testNoUpdateWhenOlderThanCurrent() {
        val latest = Version("0.9.0")
        val current = Version("1.0.0")
        val skip = Version("0.8.0")
        Assert.assertFalse(latest.whetherNeedUpdate(current, skip))
    }

    @Test
    fun testNeedUpdateWhenNewerThanCurrentAndOlderThanSkip() {
        val latest = Version("2.0.0")
        val current = Version("1.0.0")
        val skip = Version("3.0.0")
        Assert.assertTrue(latest.whetherNeedUpdate(current, skip))
    }

    // --- toVersion() ---

    @Test
    fun testToVersionExtension() {
        Assert.assertEquals("2.0.1", "2.0.1".toVersion().toString())
    }

    @Test
    fun testToVersionWithNull() {
        val s: String? = null
        Assert.assertEquals("0.0.0", s.toVersion().toString())
    }
}
