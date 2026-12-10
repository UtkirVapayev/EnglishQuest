from pathlib import Path

root = Path("EnglishQuest")
app = root / "app"
main = app / "src/main/java/com/englishquest/app/MainActivity.kt"
source = main.read_text(encoding="utf-8")

def replace_once(old, new, label):
    global source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected one match for {label}, found {count}")
    source = source.replace(old, new, 1)

replace_once(
    "import androidx.compose.runtime.*\n",
    "import androidx.compose.runtime.*\nimport kotlinx.coroutines.flow.collect\nimport kotlinx.coroutines.launch\n",
    "Compose imports"
)
replace_once(
    '    val prefs = remember { context.getSharedPreferences("englishquest", Context.MODE_PRIVATE) }\n',
    '''    val prefs = remember { context.getSharedPreferences("englishquest", Context.MODE_PRIVATE) }
    val database = remember(context) { EnglishQuestDatabase.getInstance(context) }
    val progressRepository = remember(database) { LearningProgressRepository(database.learningProgressDao()) }
    val settingsRepository = remember(context) { AppSettingsRepository(context) }
    val courseProgress by progressRepository.observeCourseProgress().collectAsState(initial = emptyList())
    val scope = rememberCoroutineScope()
    var selectedCourseLevel by remember { mutableStateOf("A1") }
    LaunchedEffect(settingsRepository) {
        settingsRepository.selectedCourseLevel.collect { selectedCourseLevel = it }
    }
''',
    "repository initialization"
)
replace_once(
    '    val xp = learned.size * 2 + (if (grammarDone) 20 else 0) + (if (listenDone) 20 else 0) + (if (speakingDone) 20 else 0) + (if (finalDone) 20 else 0)\n    val doneCount = listOf(vocabDone, grammarDone, listenDone, speakingDone, finalDone).count { it }\n',
    '''    val courseXp = courseProgress.sumOf { it.xpAwarded }
    val xp = learned.size * 2 + (if (grammarDone) 20 else 0) + (if (listenDone) 20 else 0) + (if (speakingDone) 20 else 0) + (if (finalDone) 20 else 0) + courseXp
    val doneCount = listOf(vocabDone, grammarDone, listenDone, speakingDone, finalDone).count { it }
    val completedCourseUnits = courseProgress.count { it.completed }
''',
    "XP calculation"
)
replace_once(
    '            "home" -> HomeScreen(xp, doneCount, learned.size, vocabDone, grammarDone, listenDone, speakingDone, finalDone,\n                onOpen = { screen = it })\n',
    '            "home" -> HomeScreen(xp, doneCount, learned.size, vocabDone, grammarDone, listenDone, speakingDone, finalDone, courseCompleted = completedCourseUnits, onOpen = { screen = it })\n',
    "home screen call"
)
replace_once(
    '            "course" -> CourseCatalogScreen(onBack = { screen = "home" }, onOpen = { courseIndex = it; screen = "course_unit" })\n            "course_unit" -> CourseUnitScreen(courseUnits[courseIndex], onBack = { screen = "course" }, onListen = { tts.language = Locale.UK; tts.speak(courseUnits[courseIndex].dialogue, TextToSpeech.QUEUE_FLUSH, null, "course_dialogue") })\n',
    '''            "course" -> CourseCatalogScreen(
                initialLevel = selectedCourseLevel,
                progress = courseProgress,
                onLevelSelected = { level -> selectedCourseLevel = level; scope.launch { settingsRepository.setSelectedCourseLevel(level) } },
                onBack = { screen = "home" },
                onOpen = { courseIndex = it; screen = "course_unit" }
            )
            "course_unit" -> CourseUnitScreen(
                unit = courseUnits[courseIndex],
                unitId = courseIndex.toString(),
                savedProgress = courseProgress.firstOrNull { it.unitId == courseIndex.toString() },
                onQuizCompleted = { score, total ->
                    val unit = courseUnits[courseIndex]
                    scope.launch { progressRepository.recordCompletedQuiz(courseIndex.toString(), unit.level, unit.title, score, total) }
                },
                onBack = { screen = "course" },
                onListen = { tts.language = Locale.UK; tts.speak(courseUnits[courseIndex].dialogue, TextToSpeech.QUEUE_FLUSH, null, "course_dialogue") }
            )
''',
    "course screen routing"
)
replace_once(
    'private fun HomeScreen(xp: Int, done: Int, learned: Int, vocabDone: Boolean, grammarDone: Boolean, listeningDone: Boolean, speakingDone: Boolean, finalDone: Boolean, onOpen: (String) -> Unit) {',
    'private fun HomeScreen(xp: Int, done: Int, learned: Int, vocabDone: Boolean, grammarDone: Boolean, listeningDone: Boolean, speakingDone: Boolean, finalDone: Boolean, courseCompleted: Int, onOpen: (String) -> Unit) {',
    "home screen signature"
)
replace_once(
    '        Triple("A1–C1 Complete course", "26 units · Beginner to Advanced", "course"),',
    '        Triple("A1–C1 Complete course", "26 units · $courseCompleted/26 completed", "course"),',
    "course home label"
)

