# Source this file in Bash or Zsh. Only the explicitly requested setup edits a
# startup file. Load the generated functions without re-running the user's rc.
if [ "${1:-}" = "--load" ]; then
    # A login Bash may share ~/.profile with POSIX shells.
    shift
elif [ -n "${ZSH_VERSION:-}" ]; then
    command python3 -I "$HOME/.agents/skills/exitti/scripts/setup_shell.py" zsh "${ZDOTDIR:-$HOME}" "$@" || return $?
elif [ -n "${BASH_VERSION:-}" ]; then
    if shopt -q login_shell; then
        command python3 -I "$HOME/.agents/skills/exitti/scripts/setup_shell.py" login "$HOME" "$@" || return $?
    else
        command python3 -I "$HOME/.agents/skills/exitti/scripts/setup_shell.py" bash "$HOME" "$@" || return $?
    fi
else
    printf '%s\n' 'Exitti setup supports Bash and Zsh.' >&2
    return 2
fi

if [ "${1:-}" != "--remove" ]; then
    # Some macOS Bash builds close a process-substitution pipe before the
    # writer has finished. Wait for the local generator to succeed first.
    # It accepts only known CLI names and quotes the absolute launcher path.
    _exitti_shell_block="$(command python3 -I "$HOME/.agents/skills/exitti/scripts/exitti.py" shell "$@")" || return $?
    eval "$_exitti_shell_block"
    unset _exitti_shell_block
fi
