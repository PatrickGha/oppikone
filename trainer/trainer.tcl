package require Tk
set engine [lindex $argv 0]
wm title . "Koodipaja"
wm geometry . 840x520
wm minsize . 560 360

proc decode {hex} { encoding convertfrom utf-8 [binary decode hex $hex] }
set ids {}
set titles {}
foreach row [split [exec $engine lessons] "\n"] {
    lassign [split $row |] id title task hint starter
    lappend ids $id
    lappend titles [decode $title]
    set lesson($id) [list [decode $task] [decode $hint] [decode $starter]]
}
set completed [exec $engine completed]
set index 0
set busy 0
ttk::frame .bar -padding 6
ttk::label .bar.label -text "Python   ·   Tehtävä"
ttk::combobox .bar.choice -state readonly -values $titles
.bar.choice current 0
ttk::button .bar.run -text "▶ Suorita" -command runCode
ttk::label .bar.status -textvariable status
pack .bar.label .bar.choice .bar.run .bar.status -side left -padx 4
pack .bar -fill x
panedwindow .panes -orient horizontal -sashwidth 7 -showhandle 1
panedwindow .panes.left -orient vertical -sashwidth 7 -showhandle 1
foreach {name label} {editor Ohjelma output Tuloste} {
    set pane .panes.left.$name
    ttk::frame $pane
    ttk::label $pane.label -text $label
    text $pane.text -width 42 -height 6 -wrap none -font TkFixedFont -undo 1 \
        -yscrollcommand [list $pane.scroll set]
    ttk::scrollbar $pane.scroll -command [list $pane.text yview]
    pack $pane.label -anchor w
    pack $pane.scroll -side right -fill y
    pack $pane.text -fill both -expand 1
    .panes.left add $pane -stretch always -minsize 70
}
set editor .panes.left.editor.text
set output .panes.left.output.text
ttk::frame .panes.task -padding 10
foreach {part label} {task "Tehtävä" hint "Vihje"} {
    ttk::label .panes.task.h$part -text $label -font TkHeadingFont
    ttk::label .panes.task.$part -textvariable $part -wraplength 200 -justify left
    pack .panes.task.h$part .panes.task.$part -anchor w -pady 4
}
bind .panes.task <Configure> {
    foreach part {task hint} { .panes.task.$part configure -wraplength [expr {max(80,%w-24)}] }
}
.panes add .panes.left -minsize 220 -stretch always
.panes add .panes.task -minsize 160 -stretch always
pack .panes -expand 1 -fill both
proc showOutput {s} {
    global output
    $output configure -state normal
    $output delete 1.0 end
    $output insert end $s
    $output configure -state disabled
}
proc selectLesson {} {
    global index ids lesson task hint editor completed status drafts
    set drafts($index) [$editor get 1.0 end-1c]
    set index [.bar.choice current]
    set id [lindex $ids $index]
    lassign $lesson($id) task hint starter
    if {[info exists drafts($index)]} {set starter $drafts($index)}
    $editor delete 1.0 end
    $editor insert end $starter
    $editor edit reset
    set status [expr {$id in $completed ? "Suoritettu ✓" : ""}]
    showOutput ""
}
proc runCode {} {
    global engine ids index editor status busy stream received
    if {$busy} return
    set code [$editor get 1.0 end-1c]
    if {[catch {open [list | $engine run [lindex $ids $index] << $code 2>@1] r} stream]} {
        showOutput $stream
        return
    }
    set received ""
    set busy 1
    set status "Suoritetaan…"
    .bar.run configure -state disabled
    .bar.choice configure -state disabled
    fconfigure $stream -blocking 0 -encoding utf-8 -translation lf
    fileevent $stream readable receive
}
proc receive {} {
    global stream received status ids completed index busy
    append received [read $stream]
    if {![eof $stream]} return
    fileevent $stream readable {}
    close $stream
    set busy 0
    .bar.run configure -state normal
    .bar.choice configure -state readonly
    set newline [string first "\n" $received]
    set result [string range $received 0 [expr {$newline-1}]]
    switch -- $result {
        pass {set status "Oikein! ✓"; lappend completed [lindex $ids $index]}
        retry {set status "Kokeile uudelleen"}
        default {set status "Suoritusvirhe"}
    }
    if {$result in {pass retry error}} {
        showOutput [string range $received [expr {$newline+1}] end]
    } else {showOutput $received}
}
set index -1
bind .bar.choice <<ComboboxSelected>> selectLesson
bind . <F5> runCode
selectLesson
focus $editor
