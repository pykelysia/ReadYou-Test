package me.ash.reader.ui.page.home.flow

import androidx.compose.material3.MaterialTheme
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.filters.MediumTest
import me.ash.reader.domain.model.general.MarkAsReadConditions
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
@MediumTest
class MarkAsReadBarTest {

    @get:Rule
    val composeTestRule = createComposeRule()

    @Test
    fun markAsReadBar_click_returnsCorrectCondition() {
        var condition: MarkAsReadConditions? = null
        composeTestRule.setContent {
            MaterialTheme { MarkAsReadBar(onItemClick = { condition = it }) }
        }

        composeTestRule.onNodeWithText("7 days").performClick()
        assertEquals(MarkAsReadConditions.SevenDays, condition)

        composeTestRule.onNodeWithText("Mark all as read").performClick()
        assertEquals(MarkAsReadConditions.All, condition)
    }
}
