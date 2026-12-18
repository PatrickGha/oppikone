# Run with wish and the absolute path to a built trainer as the argument.
# Use a fresh XDG_STATE_HOME for this test.
wm withdraw .
source [file join [file dirname [lindex $argv 0]] trainer.tcl]
after 15000 {puts stderr "GUI test timed out"; exit 1}
proc assert {condition message} {
    if {![uplevel 1 [list expr $condition]]} {error $message}
}
assert {$current == 101001} "First exercise was not selected"
assert {[$editor cget -background] eq "#111820"} "Dark editor theme missing"
assert {[lindex [$editor cget -tabs] 0] == [font measure TkFixedFont "0000"]} "Editor tab width is not four characters"
assert {[winfo manager .panes.task.content.hint] eq ""} "Hint visible by default"
assert {[string match "Osa 1*" $sectionLabel]} "Course section missing"
assert {[llength $sections] == 64} "Section selector missing sections"
renderProse task {Käytä print(2 + 3) ja if-ehtoa.}
assert {[llength [.panes.task.content.task tag ranges inline]] >= 4} "Inline code highlighting missing"
renderProse task $task
showCredits
assert {[string match *Kaila* [.credits.text get 1.0 end]]} "Task author missing"
assert {[string first "CC BY-NC-SA 4.0" [.credits.text get 1.0 end]] >= 0} "Task license missing"
assert {[exec $engine assisted $current] eq "0"} "Reading credits should not affect rating"
destroy .credits
$editor delete 1.0 end
$editor insert end {print(7+8)}
highlightEditor
assert {[llength [$editor tag ranges keyword]] == 2} "Keyword color missing"
assert {[llength [$editor tag ranges number]] == 4} "Number colors missing"
assert {[llength [$editor tag ranges operator]] == 2} "Operator color missing"
runCode run
vwait busy
assert {![winfo exists .result]} "Run opened a grading popup"
assert {[string trim [$output get 1.0 end]] eq "15"} "Unexpected program output"
$editor delete 1.0 end
$editor insert end {print(15)}
runCode check
vwait busy
assert {[winfo exists .result]} "Incomplete result popup missing"
assert {$status eq "Tehtävä kesken"} "Incomplete code was accepted"
closeResult
$editor delete 1.0 end
$editor insert end {print("Hei!")}
runCode check
vwait busy
assert {$status eq "Oikein! ✓"} "Correct code was rejected"
assert {[.result.body.next cget -state] eq "disabled"} "Next allowed before rating"
assert {[.result.body.ratings.hard.interval cget -text] eq "20 minuutin kuluttua"} "Hard interval incorrect"
assert {[.result.body.ratings.easy.interval cget -text] eq "1 päivän kuluttua"} "Easy interval incorrect"
.result.body.ratings.hard.choice invoke
assert {[.result.body.next cget -state] eq "normal"} "Rating did not enable next"
.result.body.next invoke
assert {$current == 101002} "Next exercise was not selected"
assert {[exec $engine completed] eq "101001"} "Rating was not recorded"
showSettings
.settings.body.mode_hard invoke
.settings.body.theme_light invoke
.settings.body.save invoke
assert {[$editor get 1.0 end-1c] eq ""} "Hard mode supplied starter code"
assert {[$editor cget -background] eq "#ffffff"} "Light theme missing"
after 0 {.assistwarning.body.today invoke}
toggleHint
assert {[winfo manager .panes.task.content.hint] eq "pack"} "Hint did not open"
assert {$locked && [exec $engine assisted 101002] eq "1"} "Hint did not lock rating"
assert {[string match *warning|today* [exec $engine settings]]} "Today preference was not saved"
toggleHint
assert {[winfo manager .panes.task.content.hint] eq "" && $locked} "Hiding hint cleared lock"
showMaterial
assert {[winfo exists .material]} "Material did not open while warning was suppressed"
assert {[llength [.material.body.text tag ranges inline]] > 0} "Material inline code missing"
assert {[llength [.material.body.text tag ranges example]] > 0} "Material example code missing"
destroy .material
$editor insert end {print("Kissa")}
runCode check
vwait busy
assert {$status eq "Oikein! ✓"} "Correct code in hard mode rejected"
assert {$rating eq "hard" && [.result.body.ratings.easy.choice cget -state] eq "disabled"} "Assisted rating was editable"
assert {[.result.body.next cget -state] eq "normal"} "Locked rating could not advance"
.result.body.next invoke
assert {$current == 101003 && [exec $engine assisted 101002] eq "0"} "Assistance lock did not reset after review"
assert {[winfo manager .panes.task.content.hint] eq "" && [$editor get 1.0 end-1c] eq ""} "New exercise did not use configured defaults"
showMaterial
assert {[winfo exists .material] && $locked} "Material alone did not lock rating"
destroy .material
showSettings
.settings.body.warning_always invoke
.settings.body.theme_dark invoke
.settings.body.mode_normal invoke
.settings.body.save invoke
assert {[$editor cget -background] eq "#111820" && [$editor get 1.0 end-1c] ne ""} "Normal/dark settings not applied"
after 0 {.assistwarning.body.never invoke}
toggleHint
assert {[string match *warning|never* [exec $engine settings]]} "Permanent suppression not saved"
# Force a due review in this disposable state and ensure it takes precedence over new tasks.
set db [file join $::env(XDG_STATE_HOME) oppikone trainer.sqlite3]
exec sqlite3 $db {UPDATE reviews SET due=unixepoch()-1 WHERE id=101001}
nextLesson
assert {$current == 101001} "Due review did not take priority"
# Validate selection and subsequent course order separately from password authentication.
nextLesson 105
assert {[string first "\tpass" [$editor get 1.0 end-1c]] >= 0} "Starter code does not use a literal tab"
nextLesson 704
assert {[dict get $exerciseSection $current] == 704} "Section jump selected the wrong section"
assert {[string match "Osa 7*" $sectionLabel]} "Jumped section heading missing"
assert {[exec $engine completed] eq "101001\n101002"} "Section jump changed completion records"
set preferences [dict replace $preferences start_section 704]
exec sqlite3 $db {UPDATE reviews SET due=unixepoch()+3600}
nextLesson
assert {[dict get $exerciseSection $current] == 704} "Resume did not respect start section"
puts "GUI section order, highlighting, attribution, checking, assistance, ratings and settings verified"
exit 0
