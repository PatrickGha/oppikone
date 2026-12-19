# Shared native palette inspired by Keybr's public light and dark themes.
proc oppikoneTheme {theme} {
    if {$theme eq "dark"} {
        set colors [dict create bg #333333 fg #c6c1c1 text #2e2e2e border #484646 button #484646 active #565353 accent #6c6666 accentActive #7a7474 muted #9f9999 success #91c69a selection #575d6c disabled #777272 comment #b49b9b string #88c488 number #c19adf keyword #83b3e8 operator #a9c5e0 wrong #f2ca62]
    } else {
        set colors [dict create bg #f4f0f0 fg #282640 text #faf7f7 border #e2dada button #ebe5e5 active #ded6d6 accent #3d475c accentActive #525f75 muted #615e77 success #2a7e21 selection #3d475c disabled #938e9a comment #796262 string #347a39 number #763a9e keyword #285d9a operator #3d475c wrong #906300]
    }
    dict with colors {
        tk_setPalette background $bg foreground $fg activeBackground $active activeForeground $fg \
            selectBackground $selection selectForeground #ffffff highlightColor $selection highlightBackground $border
        foreach {option value} [list background $text foreground $fg insertBackground $fg selectBackground $selection selectForeground #ffffff relief flat highlightThickness 0 padX 12 padY 10] {
            option add *Text.$option $value
        }
        ttk::style theme use clam
        ttk::style configure . -font TkDefaultFont -background $bg -foreground $fg -bordercolor $border -lightcolor $border -darkcolor $border
        ttk::style configure TButton -background $button -foreground $fg -padding {12 7} -relief flat
        ttk::style map TButton -background [list disabled $bg pressed $border active $active] -foreground [list disabled $disabled]
        ttk::style configure Accent.TButton -background $accent -foreground #ffffff
        ttk::style map Accent.TButton -background [list disabled $bg pressed $accent active $accentActive] -foreground [list disabled $disabled]
        ttk::style configure Settings.TButton -padding {6 4} -font SettingsIconFont
        ttk::style configure TCheckbutton -indicatorcolor $text -padding 5
        ttk::style map TCheckbutton -indicatorcolor [list selected $accent] -background [list active $active]
        ttk::style configure TSpinbox -fieldbackground $text -foreground $fg -arrowcolor $fg -insertcolor $fg
        ttk::style configure TEntry -fieldbackground $text -foreground $fg -insertcolor $fg
        ttk::style configure TCombobox -fieldbackground $text -foreground $fg -arrowcolor $fg -selectbackground $selection -selectforeground #ffffff
        ttk::style map TCombobox -fieldbackground [list readonly $text] -foreground [list readonly $fg]
        ttk::style configure TScrollbar -background $border -troughcolor $text -arrowcolor $fg
        ttk::style map TScrollbar -background [list active $active]
        ttk::style configure TRadiobutton -indicatorcolor $text -padding 5
        ttk::style map TRadiobutton -indicatorcolor [list selected $accent] -background [list active $active]
        ttk::style configure TNotebook -background $bg -bordercolor $border -tabmargins {2 2 2 0}
        ttk::style configure TNotebook.Tab -background $button -foreground $fg -padding {9 7}
        ttk::style map TNotebook.Tab -background [list selected $bg active $active]
        ttk::style configure TProgressbar -background $success -troughcolor $border -bordercolor $border
        ttk::style configure Muted.TLabel -foreground $muted
        ttk::style configure Success.TLabel -foreground $success
    }
    return $colors
}

# Use the same font families as Keybr. Fall back on other platforms where
# the system-wide installer has not provisioned these fonts yet.
set sans [font actual TkDefaultFont -family]
set mono [font actual TkFixedFont -family]
if {"Open Sans" in [font families]} {set sans "Open Sans"}
if {"Ubuntu Mono" in [font families]} {set mono "Ubuntu Mono"}
foreach name {TkDefaultFont TkTextFont TkMenuFont TkCaptionFont TkSmallCaptionFont TkIconFont TkTooltipFont} {
    font configure $name -family $sans -size 11
}
font configure TkHeadingFont -family $sans -size 12 -weight bold
font configure TkFixedFont -family $mono -size 13
# The cog glyph is provided by the system's fallback font.
font create SettingsIconFont -family [font actual TkDefaultFont -family] -size 16
unset sans mono
