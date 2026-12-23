configure_child_network() {
    run install -d -m 0755 /usr/local/sbin /etc/polkit-1/rules.d
    run install -m 0755 "$repo/installer/network/oppikone-internet" /usr/local/sbin/
    run install -m 0644 "$repo/installer/network/20-oppikone-network.rules" /etc/polkit-1/rules.d/
    run install -m 0644 "$repo/installer/systemd/oppikone-network.service" /etc/systemd/system/
    run systemctl daemon-reload
    run systemctl enable oppikone-network.service
    run systemctl restart oppikone-network.service
}
