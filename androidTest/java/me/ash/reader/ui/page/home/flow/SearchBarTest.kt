package me.ash.reader.ui.page.home.flow

import androidx.compose.material3.MaterialTheme
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.hasEditableText
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performTextInput
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.filters.MediumTest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
@MediumTest
class SearchBarTest {

    @get:Rule
    val composeTestRule = createComposeRule()

    @Test
    fun searchBar_showsPlaceholder() {
        composeTestRule.setContent {
            MaterialTheme { SearchBar(value = "", placeholder = "Search articles") }
        }
        composeTestRule.onNodeWithText("Search articles").assertIsDisplayed()
    }

    @Test
    fun searchBar_showsInputValue() {
        composeTestRule.setContent {
            MaterialTheme { SearchBar(value = "Android", placeholder = "") }
        }
        composeTestRule.onNodeWithText("Android").assertIsDisplayed()
    }

    @Test
    fun searchBar_textInput_firesOnValueChange() {
        var input = ""
        composeTestRule.setContent {
            MaterialTheme {
                SearchBar(
                    value = "",
                    placeholder = "Type here",
                    onValueChange = { input = it },
                )
            }
        }
        composeTestRule
            .onNode(hasEditableText() and hasText("Type here"))
            .performTextInput("RSS Reader")
        assertEquals("RSS Reader", input)
    }

    @Test
    fun searchBar_closeButton_firesOnClose() {
        var closed = false
        composeTestRule.setContent {
            MaterialTheme {
                SearchBar(
                    value = "",
                    placeholder = "Search",
                    onClose = { closed = true },
                )
            }
        }
        composeTestRule.onNodeWithContentDescription("Clear").performClick()
        assertTrue(closed)
    }
}
