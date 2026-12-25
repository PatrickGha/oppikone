# Reference LXQt desktop

The profile contains the portable, Finnish LXQt 2.1 desktop preferences from
the Debian 13 development VM. It includes the Leech palette and panel, PCManFM-Qt
desktop and file manager, power preferences, LXQt actions, QTerminal settings
and shortcuts, FeatherPad preferences, and the Openbox window manager profile.
QTerminal resolves its bookmark path from the user's own configuration
directory. Session history, bookmarks, monitor identifiers, saved screen
positions and user data are excluded.

The files in `profile/` are installed relative to each user's XDG configuration
directory. The main panel uses the Debian LXQt panel plugin order. The
VM's Debian command shortcuts are included explicitly alongside the 32
registered LXQt actions. LXQt 2.1 skips the system command defaults when
loading an existing per-user shortcut file. Openbox uses the same keys as
the VM, with PCManFM-Qt handling the file manager and LXQt owning Print. The installer writes the settings as the user, and repeats
them before the next LXQt login to handle an already running session. The
first previous copy of each replaced settings file is saved under
`~/.config/oppikone/before-vm-profile/`.

The Openbox configuration comes from Debian's openbox 3.6.1-12+b2 package
(`/etc/xdg/openbox/rc.xml`). See `openbox-copyright` and `openbox-COPYING`.
The system command shortcuts come from Debian's lxqt-globalkeys 2.1.0-2
(`/etc/xdg/lxqt/globalkeyshortcuts.conf/globalkeyshortcuts.conf`).
See `lxqt-globalkeys-copyright` and `lxqt-globalkeys-COPYING`.
