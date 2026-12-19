install_packages() {
    local manifest package
    local -a packages=()
    for manifest in installer/packages/{desktop,education,oppikone}.txt; do
        while read -r package; do
            [[ -z $package || $package == \#* ]] && continue
            # A previously installed Debian rustup conflicts with rustc. The
            # isolated toolchain also supplies Koodipaja's compiler in that case.
            [[ $package == rustc && $system_rustup == true ]] && continue
            packages+=("$package")
        done < "$manifest"
    done
    run apt-get update
    run env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-remove --no-install-recommends "${packages[@]}"
}
