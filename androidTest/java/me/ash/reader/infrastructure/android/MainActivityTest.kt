package me.ash.reader.infrastructure.android

import android.content.Intent
import android.net.Uri
import androidx.test.core.app.ActivityScenario
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import me.ash.reader.ui.page.common.ExtraName
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith

/** Espresso-style tests for [MainActivity] intent handling and launch behavior. */
@RunWith(AndroidJUnit4::class)
class MainActivityTest {

    private val targetContext get() = InstrumentationRegistry.getInstrumentation().targetContext

    // =========================================================================
    // getLaunchAction() intent parsing tests
    // =========================================================================

    @Test
    fun getLaunchAction_actionView_withUrl_returnsSubscribe() {
        val intent = Intent(Intent.ACTION_VIEW, Uri.parse("https://example.com/rss"))
        val action = intent.getLaunchAction()
        assertTrue(action is LaunchAction.Subscribe)
        assertEquals("https://example.com/rss", (action as LaunchAction.Subscribe).url)
    }

    @Test
    fun getLaunchAction_actionView_withFeedScheme_returnsSubscribe() {
        val intent = Intent(Intent.ACTION_VIEW, Uri.parse("feed://example.com/feed.xml"))
        val action = intent.getLaunchAction()
        assertTrue(action is LaunchAction.Subscribe)
        assertEquals("feed://example.com/feed.xml", (action as LaunchAction.Subscribe).url)
    }

    @Test
    fun getLaunchAction_actionSend_withExtraText_returnsSubscribe() {
        val intent = Intent(Intent.ACTION_SEND).apply {
            type = "text/plain"
            putExtra(Intent.EXTRA_TEXT, "https://example.com/feed")
        }
        val action = intent.getLaunchAction()
        assertTrue(action is LaunchAction.Subscribe)
        assertEquals("https://example.com/feed", (action as LaunchAction.Subscribe).url)
    }

    @Test
    fun getLaunchAction_actionSend_withoutExtraText_returnsNull() {
        val intent = Intent(Intent.ACTION_SEND).apply { type = "text/plain" }
        assertNull(intent.getLaunchAction())
    }

    @Test
    fun getLaunchAction_articleIdExtra_returnsOpenArticle_withAllFields() {
        val intent = Intent().apply {
            putExtra(ExtraName.ARTICLE_ID, "article-123")
            putExtra(ExtraName.FEED_ID, "feed-456")
            putExtra(ExtraName.GROUP_ID, "group-789")
        }
        val action = intent.getLaunchAction() as LaunchAction.OpenArticle
        assertEquals("article-123", action.articleId)
        assertEquals("feed-456", action.feedId)
        assertEquals("group-789", action.groupId)
    }

    @Test
    fun getLaunchAction_articleIdExtra_only_returnsOpenArticleWithNullFeedAndGroup() {
        val intent = Intent().apply { putExtra(ExtraName.ARTICLE_ID, "article-123") }
        val action = intent.getLaunchAction() as LaunchAction.OpenArticle
        assertEquals("article-123", action.articleId)
        assertNull(action.feedId)
        assertNull(action.groupId)
    }

    @Test
    fun getLaunchAction_feedIdOnly_returnsOpenArticleList() {
        val intent = Intent().apply { putExtra(ExtraName.FEED_ID, "feed-456") }
        val action = intent.getLaunchAction() as LaunchAction.OpenArticleList
        assertEquals("feed-456", action.feedId)
        assertNull(action.groupId)
        assertNull(action.accountId)
    }

    @Test
    fun getLaunchAction_groupIdOnly_returnsOpenArticleList() {
        val intent = Intent().apply { putExtra(ExtraName.GROUP_ID, "group-789") }
        val action = intent.getLaunchAction() as LaunchAction.OpenArticleList
        assertEquals("group-789", action.groupId)
        assertNull(action.feedId)
        assertNull(action.accountId)
    }

