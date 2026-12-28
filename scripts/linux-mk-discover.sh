#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# @file
# @brief Discovers Linux kernel buildfiles
#
# @license MIT License 

# @brief top directory
TOP_DIR="${0%/*}"

# @brief Prints help message and exits with EINVAL
# @return Nothing
usage()
{
    cat <<EOF
Discovers Linux kernel buildfiles

Usage: ${0##*/} [options] <target>

Options:
    -h, --help     Print Help (this message) and exit
EOF
    exit 22 # EINVAL: Invalid argument
}

while true; do
    case $1 in
        -h|--help)
            usage
            ;;
        *)
            break
            ;;
    esac
done

[ "$#" -lt 1 ] && usage

# @brief path to linux kernel sources
kernel_dir="$1"
set -euo pipefail

if [ ! -d "${kernel_dir}" ]; then
    echo "failed to discover linux kernel buildfiles - unable to find sources at ${kernel_dir}"
    exit 2 # ENOENT: No such file or directory
fi

find "${kernel_dir}" -type f \( -name 'Makefile' -or -name 'Kbuild' -or \
    -name 'Makefile.*' -or -name 'Kbuild.*' -or -name '*.mk' \)
