package com.englishquest.app

import android.content.Context
import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.intPreferencesKey
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import androidx.room.Dao
import androidx.room.Database
import androidx.room.Entity
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.PrimaryKey
import androidx.room.Query
import androidx.room.Room
import androidx.room.RoomDatabase
import androidx.room.Transaction
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map

@Entity(tableName = "course_unit_progress")
data class CourseUnitProgressEntity(
    @PrimaryKey val unitId: String,
    val level: String,
    val unitTitle: String,
    val bestScore: Int,
    val totalQuestions: Int,
    val attempts: Int,
    val completed: Boolean,
    val xpAwarded: Int,
    val completedAtEpochMillis: Long?,
    val updatedAtEpochMillis: Long
)

@Entity(tableName = "quiz_attempts")
data class QuizAttemptEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val unitId: String,
    val score: Int,
    val totalQuestions: Int,
    val submittedAtEpochMillis: Long
)

@Dao
abstract class LearningProgressDao {
    @Query("SELECT * FROM course_unit_progress ORDER BY level, unitId")
    abstract fun observeAllCourseProgress(): Flow<List<CourseUnitProgressEntity>>

    @Query("SELECT * FROM course_unit_progress WHERE unitId = :unitId LIMIT 1")
    abstract suspend fun getCourseProgress(unitId: String): CourseUnitProgressEntity?

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    abstract suspend fun upsertCourseProgress(progress: CourseUnitProgressEntity)

    @Insert
    abstract suspend fun insertAttempt(attempt: QuizAttemptEntity)

    @Transaction
    open suspend fun recordCompletedQuiz(
        unitId: String,
        level: String,
        title: String,
        score: Int,
        totalQuestions: Int
    ): CourseUnitProgressEntity {
        val now = System.currentTimeMillis()
        val previous = getCourseProgress(unitId)
        val safeTotal = totalQuestions.coerceAtLeast(1)
        val safeScore = score.coerceIn(0, safeTotal)
        val firstCompletion = previous?.completed != true
        val reward = if (firstCompletion) 10 + safeScore * 5 else previous!!.xpAwarded
        val updated = CourseUnitProgressEntity(
            unitId = unitId,
            level = level,
            unitTitle = title,
            bestScore = maxOf(previous?.bestScore ?: 0, safeScore),
            totalQuestions = safeTotal,
            attempts = (previous?.attempts ?: 0) + 1,
            completed = true,
            xpAwarded = reward,
            completedAtEpochMillis = previous?.completedAtEpochMillis ?: now,
            updatedAtEpochMillis = now
        )
        insertAttempt(QuizAttemptEntity(unitId = unitId, score = safeScore, totalQuestions = safeTotal, submittedAtEpochMillis = now))
        upsertCourseProgress(updated)
        return updated
    }
}

@Database(entities = [CourseUnitProgressEntity::class, QuizAttemptEntity::class], version = 1, exportSchema = false)
abstract class EnglishQuestDatabase : RoomDatabase() {
    abstract fun learningProgressDao(): LearningProgressDao

    companion object {
        @Volatile private var INSTANCE: EnglishQuestDatabase? = null

        fun getInstance(context: Context): EnglishQuestDatabase =
            INSTANCE ?: synchronized(this) {
                INSTANCE ?: Room.databaseBuilder(
                    context.applicationContext,
                    EnglishQuestDatabase::class.java,
                    "englishquest_learning.db"
                ).build().also { INSTANCE = it }
            }
    }
}

class LearningProgressRepository(private val dao: LearningProgressDao) {
    fun observeCourseProgress(): Flow<List<CourseUnitProgressEntity>> = dao.observeAllCourseProgress()

    suspend fun recordCompletedQuiz(
        unitId: String,
        level: String,
        title: String,
        score: Int,
        totalQuestions: Int
    ): CourseUnitProgressEntity = dao.recordCompletedQuiz(unitId, level, title, score, totalQuestions)
}

private val Context.englishQuestSettings: DataStore<Preferences> by preferencesDataStore(name = "englishquest_settings")

class AppSettingsRepository(context: Context) {
    private val dataStore = context.applicationContext.englishQuestSettings
    private val selectedLevelKey = stringPreferencesKey("selected_course_level")
    private val dailyGoalKey = intPreferencesKey("daily_goal_minutes")

    val selectedCourseLevel: Flow<String> = dataStore.data.map { it[selectedLevelKey] ?: "A1" }
    val dailyGoalMinutes: Flow<Int> = dataStore.data.map { it[dailyGoalKey] ?: 15 }

    suspend fun setSelectedCourseLevel(level: String) {
        val allowed = setOf("A1", "A2", "B1", "B2", "C1")
        dataStore.edit { it[selectedLevelKey] = level.takeIf { value -> value in allowed } ?: "A1" }
    }

    suspend fun setDailyGoalMinutes(minutes: Int) {
        dataStore.edit { it[dailyGoalKey] = minutes.coerceIn(5, 120) }
    }
}
