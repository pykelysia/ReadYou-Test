package me.ash.reader.domain.model.account

import org.junit.Assert
import org.junit.Test

class AccountTypeTest {

    @Test
    fun testLocalId() {
        Assert.assertEquals(1, AccountType.Local.id)
    }

    @Test
    fun testFeverId() {
        Assert.assertEquals(2, AccountType.Fever.id)
    }

    @Test
    fun testGoogleReaderId() {
        Assert.assertEquals(3, AccountType.GoogleReader.id)
    }

    @Test
    fun testFreshRSSId() {
        Assert.assertEquals(4, AccountType.FreshRSS.id)
    }

    @Test
    fun testFeedlyId() {
        Assert.assertEquals(5, AccountType.Feedly.id)
    }

    @Test
    fun testInoreaderId() {
        Assert.assertEquals(6, AccountType.Inoreader.id)
    }

    @Test
    fun testCreateAccountTypeWithValidIds() {
        for (id in 1..6) {
            val accountType = AccountType(id)
            Assert.assertEquals(id, accountType.id)
        }
    }

    @Test(expected = IllegalArgumentException::class)
    fun testCreateAccountTypeWithIdZero() {
        AccountType(0)
    }

    @Test(expected = IllegalArgumentException::class)
    fun testCreateAccountTypeWithNegativeId() {
        AccountType(-1)
    }

    @Test(expected = IllegalArgumentException::class)
    fun testCreateAccountTypeWithIdSeven() {
        AccountType(7)
    }

    // --- TypeConverter ---

    @Test
    fun testTypeConverterToAccountType() {
        val converter = AccountTypeConverters()
        val accountType = converter.toAccountType(3)
        Assert.assertEquals(AccountType.GoogleReader, accountType)
    }

    @Test
    fun testTypeConverterFromAccountType() {
        val converter = AccountTypeConverters()
        val id = converter.fromAccountType(AccountType.Local)
        Assert.assertEquals(1, id)
    }
}