start = source.index("@Composable\nprivate fun CourseCatalogScreen(")
source = source[:start] + '''@Composable
private fun CourseCatalogScreen(
    initialLevel: String,
    progress: List<CourseUnitProgressEntity>,
    onLevelSelected: (String) -> Unit,
    onBack: () -> Unit,
    onOpen: (Int) -> Unit
) {
    var level by remember { mutableStateOf(initialLevel) }
    LaunchedEffect(initialLevel) { level = initialLevel }
    val levels = listOf("A1", "A2", "B1", "B2", "C1")
    val selected = courseUnits.withIndex().filter { it.value.level == level }
    val completedForLevel = selected.count { indexed -> progress.any { it.unitId == indexed.index.toString() && it.completed } }
    Column(Modifier.fillMaxSize().padding(16.dp)) {
        PageHeader("COMPLETE A1–C1 COURSE", onBack)
        Text("Choose your level", color = White, fontSize = 23.sp, fontWeight = FontWeight.Bold)
        Text("Work through the units in order. Each unit includes vocabulary, grammar, reading, listening, speaking, writing and a quiz.", color = Muted, fontSize = 13.sp)
        Spacer(Modifier.height(10.dp))
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(5.dp)) {
            levels.forEach { item ->
                FilterChip(selected = level == item, onClick = { level = item; onLevelSelected(item) }, label = { Text(item) }, colors = FilterChipDefaults.filterChipColors(selectedContainerColor = Mint, selectedLabelColor = Color.Black, labelColor = White))
            }
        }
        Text(when(level) { "A1" -> "Beginner · Basic everyday English"; "A2" -> "Elementary · Familiar situations"; "B1" -> "Intermediate · Independent communication"; "B2" -> "Upper-intermediate · Complex ideas"; else -> "Advanced · Nuance and precision" }, color = Mint, fontWeight = FontWeight.Bold)
        Text("Progress: $completedForLevel / ${selected.size} units completed", color = White, fontSize = 13.sp)
        LazyColumn(modifier = Modifier.weight(1f), contentPadding = PaddingValues(bottom = 16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            items(selected) { indexed ->
                val saved = progress.firstOrNull { it.unitId == indexed.index.toString() }
                Card(Modifier.fillMaxWidth().clickable { onOpen(indexed.index) }, colors = CardDefaults.cardColors(containerColor = CardBlue), shape = RoundedCornerShape(16.dp)) {
                    Column(Modifier.padding(16.dp)) {
                        Text("UNIT ${selected.indexOf(indexed) + 1} · ${indexed.value.level}", color = Mint, fontSize = 12.sp, fontWeight = FontWeight.Bold)
                        Text(indexed.value.title, color = White, fontSize = 18.sp, fontWeight = FontWeight.Bold)
                        Text(indexed.value.goal, color = Muted, fontSize = 13.sp)
                        if (saved?.completed == true) Text("Completed ✓ · Best score ${saved.bestScore}/${saved.totalQuestions} · ${saved.attempts} attempt(s)", color = Mint, fontSize = 12.sp)
                        else Text("Not completed yet", color = Muted, fontSize = 12.sp)
                        Text("Open lesson  ›", color = Mint, fontWeight = FontWeight.SemiBold)
                    }
                }
            }
        }
    }
}

@Composable
private fun CourseUnitScreen(
    unit: CourseUnit,
    unitId: String,
    savedProgress: CourseUnitProgressEntity?,
    onQuizCompleted: (Int, Int) -> Unit,
    onBack: () -> Unit,
    onListen: () -> Unit
) {
    var tab by remember(unitId) { mutableStateOf("Vocabulary") }
    var qIndex by remember(unitId) { mutableIntStateOf(0) }
    var score by remember(unitId, savedProgress?.bestScore) { mutableIntStateOf(if (savedProgress?.completed == true) savedProgress.bestScore else 0) }
    var answered by remember(unitId) { mutableStateOf(false) }
    var finished by remember(unitId, savedProgress?.completed) { mutableStateOf(savedProgress?.completed == true) }
    val tabs = listOf("Vocabulary", "Grammar", "Reading", "Listening", "Speaking", "Writing", "Quiz")
    Column(Modifier.fillMaxSize().padding(16.dp)) {
        PageHeader("${unit.level} · ${unit.title}", onBack)
        Text(unit.goal, color = Muted, fontSize = 13.sp)
        if (savedProgress?.completed == true) Text("Saved result: best ${savedProgress.bestScore}/${savedProgress.totalQuestions} · ${savedProgress.attempts} attempt(s) · ${savedProgress.xpAwarded} XP", color = Mint, fontSize = 12.sp)
        Spacer(Modifier.height(8.dp))
        androidx.compose.foundation.lazy.LazyRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            items(tabs) { name -> FilterChip(selected = tab == name, onClick = { tab = name }, label = { Text(name) }, colors = FilterChipDefaults.filterChipColors(selectedContainerColor = Mint, selectedLabelColor = Color.Black, labelColor = White)) }
        }
        Spacer(Modifier.height(10.dp))
        when(tab) {
            "Vocabulary" -> LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                items(unit.words) { word -> Card(colors = CardDefaults.cardColors(containerColor = CardBlue)) { Row(Modifier.fillMaxWidth().padding(14.dp), horizontalArrangement = Arrangement.SpaceBetween) { Text(word.en, color = White, fontWeight = FontWeight.Bold); Text(word.uz, color = Mint) } } }
            }
            "Grammar" -> Text(unit.grammar, color = White, fontSize = 17.sp)
            "Reading" -> Text(unit.reading, color = White, fontSize = 17.sp, lineHeight = 25.sp)
            "Listening" -> Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Button(onClick = onListen, colors = ButtonDefaults.buttonColors(containerColor = Mint, contentColor = Color.Black)) { Text("▶ Listen to dialogue") }
                Text("TTS playback uses the voice installed on your phone. You can also read the transcript below.", color = Muted, fontSize = 12.sp)
                Text(unit.dialogue, color = White, fontSize = 17.sp, lineHeight = 25.sp)
            }
            "Speaking" -> Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Text("Speaking task", color = Mint, fontWeight = FontWeight.Bold)
                Text(unit.speaking, color = White, fontSize = 18.sp)
                Text("Speak aloud, then repeat and improve your answer. This is self-practice, not an automatic speaking score.", color = Muted, fontSize = 13.sp)
            }
            "Writing" -> Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Text("Writing task", color = Mint, fontWeight = FontWeight.Bold)
                Text(unit.writing, color = White, fontSize = 18.sp)
                Text("Write your answer in a notebook. Check that you have answered every part of the task.", color = Muted, fontSize = 13.sp)
            }
            "Quiz" -> if (finished) {
                Text("Unit quiz completed", color = Mint, fontSize = 22.sp, fontWeight = FontWeight.Bold)
                Text("Best score: ${savedProgress?.bestScore ?: score} / ${savedProgress?.totalQuestions ?: unit.questions.size}", color = White, fontSize = 20.sp)
                Text("Your result is saved on this device. Repeating the quiz can improve your best score but does not award the unit XP again.", color = Muted, fontSize = 13.sp)
                Button(onClick = { qIndex = 0; score = 0; answered = false; finished = false }, colors = ButtonDefaults.buttonColors(containerColor = Mint, contentColor = Color.Black)) { Text("Try again") }
            } else {
                val question = unit.questions[qIndex]
                Text("Question ${qIndex + 1} / ${unit.questions.size} · Score $score", color = Muted)
                Text(question.prompt, color = White, fontSize = 19.sp, fontWeight = FontWeight.Bold)
                question.options.forEachIndexed { i, option ->
                    Button(onClick = { if (!answered) { answered = true; if (i == question.answer) score++ } }, enabled = !answered, modifier = Modifier.fillMaxWidth(), colors = ButtonDefaults.buttonColors(containerColor = CardBlue, contentColor = Mint)) { Text(option) }
                }
                if (answered) {
                    Text(question.explanation, color = Mint)
                    Button(onClick = {
                        if (qIndex == unit.questions.lastIndex) {
                            finished = true
                            onQuizCompleted(score, unit.questions.size)
                        } else { qIndex++; answered = false }
                    }, colors = ButtonDefaults.buttonColors(containerColor = Mint, contentColor = Color.Black)) { Text(if (qIndex == unit.questions.lastIndex) "Finish quiz" else "Next question") }
                }
            }
        }
    }
}
'''
main.write_text(source, encoding="utf-8")

