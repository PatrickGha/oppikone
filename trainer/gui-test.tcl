# Run with wish and the absolute path to a built trainer as the argument.
wm withdraw .
source [file join [file dirname [lindex $argv 0]] trainer.tcl]
.bar.choice current 1
selectLesson
$editor delete 1.0 end
$editor insert end {print(1+2)}
runCode
after 8000 {puts stderr "GUI test timed out"; exit 1}
vwait busy
if {$status ne "Oikein! ✓" || [string trim [$output get 1.0 end]] ne "3"} {
    puts stderr "Unexpected result: $status / [$output get 1.0 end]"
    exit 1
}
puts "GUI run and result verified"
exit 0
