package me.ash.reader.domain.model.general

import org.junit.Assert
import org.junit.Test
import java.util.Date

class MarkAsReadConditionsTest {

    @Test
    fun toDate_All_returnsNull() {
        Assert.assertNull(MarkAsReadConditions.All.toDate())
    }

    @Test
    fun toDate_nonAll_returnsPastDate() {
        val now = Date()
        for (condition in MarkAsReadConditions.entries) {
            if (condition == MarkAsReadConditions.All) continue
            val date = condition.toDate()
            Assert.assertNotNull("${condition}.toDate() should not be null", date)
            Assert.assertTrue("${condition}.toDate() should be in the past", date!!.before(now))
        }
    }
}