storage_source = Path("patches/LearningStorage.kt").read_text(encoding="utf-8")
target = app / "src/main/java/com/englishquest/app/LearningStorage.kt"
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(storage_source, encoding="utf-8")

app_gradle = app / "build.gradle.kts"
gradle = app_gradle.read_text(encoding="utf-8")
gradle = gradle.replace('    id("org.jetbrains.kotlin.plugin.compose")\n', '    id("org.jetbrains.kotlin.plugin.compose")\n    id("org.jetbrains.kotlin.kapt")\n')
gradle = gradle.replace('    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.8.7")\n', '''    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.8.7")
    implementation("androidx.room:room-runtime:2.6.1")
    implementation("androidx.room:room-ktx:2.6.1")
    kapt("androidx.room:room-compiler:2.6.1")
    implementation("androidx.datastore:datastore-preferences:1.1.1")
''')
app_gradle.write_text(gradle, encoding="utf-8")

root_gradle = root / "build.gradle.kts"
gradle = root_gradle.read_text(encoding="utf-8")
gradle = gradle.replace('    id("org.jetbrains.kotlin.plugin.compose") version "2.0.21" apply false\n', '    id("org.jetbrains.kotlin.plugin.compose") version "2.0.21" apply false\n    id("org.jetbrains.kotlin.kapt") version "2.0.21" apply false\n')
root_gradle.write_text(gradle, encoding="utf-8")

print("Progress persistence patch applied.")