    @Test
    fun getLaunchAction_accountIdOnly_returnsOpenArticleList() {
        val intent = Intent().apply { putExtra(ExtraName.ACCOUNT_ID, 42) }
        val action = intent.getLaunchAction() as LaunchAction.OpenArticleList
        assertEquals(42, action.accountId)
        assertNull(action.feedId)
        assertNull(action.groupId)
    }

    @Test
    fun getLaunchAction_feedIdAndGroupId_returnsOpenArticleList_withBoth() {
        val intent = Intent().apply {
            putExtra(ExtraName.FEED_ID, "feed-456")
            putExtra(ExtraName.GROUP_ID, "group-789")
        }
        val action = intent.getLaunchAction() as LaunchAction.OpenArticleList
        assertEquals("feed-456", action.feedId)
        assertEquals("group-789", action.groupId)
        assertNull(action.accountId)
    }

    @Test
    fun getLaunchAction_allListExtras_returnsOpenArticleList() {
        val intent = Intent().apply {
            putExtra(ExtraName.ACCOUNT_ID, 42)
            putExtra(ExtraName.FEED_ID, "feed-456")
            putExtra(ExtraName.GROUP_ID, "group-789")
        }
        val action = intent.getLaunchAction() as LaunchAction.OpenArticleList
        assertEquals(42, action.accountId)
        assertEquals("feed-456", action.feedId)
        assertEquals("group-789", action.groupId)
    }

    @Test
    fun getLaunchAction_emptyIntent_returnsNull() {
        assertNull(Intent().getLaunchAction())
    }

    @Test
    fun getLaunchAction_mainActionWithNoExtras_returnsNull() {
        assertNull(Intent(Intent.ACTION_MAIN).getLaunchAction())
    }

    @Test
    fun getLaunchAction_articleId_takesPrecedenceOverListExtras() {
        val intent = Intent().apply {
            putExtra(ExtraName.ARTICLE_ID, "article-123")
            putExtra(ExtraName.FEED_ID, "feed-456")
            putExtra(ExtraName.GROUP_ID, "group-789")
            putExtra(ExtraName.ACCOUNT_ID, 42)
        }
        assertTrue(intent.getLaunchAction() is LaunchAction.OpenArticle)
    }

    @Test
    fun getLaunchAction_actionSend_removesExtraTextAfterConsumption() {
        val intent = Intent(Intent.ACTION_SEND).apply {
            type = "text/plain"
            putExtra(Intent.EXTRA_TEXT, "https://example.com/feed")
        }
        intent.getLaunchAction()
        assertNull(intent.getStringExtra(Intent.EXTRA_TEXT))
    }

    @Test
    fun getLaunchAction_articleExtras_areRemovedAfterConsumption() {
        val intent = Intent().apply {
            putExtra(ExtraName.ARTICLE_ID, "article-123")
            putExtra(ExtraName.FEED_ID, "feed-456")
            putExtra(ExtraName.GROUP_ID, "group-789")
        }
        intent.getLaunchAction()
        assertNull(intent.getStringExtra(ExtraName.ARTICLE_ID))
        assertNull(intent.getStringExtra(ExtraName.FEED_ID))
        assertNull(intent.getStringExtra(ExtraName.GROUP_ID))
    }

    @Test
    fun getLaunchAction_actionView_nullData_returnsNull() {
        val intent = Intent(Intent.ACTION_VIEW)
        assertNull(intent.getLaunchAction())
    }

    @Test
    fun getLaunchAction_actionSend_emptyExtraText_returnsSubscribe() {
        val intent = Intent(Intent.ACTION_SEND).apply {
            type = "text/plain"
            putExtra(Intent.EXTRA_TEXT, "")
        }
        val action = intent.getLaunchAction()
        assertTrue(action is LaunchAction.Subscribe)
        assertEquals("", (action as LaunchAction.Subscribe).url)
    }

    @Test
    fun getLaunchAction_accountIdZero_returnsOpenArticleList() {
        val intent = Intent().apply { putExtra(ExtraName.ACCOUNT_ID, 0) }
        val action = intent.getLaunchAction() as LaunchAction.OpenArticleList
        assertEquals(0, action.accountId)
        assertNull(action.feedId)
        assertNull(action.groupId)
    }

