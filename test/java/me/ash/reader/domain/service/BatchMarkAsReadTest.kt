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

class BatchMarkAsReadTest {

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
    fun `batchMarkAsRead with empty set does not call DAO`() = runTest {
        repo.batchMarkAsRead(emptySet(), isUnread = false)
        coVerify(exactly = 0) { articleDao.markAsReadByIdSet(any(), any(), any()) }
    }

    @Test
    fun `batchMarkAsRead with 499 ids calls DAO once`() = runTest {
        val ids = (1..499).map { "id-$it" }.toSet()
        repo.batchMarkAsRead(ids, isUnread = false)
        coVerify(exactly = 1) { articleDao.markAsReadByIdSet(1, any(), false) }
    }

    @Test
    fun `batchMarkAsRead with exactly 500 ids calls DAO once`() = runTest {
        val ids = (1..500).map { "id-$it" }.toSet()
        repo.batchMarkAsRead(ids, isUnread = true)
        coVerify(exactly = 1) { articleDao.markAsReadByIdSet(1, any(), true) }
    }

    @Test
    fun `batchMarkAsRead with 501 ids splits into 2 DAO calls`() = runTest {
        val ids = (1..501).map { "id-$it" }.toSet()
        repo.batchMarkAsRead(ids, isUnread = false)
        coVerify(exactly = 2) { articleDao.markAsReadByIdSet(1, any(), false) }
    }

    @Test
    fun `batchMarkAsRead with 1000 ids splits into 2 DAO calls`() = runTest {
        val ids = (1..1000).map { "id-$it" }.toSet()
        repo.batchMarkAsRead(ids, isUnread = true)
        coVerify(exactly = 2) { articleDao.markAsReadByIdSet(1, any(), true) }
    }
}
