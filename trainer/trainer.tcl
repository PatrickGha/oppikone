package require Tk
set engine [lindex $argv 0]
wm title . "Koodipaja"
wm geometry . 840x520
wm minsize . 560 360

proc readSettings {} {
    global engine preferences
    set preferences [dict create mode normal theme dark warning always start_section 101]
    foreach row [split [exec $engine settings] "\n"] {
        if {$row eq ""} continue
        lassign [split $row |] key value
        dict set preferences $key $value
    }
}
proc applyTheme {} {
    global preferences editor output colors
    if {[dict get $preferences theme] eq "dark"} {
        set colors [dict create bg #202a35 fg #e5edf5 text #111820 border #344353 button #304257 active #3c526b muted #a9bacb success #80d8b3 selection #385b79 disabled #8290a0 comment #91a5b6 string #a6d9a1 number #f2c084 keyword #c5a5f2 operator #82c9ea]
    } else {
        set colors [dict create bg #eef2f6 fg #233142 text #ffffff border #c1ccd7 button #dde6ef active #c5d6e6 muted #526478 success #216b4b selection #4073a1 disabled #77869a comment #63788d string #28743d number #985500 keyword #7136a0 operator #176a8d]
    }
    dict with colors {
        tk_setPalette background $bg foreground $fg activeBackground $active activeForeground $fg \
            selectBackground $selection selectForeground #ffffff highlightColor $selection highlightBackground $border
        foreach {option value} [list background $text foreground $fg insertBackground $fg selectBackground $selection selectForeground #ffffff relief flat highlightThickness 0 padX 10 padY 8] {
            option add *Text.$option $value
        }
        ttk::style theme use clam
        ttk::style configure . -background $bg -foreground $fg -bordercolor $border -lightcolor $border -darkcolor $border
        ttk::style configure TButton -background $button -foreground $fg -padding {12 7}
        ttk::style map TButton -background [list disabled $bg pressed $border active $active] -foreground [list disabled $disabled]
        ttk::style configure Accent.TButton -background #31705b -foreground #ffffff
        ttk::style map Accent.TButton -background [list disabled $bg pressed #275a49 active #3c846d] -foreground [list disabled $disabled]
        ttk::style configure TScrollbar -background $border -troughcolor $text -arrowcolor $fg
        ttk::style map TScrollbar -background [list active $active]
        ttk::style configure TRadiobutton -indicatorcolor $text -padding 5
        ttk::style map TRadiobutton -indicatorcolor {selected #73c8a9} -background [list active $active]
        ttk::style configure Muted.TLabel -foreground $muted
        ttk::style configure Success.TLabel -foreground $success
        foreach pane {.panes .panes.left} {
            if {[winfo exists $pane]} {$pane configure -background $border}
        }
        if {[winfo exists .panes.task.scroll]} {
            .panes.task.scroll configure -background $bg
            foreach part {task hint} {
                set widget .panes.task.content.$part
                $widget configure -background $bg -foreground $fg
                $widget tag configure inline -foreground $operator -font InlineCodeFont
            }
        }
        if {[info exists editor]} {
            foreach widget [list $editor $output] {
                $widget configure -background $text -foreground $fg -insertbackground $fg -selectbackground $selection -selectforeground #ffffff
            }
            foreach tag {comment string number keyword operator} {
                $editor tag configure $tag -foreground [dict get $colors $tag]
            }
        }
    }
}
readSettings
applyTheme
font configure TkDefaultFont -size 11
font configure TkHeadingFont -size 11 -weight bold
font configure TkFixedFont -size 12
font create InlineCodeFont -family [font actual TkFixedFont -family] -size 11 -weight bold

proc decode {hex} { encoding convertfrom utf-8 [binary decode hex $hex] }
set ids {}
set sections {}
set sectionLabels {}
set exerciseSection [dict create]
foreach row [split [exec $engine sections] "\n"] {
    lassign [split $row |] sectionId part number title exercises
    lappend sections $sectionId
    lappend sectionLabels "Osa $part · $number. [decode $title]"
    set sectionExercises($sectionId) [split $exercises ,]
    foreach id $sectionExercises($sectionId) {
        lappend ids $id
        dict set exerciseSection $id $sectionId
    }
}
proc loadLesson {id} {
    global engine lesson
    lassign [split [exec $engine lesson $id] |] title task hint starter material part number section source input credits position total
    set lesson($id) [list [decode $title] [decode $task] [decode $hint] [decode $starter] [decode $material] $part $number [decode $section] [decode $source] [decode $input] [decode $credits] $position $total]
}
set current ""
set busy 0
set status ""
set title ""
ttk::frame .bar -padding 6
ttk::label .bar.label -textvariable title -font TkHeadingFont
ttk::button .bar.run -text "Suorita (F5)" -command {runCode run}
ttk::button .bar.check -style Accent.TButton -text "Tarkista (F6)" -command {runCode check}
ttk::label .bar.status -textvariable status
pack .bar.label -side left -padx 4
pack .bar.check .bar.run -side right -padx 4
pack .bar.status -side left -padx 4
pack .bar -fill x
panedwindow .panes -orient horizontal -sashwidth 7 -showhandle 0 -background [dict get $colors border] -relief flat -borderwidth 0
panedwindow .panes.left -orient vertical -sashwidth 7 -showhandle 0 -background [dict get $colors border] -relief flat -borderwidth 0
foreach {name label} {editor Ohjelma output Tuloste} {
    set pane .panes.left.$name
    ttk::frame $pane
    ttk::label $pane.label -text $label -font TkHeadingFont -padding {10 5}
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
set tabWidth [font measure TkFixedFont "0000"]
$editor configure -tabs [list $tabWidth]
foreach tag {comment string number keyword operator} {
    $editor tag configure $tag -foreground [dict get $colors $tag]
}
$editor tag raise sel
bind $editor <<Modified>> scheduleHighlight

ttk::frame .panes.task -padding 8
ttk::button .panes.task.settings -text "⚙ Asetukset" -command showSettings
pack .panes.task.settings -side bottom -anchor w -pady 4
canvas .panes.task.scroll -background [dict get $colors bg] -highlightthickness 0 -borderwidth 0 -yscrollcommand {.panes.task.scrollbar set}
ttk::scrollbar .panes.task.scrollbar -command {.panes.task.scroll yview}
pack .panes.task.scrollbar -side right -fill y
pack .panes.task.scroll -fill both -expand 1
ttk::frame .panes.task.content -padding 4
set taskWindow [.panes.task.scroll create window 0 0 -anchor nw -window .panes.task.content]
ttk::label .panes.task.content.section -textvariable sectionLabel -style Muted.TLabel -wraplength 200 -justify left
ttk::label .panes.task.content.htask -text "Tehtävä" -font TkHeadingFont
text .panes.task.content.task -font TkDefaultFont -background [dict get $colors bg] -wrap word -height 1 -width 1 -padx 0 -pady 0 -cursor arrow -state disabled
pack .panes.task.content.section .panes.task.content.htask -anchor w -pady 4
pack .panes.task.content.task -fill x -pady 4
ttk::button .panes.task.content.tip -text "Näytä vihje" -command toggleHint
text .panes.task.content.hint -font TkDefaultFont -background [dict get $colors bg] -wrap word -height 1 -width 1 -padx 0 -pady 0 -cursor arrow -state disabled
foreach part {task hint} {
    .panes.task.content.$part tag configure inline -foreground [dict get $colors operator] -font InlineCodeFont
    bind .panes.task.content.$part <Configure> [list after idle [list resizeRichText .panes.task.content.$part]]
}
ttk::button .panes.task.content.material -text "Lue oppimateriaalia" -command showMaterial
ttk::label .panes.task.content.lock -textvariable lockText -style Muted.TLabel -wraplength 200 -justify left
ttk::button .panes.task.content.credits -text "Lähde ja tekijät" -command showCredits
pack .panes.task.content.tip .panes.task.content.material .panes.task.content.lock .panes.task.content.credits -anchor w -pady 5
bind .panes.task.scroll <Configure> {
    .panes.task.scroll itemconfigure $taskWindow -width %w
    foreach part {section lock} {.panes.task.content.$part configure -wraplength [expr {max(80,%w-12)}]}
}
bind .panes.task.content <Configure> {.panes.task.scroll configure -scrollregion [.panes.task.scroll bbox all]}
foreach widget [list .panes.task.scroll .panes.task.content {*}[winfo children .panes.task.content]] {
    bind $widget <Button-4> {.panes.task.scroll yview scroll -3 units}
    bind $widget <Button-5> {.panes.task.scroll yview scroll 3 units}
}
.panes add .panes.left -minsize 220 -stretch always
.panes add .panes.task -minsize 160 -stretch always
pack .panes -expand 1 -fill both

# Color common code tokens with a small regular expression. No language server
# or additional parser process is needed while the learner types.
proc scheduleHighlight {} {
    global editor highlightTimer
    if {![$editor edit modified]} return
    $editor edit modified 0
    if {[info exists highlightTimer]} {after cancel $highlightTimer}
    set highlightTimer [after 120 highlightEditor]
}
proc highlightEditor {} {
    global editor
    foreach tag {comment string number keyword operator} {$editor tag remove $tag 1.0 end}
    set source [$editor get 1.0 {1.0 + 65536 chars}]
    set pattern {#[^\n]*|"[^"\n]*"|'[^'\n]*'|\m[0-9]+(?:\.[0-9]+)?\M|\m(?:def|return|for|in|if|else|while|pass|import|print|range|True|False|None)\M|[+*/=<>!-]}
    foreach match [regexp -all -inline -indices $pattern $source] {
        lassign $match start end
        set first [string index $source $start]
        if {$first eq "#"} {
            set tag comment
        } elseif {$first in {\" '}} {
            set tag string
        } elseif {[string is digit $first]} {
            set tag number
        } elseif {[string is alpha $first]} {
            set tag keyword
        } else {
            set tag operator
        }
        $editor tag add $tag "1.0 + $start chars" "1.0 + [expr {$end+1}] chars"
    }
}
proc showOutput {s} {
    global output
    $output configure -state normal
    $output delete 1.0 end
    $output insert end $s
    $output configure -state disabled
}
proc enableActions {enabled} {
    set state [expr {$enabled ? "normal" : "disabled"}]
    .bar.run configure -state $state
    .bar.check configure -state $state
    .panes.task.content.tip configure -state $state
    .panes.task.content.material configure -state $state
    .panes.task.content.credits configure -state $state
    .panes.task.settings configure -state [expr {$::busy ? "disabled" : "normal"}]
}
# Highlight familiar Python syntax and quoted code in prose without a markup engine.
proc insertRichText {widget text} {
    set base [$widget index end-1c]
    $widget insert end $text
    set pattern {`[^`\n]+`|(?:\m[A-Za-z_][A-Za-z0-9_]*\M|\m[0-9]+(?:\.[0-9]+)?\M)\s*(?:==|!=|>=|<=|\+=|-=|//|\*\*|[=+*/%<>-])\s*(?:\m[A-Za-z_][A-Za-z0-9_]*\M|\m[0-9]+(?:\.[0-9]+)?\M)|\[[^]\n]+\]|"[^"\n]*"|'[^'\n]*'|\m[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*(?:\([^()\n]*\)|\[[^]\n]*\])|\m[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)+\M|\m(?:print|input|int|float|str|bool|len|range|def|return|for|while|if|elif|else|and|or|not|in|break|continue|pass|import|from|class|self|with|try|except|yield|lambda|True|False|None|append|pop|split|join|sort|read|write|open|sum|min|max|sorted|enumerate|isinstance|staticmethod|super)\M|(?:==|!=|>=|<=|\*\*|//|\+=|-=|[+*/%=<>])}
    foreach match [regexp -all -inline -indices $pattern $text] {
        lassign $match start end
        $widget tag add inline "$base + $start chars" "$base + [expr {$end+1}] chars"
    }
}
proc resizeRichText {widget} {
    if {![winfo exists $widget] || [winfo width $widget] <= 1} return
    set lines [lindex [$widget count -displaylines 1.0 end] 0]
    set lines [expr {max(1,$lines)}]
    if {[$widget cget -height] != $lines} {$widget configure -height $lines}
}
proc renderProse {part text} {
    set widget .panes.task.content.$part
    $widget configure -state normal
    $widget delete 1.0 end
    insertRichText $widget $text
    $widget configure -state disabled
    after idle [list resizeRichText $widget]
}
proc nextLesson {{jump ""}} {
    global engine ids lesson current title task hint material editor status locked lockText preferences initialCode sectionLabel source credits exerciseSection sectionExercises reviewTimer
    if {[info exists reviewTimer]} {after cancel $reviewTimer; unset reviewTimer}
    set review [dict create]
    foreach row [split [exec $engine reviews] "\n"] {
        if {$row eq ""} continue
        lassign [split $row |] id due
        dict set review $id $due
    }
    set now [clock seconds]
    set current ""
    set earliest ""
    # Give due reviews priority over new exercises, in due-date order.
    foreach id $ids {
        if {![dict exists $review $id]} continue
        set due [dict get $review $id]
        if {$earliest eq "" || $due < $earliest} {
            set earliest $due
            if {$due <= $now} {set current $id}
        }
    }
    if {$jump ne ""} {
        # An authorized jump opens the requested section immediately.
        set current [lindex $sectionExercises($jump) 0]
        foreach id $sectionExercises($jump) {
            if {![dict exists $review $id]} {set current $id; break}
        }
    } elseif {$current eq ""} {
        foreach id $ids {
            if {[dict get $exerciseSection $id] >= [dict get $preferences start_section] && ![dict exists $review $id]} {
                set current $id
                break
            }
        }
    }
    $editor configure -state normal
    $editor delete 1.0 end
    pack forget .panes.task.content.hint
    .panes.task.content.tip configure -text "Näytä vihje"
    set locked 0
    set lockText ""
    showOutput ""
    if {$current eq ""} {
        set title "Harjoitukset tehty!"
        set sectionLabel ""
        set task "Olet suorittanut kaikki tällä hetkellä vuorossa olevat tehtävät.\n\nSeuraava kertaus: [clock format $earliest -format {%d.%m.%Y %H:%M:%S}]"
        set hint ""
        renderProse task $task
        renderProse hint $hint
        set status ""
        set material ""
        enableActions 0
        .panes.task.content.material configure -state disabled
        $editor configure -state disabled
        set reviewTimer [after [expr {max(1000, min(60000, ($earliest - $now) * 1000))}] nextLesson]
        return
    }
    loadLesson $current
    lassign $lesson($current) title task hint starter material part number section source input credits position total
    set sectionLabel "Osa $part · $number. $section ($position/$total)"
    if {$input ne ""} {append task "\n\nHarjoitussyöte (annetaan automaattisesti):\n" [string trimright $input "\n"]}
    renderProse task $task
    renderProse hint $hint
    .panes.task.scroll yview moveto 0
    set status ""
    set locked [exec $engine assisted $current]
    updateLockText
    set initialCode [expr {[dict get $preferences mode] eq "hard" ? "" : $starter}]
    $editor insert end $initialCode
    $editor edit reset
    highlightEditor
    enableActions 1
    .panes.task.content.material configure -state normal
    focus $editor
}
proc updateLockText {} {
    global locked lockText
    set lockText [expr {$locked ? "🔒 Arvio lukittu: Vaikea" : ""}]
}
proc useAssistance {} {
    global engine current locked busy preferences
    if {$current eq "" || $busy || [winfo exists .result] || [winfo exists .settings] || [winfo exists .advanced] || [winfo exists .assistwarning]} {return 0}
    if {[catch {exec $engine assist $current} locked] || $locked ne "1"} {
        tk_messageBox -icon error -message "Vihjeen lukitusta ei voitu tallentaa."
        set locked 0
        return 0
    }
    updateLockText
    readSettings
    if {[dict get $preferences warning] eq "always"} {
        toplevel .assistwarning
        wm title .assistwarning "Vihjeet ja oppimateriaali"
        wm transient .assistwarning .
        wm resizable .assistwarning 0 0
        ttk::frame .assistwarning.body -padding 18
        pack .assistwarning.body -fill both -expand 1
        ttk::label .assistwarning.body.message -text "Avasit apua tehtävään. Kun suoritat tehtävän, arvio on automaattisesti Vaikea ja saat uuden kertauksen pian." -wraplength 340 -justify left
        pack .assistwarning.body.message -anchor w -pady 8
        foreach {value label} {always "Selvä" today "Älä näytä enää tänään" never "Älä näytä enää koskaan"} {
            ttk::button .assistwarning.body.$value -text $label -command [list dismissWarning $value]
            pack .assistwarning.body.$value -fill x -pady 3
        }
        grab set .assistwarning
        tkwait window .assistwarning
    }
    return 1
}
proc dismissWarning {value} {
    global engine
    if {$value ne "always"} {
        if {[catch {exec $engine setting warning $value} error]} {
            tk_messageBox -parent .assistwarning -icon error -message $error
            return
        }
    }
    destroy .assistwarning
}
proc toggleHint {} {
    if {[winfo manager .panes.task.content.hint] ne ""} {
        pack forget .panes.task.content.hint
        .panes.task.content.tip configure -text "Näytä vihje"
        return
    }
    if {![useAssistance]} return
    pack .panes.task.content.hint -after .panes.task.content.tip -fill x -pady 4
    after idle {resizeRichText .panes.task.content.hint}
    .panes.task.content.tip configure -text "Piilota vihje"
}
proc showSettings {} {
    global preferences draftSettings busy
    if {$busy || [winfo exists .result] || [winfo exists .assistwarning] || [winfo exists .material] || [winfo exists .advanced]} return
    if {[winfo exists .settings]} {raise .settings; return}
    readSettings
    array set draftSettings $preferences
    toplevel .settings
    wm title .settings "Asetukset"
    wm transient .settings .
    wm resizable .settings 0 0
    ttk::frame .settings.body -padding 18
    pack .settings.body -fill both -expand 1
    foreach {key heading choices} {
        mode "Harjoittelutila" {normal "Normaali – aloituskoodi valmiina" hard "Vaikea – kirjoita kaikki itse"}
        theme "Ulkoasu" {dark "Tumma" light "Vaalea"}
        warning "Ilmoitus Vaikea-arvion lukituksesta" {always "Näytä aina" today "Piilota tänään" never "Älä näytä"}
    } {
        ttk::label .settings.body.h$key -text $heading -font TkHeadingFont
        pack .settings.body.h$key -anchor w -pady {10 3}
        foreach {value label} $choices {
            ttk::radiobutton .settings.body.${key}_$value -text $label -variable draftSettings($key) -value $value
            pack .settings.body.${key}_$value -anchor w
        }
    }
    ttk::button .settings.body.save -style Accent.TButton -text "Tallenna" -command saveSettings
    pack .settings.body.save -fill x -pady {12 0}
    ttk::button .settings.body.advanced -text "🔒 Lisäasetukset" -command openAdvanced
    pack .settings.body.advanced -fill x -pady {8 0}
    grab set .settings
}
proc saveSettings {} {
    global engine draftSettings preferences current lesson editor initialCode
    set oldMode [dict get $preferences mode]
    if {[catch {
        foreach key {mode theme warning} {exec $engine setting $key $draftSettings($key)}
    } error]} {
        tk_messageBox -parent .settings -icon error -message $error
        return
    }
    readSettings
    applyTheme
    if {$current ne "" && $oldMode ne [dict get $preferences mode] && [$editor get 1.0 end-1c] eq $initialCode} {
        set initialCode [expr {[dict get $preferences mode] eq "hard" ? "" : [lindex $lesson($current) 3]}]
        $editor delete 1.0 end
        $editor insert end $initialCode
        $editor edit reset
        highlightEditor
    }
    destroy .settings
}
proc openAdvanced {} {
    global engine advancedChannel
    if {[info exists advancedChannel]} return
    if {[catch {open [list | $engine advanced 2>@1] r+} channel]} {
        tk_messageBox -parent .settings -icon error -message $channel
        return
    }
    set advancedChannel $channel
    fconfigure $channel -blocking 0 -buffering line -encoding utf-8 -translation lf
    .settings.body.advanced configure -state disabled -text "Tunnistetaan ylläpitäjä…"
    .settings.body.save configure -state disabled
    wm protocol .settings WM_DELETE_WINDOW { }
    fileevent $channel readable advancedReady
}
proc closeAdvancedChannel {} {
    global advancedChannel
    if {[info exists advancedChannel]} {
        catch {fileevent $advancedChannel readable {}}
        catch {close $advancedChannel}
        unset advancedChannel
    }
}
proc advancedReady {} {
    global advancedChannel
    if {[gets $advancedChannel response] < 0 && ![eof $advancedChannel]} return
    if {$response ne "ready"} {
        closeAdvancedChannel
        .settings.body.advanced configure -state normal -text "🔒 Lisäasetukset"
        .settings.body.save configure -state normal
        wm protocol .settings WM_DELETE_WINDOW {destroy .settings}
        tk_messageBox -parent .settings -icon error -message [expr {$response eq "" ? "Ylläpitäjän tunnistautuminen epäonnistui." : $response}]
        return
    }
    fileevent $advancedChannel readable {}
    destroy .settings
    showAdvancedDialog
}
proc showAdvancedDialog {} {
    global sections sectionLabels preferences current exerciseSection
    toplevel .advanced
    wm title .advanced "Lisäasetukset – ylläpitäjä"
    wm transient .advanced .
    wm resizable .advanced 0 0
    ttk::frame .advanced.body -padding 18
    pack .advanced.body -fill both -expand 1
    ttk::label .advanced.body.title -text "Siirry kurssin osioon" -font TkHeadingFont
    ttk::label .advanced.body.help -text "Uudet tehtävät alkavat valitusta osiosta. Aiemmat kertaukset säilyvät." -wraplength 400
    ttk::combobox .advanced.body.section -state readonly -values $sectionLabels -width 48
    set selected [dict get $preferences start_section]
    if {$current ne ""} {set selected [dict get $exerciseSection $current]}
    .advanced.body.section current [lsearch -exact $sections $selected]
    ttk::button .advanced.body.jump -style Accent.TButton -text "Siirry osioon" -command applyJump
    ttk::button .advanced.body.cancel -text "Peruuta" -command cancelAdvanced
    pack .advanced.body.title .advanced.body.help .advanced.body.section .advanced.body.jump .advanced.body.cancel -fill x -pady 5
    wm protocol .advanced WM_DELETE_WINDOW cancelAdvanced
    grab set .advanced
}
proc cancelAdvanced {} {
    global advancedChannel
    if {[info exists advancedChannel]} {catch {puts $advancedChannel ""; flush $advancedChannel}}
    closeAdvancedChannel
    destroy .advanced
}
proc applyJump {} {
    global advancedChannel sections chosenSection
    set chosenSection [lindex $sections [.advanced.body.section current]]
    if {$chosenSection eq ""} return
    if {[catch {puts $advancedChannel $chosenSection; flush $advancedChannel} error]} {
        tk_messageBox -parent .advanced -icon error -message $error
        cancelAdvanced
        return
    }
    .advanced.body.jump configure -state disabled
    fileevent $advancedChannel readable jumpFinished
}
proc jumpFinished {} {
    global advancedChannel chosenSection
    if {[gets $advancedChannel response] < 0 && ![eof $advancedChannel]} return
    closeAdvancedChannel
    destroy .advanced
    if {$response ne "ok"} {
        tk_messageBox -icon error -message $response
        return
    }
    readSettings
    nextLesson $chosenSection
}
proc showMaterial {} {
    global title material colors source credits tabWidth
    if {[winfo exists .material]} {raise .material; return}
    if {![useAssistance]} return
    toplevel .material
    wm title .material "Oppimateriaali – $title"
    wm transient .material .
    wm geometry .material 600x440
    ttk::frame .material.body -padding 12
    text .material.body.text -wrap word -font TkDefaultFont -padx 8 -pady 8 -tabs [list $tabWidth] \
        -yscrollcommand {.material.body.scroll set}
    ttk::scrollbar .material.body.scroll -command {.material.body.text yview}
    pack .material.body.scroll -side right -fill y
    pack .material.body.text -expand 1 -fill both
    pack .material.body -expand 1 -fill both
    .material.body.text tag configure inline -foreground [dict get $colors operator] -font InlineCodeFont
    .material.body.text tag configure example -foreground [dict get $colors string] -font TkFixedFont -lmargin1 12 -lmargin2 12
    .material.body.text tag configure section -foreground [dict get $colors operator] -font TkHeadingFont
    set previous ""
    foreach line [split $material "\n"] {
        if {[string match "    *" $line]} {
            # Four spaces mark the example block; remaining indentation is code.
            set code [string range $line 4 end]
            set indent ""
            while {[string match "    *" $code]} {
                append indent "\t"
                set code [string range $code 4 end]
            }
            .material.body.text insert end "$indent$code\n" example
        } elseif {$previous eq "" && [string length $line] < 30 && $line ne ""} {
            .material.body.text insert end "$line\n" section
        } else {
            insertRichText .material.body.text "$line\n"
        }
        set previous $line
    }
    .material.body.text insert end "\nLähde ja tekijät\n" section
    .material.body.text insert end "$source\n\n$credits\n"
    .material.body.text configure -state disabled
    ttk::button .material.close -text "Sulje" -command {destroy .material}
    pack .material.close -pady 8
    grab set .material
    bind .material <Escape> {destroy .material}
}
proc showCredits {} {
    global source credits current
    if {$current eq "" || [winfo exists .credits]} return
    toplevel .credits
    wm title .credits "Lähde ja tekijät"
    wm transient .credits .
    wm geometry .credits 560x360
    text .credits.text -wrap word -font TkDefaultFont -padx 14 -pady 14
    .credits.text insert end "$source\n\n$credits"
    .credits.text configure -state disabled
    pack .credits.text -fill both -expand 1
    ttk::button .credits.close -text "Sulje" -command {destroy .credits}
    pack .credits.close -pady 8
    grab set .credits
}
proc runCode {action} {
    global engine current editor status busy stream received submittedAction
    if {$busy || $current eq "" || [winfo exists .result] || [winfo exists .material] || [winfo exists .settings] || [winfo exists .advanced] || [winfo exists .assistwarning] || [winfo exists .credits]} return
    set code [$editor get 1.0 end-1c]
    if {[catch {open [list | $engine $action $current << $code 2>@1] r} stream]} {
        showOutput $stream
        return
    }
    set submittedAction $action
    set received ""
    set busy 1
    set status [expr {$action eq "check" ? "Tarkistetaan…" : "Suoritetaan…"}]
    enableActions 0
    $editor configure -state disabled
    .panes.task.content.material configure -state disabled
    fconfigure $stream -blocking 0 -encoding utf-8 -translation lf
    fileevent $stream readable receive
}
proc receive {} {
    global stream received status busy submittedAction editor
    append received [read $stream]
    if {![eof $stream]} return
    fileevent $stream readable {}
    catch {close $stream}
    set busy 0
    enableActions 1
    $editor configure -state normal
    .panes.task.content.material configure -state normal
    set newline [string first "\n" $received]
    set result [string range $received 0 [expr {$newline-1}]]
    set rest [string range $received [expr {$newline+1}] end]
    if {$submittedAction eq "check" && $result in {pass retry}} {
        set newline [string first "\n" $rest]
        set feedback [string range $rest 0 [expr {$newline-1}]]
        showOutput [string range $rest [expr {$newline+1}] end]
        set status [expr {$result eq "pass" ? "Oikein! ✓" : "Tehtävä kesken"}]
        showResult $result $feedback
    } elseif {$result in {ok error}} {
        set status [expr {$result eq "ok" ? "Ohjelma päättyi" : "Suoritusvirhe"}]
        showOutput $rest
    } else {
        set status "Suoritusvirhe"
        showOutput $received
        if {$submittedAction eq "check"} {
            showResult retry "Tehtävän tarkistus epäonnistui. Katso tuloste."
        }
    }
}
proc intervalLabel {seconds} {
    if {$seconds < 3600} {return "[expr {$seconds / 60}] minuutin"}
    if {$seconds < 86400} {
        set hours [expr {$seconds / 3600}]
        set minutes [expr {($seconds % 3600) / 60}]
        if {$minutes} {return "$hours t $minutes min"}
        return "$hours tunnin"
    }
    set days [expr {$seconds / 86400}]
    return "$days päivän"
}
proc showResult {result feedback} {
    global rating engine current locked
    set locked [exec $engine assisted $current]
    toplevel .result
    wm title .result "Tehtävän tarkistus"
    wm transient .result .
    wm resizable .result 0 0
    ttk::frame .result.body -padding 20
    pack .result.body -fill both -expand 1
    if {$result eq "pass"} {
        font create ResultHeading -family [font actual TkDefaultFont -family] -size 17 -weight bold
        ttk::label .result.body.heading -text "★ Hienoa, oikein! ★" -font ResultHeading -style Success.TLabel
        ttk::label .result.body.message -text [expr {$locked ? "Tehtävä on valmis! Vihje tai oppimateriaali lukitsi arvion vaikeaksi." : "Tehtävä on valmis. Miltä se tuntui?"}] -wraplength 340 -justify center
        pack .result.body.heading .result.body.message -pady 6
        set rating ""
        ttk::frame .result.body.ratings
        lassign [split [exec $engine intervals $current] |] hardInterval easyInterval
        foreach {value label seconds} [list hard Vaikea $hardInterval easy Helppo $easyInterval] {
            set card .result.body.ratings.$value
            ttk::frame $card -padding {12 5}
            ttk::radiobutton $card.choice -text $label -variable rating -value $value \
                -command {.result.body.next configure -state normal}
            ttk::label $card.interval -text "[intervalLabel $seconds] kuluttua" -style Muted.TLabel
            pack $card.choice $card.interval -anchor center
            pack $card -side left -padx 8
        }
        pack .result.body.ratings -pady 8
        ttk::button .result.body.next -style Accent.TButton -text "Seuraava" -state disabled -command rateAndNext
        pack .result.body.next -pady 8
        if {$locked} {
            set rating hard
            .result.body.ratings.easy.choice configure -state disabled
            .result.body.ratings.easy.interval configure -text "Lukittu"
            .result.body.next configure -state normal
        }
        wm protocol .result WM_DELETE_WINDOW {closeResult}
    } else {
        ttk::label .result.body.heading -text "Tehtävä on vielä kesken" -font TkHeadingFont
        ttk::label .result.body.message -text $feedback -wraplength 320 -justify left
        ttk::button .result.body.next -text "Jatka tehtävää" -command closeResult
        pack .result.body.heading .result.body.message .result.body.next -pady 8
        wm protocol .result WM_DELETE_WINDOW closeResult
    }
    grab set .result
    focus .result
}
proc closeResult {} {
    global editor
    destroy .result
    if {"ResultHeading" in [font names]} {font delete ResultHeading}
    focus $editor
}
proc rateAndNext {} {
    global engine current rating locked
    if {$locked} {set rating hard}
    if {$rating ni {hard easy}} return
    if {[catch {exec $engine rate $current $rating} error]} {
        tk_messageBox -parent .result -icon error -message $error
        return
    }
    closeResult
    nextLesson
}
bind . <F5> {runCode run}
bind . <F6> {runCode check}
nextLesson