    @Test
    fun getLaunchAction_accountIdMinusOne_returnsNull() {
        val intent = Intent().apply { putExtra(ExtraName.ACCOUNT_ID, -1) }
        assertNull(intent.getLaunchAction())
    }

    @Test
    fun getLaunchAction_secondCall_returnsNull() {
        val intent = Intent().apply {
            putExtra(ExtraName.ARTICLE_ID, "article-123")
            putExtra(ExtraName.FEED_ID, "feed-456")
            putExtra(ExtraName.GROUP_ID, "group-789")
            putExtra(ExtraName.ACCOUNT_ID, 42)
        }
        assertNotNull(intent.getLaunchAction())
        assertNull(intent.getLaunchAction())
    }

    @Test
    fun getLaunchAction_actionView_dataNotConsumed() {
        val intent = Intent(Intent.ACTION_VIEW, Uri.parse("https://example.com/rss"))
        assertNotNull(intent.getLaunchAction())
        val action = intent.getLaunchAction()
        assertTrue(action is LaunchAction.Subscribe)
        assertEquals("https://example.com/rss", (action as LaunchAction.Subscribe).url)
    }

    // =========================================================================
    // ActivityScenario launch tests (smoke / integration)
    // =========================================================================

    @Test
    fun activityLaunch_defaultIntent_completesWithoutCrash() {
        val scenario = ActivityScenario.launch(MainActivity::class.java)
        assertNotNull(scenario)
        scenario.close()
    }

    @Test
    fun activityLaunch_withArticleIdExtra_completesWithoutCrash() {
        val intent = Intent(targetContext, MainActivity::class.java).apply {
            putExtra(ExtraName.ARTICLE_ID, "integration-test-article")
        }
        val scenario = ActivityScenario.launch<MainActivity>(intent)
        assertNotNull(scenario)
        scenario.close()
    }

    @Test
    fun activityLaunch_withFeedIdExtra_completesWithoutCrash() {
        val intent = Intent(targetContext, MainActivity::class.java).apply {
            putExtra(ExtraName.FEED_ID, "integration-test-feed")
        }
        val scenario = ActivityScenario.launch<MainActivity>(intent)
        assertNotNull(scenario)
        scenario.close()
    }

    @Test
    fun activityLaunch_withGroupIdExtra_completesWithoutCrash() {
        val intent = Intent(targetContext, MainActivity::class.java).apply {
            putExtra(ExtraName.GROUP_ID, "integration-test-group")
        }
        val scenario = ActivityScenario.launch<MainActivity>(intent)
        assertNotNull(scenario)
        scenario.close()
    }

    @Test
    fun activityLaunch_withSubscribeActionView_completesWithoutCrash() {
        val intent = Intent(Intent.ACTION_VIEW, Uri.parse("https://example.com/feed")).apply {
            setClassName(targetContext, MainActivity::class.java.name)
        }
        val scenario = ActivityScenario.launch<MainActivity>(intent)
        assertNotNull(scenario)
        scenario.close()
    }

    @Test
    fun activityLaunch_withAccountIdExtra_completesWithoutCrash() {
        val intent = Intent(targetContext, MainActivity::class.java).apply {
            putExtra(ExtraName.ACCOUNT_ID, 42)
        }
        val scenario = ActivityScenario.launch<MainActivity>(intent)
        assertNotNull(scenario)
        scenario.close()
    }

    @Test
    fun activityLaunch_withActionSend_completesWithoutCrash() {
        val intent = Intent(Intent.ACTION_SEND).apply {
            type = "text/plain"
            putExtra(Intent.EXTRA_TEXT, "https://example.com/feed")
            setClassName(targetContext, MainActivity::class.java.name)
        }
        val scenario = ActivityScenario.launch<MainActivity>(intent)
        assertNotNull(scenario)
        scenario.close()
    }

    @Test
    fun activityLaunch_recreate_completesWithoutCrash() {
        val scenario = ActivityScenario.launch(MainActivity::class.java)
        assertNotNull(scenario)
        scenario.recreate()
        scenario.close()
    }

}
