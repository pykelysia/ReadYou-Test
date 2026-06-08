package me.ash.reader.domain.service

import androidx.work.WorkManager
import io.mockk.coVerify
import io.mockk.every
import io.mockk.mockk
import kotlinx.coroutines.test.runTest
import me.ash.reader.domain.model.account.Account
import me.ash.reader.domain.model.article.Article
import me.ash.reader.domain.repository.ArticleDao
import me.ash.reader.domain.repository.FeedDao
import me.ash.reader.domain.repository.GroupDao
import me.ash.reader.infrastructure.android.NotificationHelper
import me.ash.reader.infrastructure.preference.KeepArchivedPreference
import me.ash.reader.infrastructure.rss.RssHelper
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import java.util.Date

class ClearKeepArchivedArticlesTest {

    private val articleDao: ArticleDao = mockk(relaxed = true)
    private val groupDao: GroupDao = mockk(relaxed = true)
    private val feedDao: FeedDao = mockk(relaxed = true)
    private val workManager: WorkManager = mockk(relaxed = true)
    private val rssHelper: RssHelper = mockk(relaxed = true)
    private val notificationHelper: NotificationHelper = mockk(relaxed = true)
    private val accountService: me.ash.reader.domain.service.AccountService = mockk()

    private lateinit var repo: AbstractRssRepository

    private fun makeAccount(keepArchived: KeepArchivedPreference) =
        Account(id = 1, name = "test", type = me.ash.reader.domain.model.account.AccountType.Local, keepArchived = keepArchived)

    private fun makeArticle(id: String) = Article(
        id = id, feedId = "f1", accountId = 1,
        date = Date(), title = "t", rawDescription = "", shortDescription = "",
        link = "https://example.com/$id", isUnread = false, isStarred = false,
        img = null, author = null, updateAt = null,
    )

    @Before
    fun setUp() {
        every { accountService.getCurrentAccountId() } returns 1
    }

    private fun buildRepo(keepArchived: KeepArchivedPreference) {
        every { accountService.getCurrentAccount() } returns makeAccount(keepArchived)
        repo = object : AbstractRssRepository(
            articleDao, groupDao, feedDao, workManager, rssHelper,
            notificationHelper,
            kotlinx.coroutines.Dispatchers.Unconfined,
            kotlinx.coroutines.Dispatchers.Unconfined,
            accountService
        ) {
            override suspend fun sync(accountId: Int, feedId: String?, groupId: String?) =
                androidx.work.ListenableWorker.Result.success()
        }
    }

    @Test
    fun `clearKeepArchivedArticles with Always returns empty list and calls no DAO`() = runTest {
        buildRepo(KeepArchivedPreference.Always)
        val result = repo.clearKeepArchivedArticles()
        assertTrue(result.isEmpty())
        coVerify(exactly = 0) { articleDao.queryArchivedArticleBefore(any(), any()) }
        coVerify(exactly = 0) { articleDao.delete(*anyVararg()) }
        coVerify(exactly = 0) { feedDao.insertArchivedArticles(any()) }
    }

    @Test
    fun `clearKeepArchivedArticles with For1Day deletes and returns archived articles`() = runTest {
        buildRepo(KeepArchivedPreference.For1Day)
        val articles = listOf(makeArticle("a1"), makeArticle("a2"))
        io.mockk.coEvery { articleDao.queryArchivedArticleBefore(1, any()) } returns articles

        val result = repo.clearKeepArchivedArticles()

        assertEquals(2, result.size)
        assertEquals("a1", result[0].id)
        assertEquals("a2", result[1].id)
        coVerify(exactly = 1) { articleDao.queryArchivedArticleBefore(1, any()) }
        coVerify(exactly = 1) { articleDao.delete(*anyVararg()) }
        coVerify(exactly = 1) { feedDao.insertArchivedArticles(any()) }
    }

    @Test
    fun `clearKeepArchivedArticles with For1Day and empty result returns empty list`() = runTest {
        buildRepo(KeepArchivedPreference.For1Day)
        io.mockk.coEvery { articleDao.queryArchivedArticleBefore(1, any()) } returns emptyList()

        val result = repo.clearKeepArchivedArticles()

        assertTrue(result.isEmpty())
        coVerify(exactly = 1) { articleDao.queryArchivedArticleBefore(1, any()) }
        coVerify(exactly = 1) { articleDao.delete(*anyVararg()) }
    }
}
