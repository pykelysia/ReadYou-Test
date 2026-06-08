package me.ash.reader.domain.service

import androidx.work.WorkManager
import io.mockk.coVerify
import io.mockk.every
import io.mockk.mockk
import kotlinx.coroutines.test.runTest
import me.ash.reader.domain.repository.ArticleDao
import me.ash.reader.domain.repository.FeedDao
import me.ash.reader.domain.repository.GroupDao
import me.ash.reader.infrastructure.android.NotificationHelper
import me.ash.reader.infrastructure.rss.RssHelper
import org.junit.Before
import org.junit.Test
import java.util.Date

class MarkAsReadTest {

    private val articleDao: ArticleDao = mockk(relaxed = true)
    private val groupDao: GroupDao = mockk(relaxed = true)
    private val feedDao: FeedDao = mockk(relaxed = true)
    private val workManager: WorkManager = mockk(relaxed = true)
    private val rssHelper: RssHelper = mockk(relaxed = true)
    private val notificationHelper: NotificationHelper = mockk(relaxed = true)
    private val accountService: me.ash.reader.domain.service.AccountService = mockk()

    private lateinit var repo: AbstractRssRepository

    @Before
    fun setUp() {
        every { accountService.getCurrentAccountId() } returns 1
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
    fun `markAsRead by groupId routes to markAllAsReadByGroupId`() = runTest {
        val before = Date(1000L)
        repo.markAsRead(groupId = "g1", feedId = null, articleId = null, before = before, isUnread = false)
        coVerify(exactly = 1) { articleDao.markAllAsReadByGroupId(1, "g1", false, before) }
        coVerify(exactly = 0) { articleDao.markAllAsReadByFeedId(any(), any(), any(), any()) }
        coVerify(exactly = 0) { articleDao.markAsReadByArticleId(any(), any(), any()) }
        coVerify(exactly = 0) { articleDao.markAllAsRead(any(), any(), any()) }
    }

    @Test
    fun `markAsRead by feedId routes to markAllAsReadByFeedId`() = runTest {
        val before = Date(2000L)
        repo.markAsRead(groupId = null, feedId = "f1", articleId = null, before = before, isUnread = true)
        coVerify(exactly = 1) { articleDao.markAllAsReadByFeedId(1, "f1", true, before) }
        coVerify(exactly = 0) { articleDao.markAllAsReadByGroupId(any(), any(), any(), any()) }
    }

    @Test
    fun `markAsRead by articleId routes to markAsReadByArticleId`() = runTest {
        repo.markAsRead(groupId = null, feedId = null, articleId = "a1", before = null, isUnread = false)
        coVerify(exactly = 1) { articleDao.markAsReadByArticleId(1, "a1", false) }
    }

    @Test
    fun `markAsRead all routes to markAllAsRead`() = runTest {
        val before = Date(3000L)
        repo.markAsRead(groupId = null, feedId = null, articleId = null, before = before, isUnread = false)
        coVerify(exactly = 1) { articleDao.markAllAsRead(1, false, before) }
    }

    @Test
    fun `markAsRead with null before defaults to Date(Long MAX_VALUE)`() = runTest {
        repo.markAsRead(groupId = "g2", feedId = null, articleId = null, before = null, isUnread = false)
        coVerify(exactly = 1) { articleDao.markAllAsReadByGroupId(1, "g2", false, Date(Long.MAX_VALUE)) }
    }
}
