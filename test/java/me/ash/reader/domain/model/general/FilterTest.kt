package me.ash.reader.domain.model.general

import org.junit.Assert
import org.junit.Test

class FilterTest {

    // --- isStarred() ---

    @Test
    fun testStarredIsStarred() {
        Assert.assertTrue(Filter.Starred.isStarred())
    }

    @Test
    fun testUnreadIsNotStarred() {
        Assert.assertFalse(Filter.Unread.isStarred())
    }

    @Test
    fun testAllIsNotStarred() {
        Assert.assertFalse(Filter.All.isStarred())
    }

    // --- isUnread() ---

    @Test
    fun testUnreadIsUnread() {
        Assert.assertTrue(Filter.Unread.isUnread())
    }

    @Test
    fun testStarredIsNotUnread() {
        Assert.assertFalse(Filter.Starred.isUnread())
    }

    @Test
    fun testAllIsNotUnread() {
        Assert.assertFalse(Filter.All.isUnread())
    }

    // --- isAll() ---

    @Test
    fun testAllIsAll() {
        Assert.assertTrue(Filter.All.isAll())
    }

    @Test
    fun testStarredIsNotAll() {
        Assert.assertFalse(Filter.Starred.isAll())
    }

    @Test
    fun testUnreadIsNotAll() {
        Assert.assertFalse(Filter.Unread.isAll())
    }

    // --- values ---

    @Test
    fun testValuesListSize() {
        Assert.assertEquals(3, Filter.values.size)
    }

    @Test
    fun testValuesListOrder() {
        Assert.assertSame(Filter.Starred, Filter.values[0])
        Assert.assertSame(Filter.Unread, Filter.values[1])
        Assert.assertSame(Filter.All, Filter.values[2])
    }

    // --- index ---

    @Test
    fun testStarredIndex() {
        Assert.assertEquals(0, Filter.Starred.index)
    }

    @Test
    fun testUnreadIndex() {
        Assert.assertEquals(1, Filter.Unread.index)
    }

    @Test
    fun testAllIndex() {
        Assert.assertEquals(2, Filter.All.index)
    }

    // --- identity ---

    @Test
    fun testFilterIdentityByReference() {
        Assert.assertSame(Filter.Starred, Filter.values[0])
        Assert.assertSame(Filter.Unread, Filter.values[1])
        Assert.assertSame(Filter.All, Filter.values[2])
    }
}
