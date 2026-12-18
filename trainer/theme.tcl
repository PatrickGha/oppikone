# Shared Tk palette and styles for Kisakirjoittaja and Koodipaja.
proc oppikoneTheme {theme} {
    if {$theme eq "dark"} {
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
        ttk::style configure Settings.TButton -padding {6 4} -font SettingsIconFont
        ttk::style configure TCheckbutton -indicatorcolor $text -padding 5
        ttk::style map TCheckbutton -indicatorcolor {selected #73c8a9} -background [list active $active]
        ttk::style configure TSpinbox -fieldbackground $text -foreground $fg -arrowcolor $fg -insertcolor $fg
        ttk::style configure TEntry -fieldbackground $text -foreground $fg -insertcolor $fg
        ttk::style configure TScrollbar -background $border -troughcolor $text -arrowcolor $fg
        ttk::style map TScrollbar -background [list active $active]
        ttk::style configure TRadiobutton -indicatorcolor $text -padding 5
        ttk::style map TRadiobutton -indicatorcolor {selected #73c8a9} -background [list active $active]
        ttk::style configure Muted.TLabel -foreground $muted
        ttk::style configure Success.TLabel -foreground $success
    }
    return $colors
}

font configure TkDefaultFont -size 11
font configure TkHeadingFont -size 11 -weight bold
font configure TkFixedFont -size 12
font create SettingsIconFont -family [font actual TkDefaultFont -family] -size 16
