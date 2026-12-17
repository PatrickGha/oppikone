install_packages() {
    local manifest package
    local -a packages=()
    for manifest in installer/packages/{desktop,education,oppikone}.txt; do
        while read -r package; do
            [[ -z $package || $package == \#* ]] && continue
            packages+=("$package")
        done < "$manifest"
    done
    run apt-get update
    run env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-remove --no-install-recommends "${packages[@]}"
}
