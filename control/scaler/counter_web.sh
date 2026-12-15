#!/usr/bin/env bash
set -euo pipefail

case "${1:-}" in
    start|stop|status) ;;
    *)
        echo "使い方: $0 {start|stop|status}" >&2
        exit 2
        ;;
esac

scaler_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
server="$scaler_dir/counter_web.py"
state_dir="${XDG_STATE_HOME:-$HOME/.local/state}/gensan-scaler"
pid_file="$state_dir/counter_web.pid"
log_file="$state_dir/counter_web.log"

umask 077
mkdir -p -- "$state_dir"
exec 9>"$state_dir/control.lock"
flock 9

is_running() {
    local -a argv=()
    [[ "$pid" =~ ^[1-9][0-9]*$ ]] || return 1
    { mapfile -d '' -t argv < "/proc/$pid/cmdline"; } 2>/dev/null || return 1
    [[ "${argv[0]:-}" == python3 && "${argv[1]:-}" == "$server" ]]
}

pid=""
if [[ -f "$pid_file" ]]; then
    read -r pid < "$pid_file" || pid=""
fi

case "$1" in
    start)
        if is_running; then
            echo "起動済みです (PID $pid)。"
            exit 0
        fi
        [[ -f "$server" ]] || { echo "ファイルがありません: $server" >&2; exit 1; }

        # バックグラウンドでも SIGINT を受け取り、Python 側で GPIO を解放する。
        nohup env --default-signal=INT python3 "$server" \
            </dev/null >>"$log_file" 2>&1 9>&- &
        pid=$!
        printf '%s\n' "$pid" > "$pid_file"
        sleep 0.3
        if ! is_running; then
            rm -f -- "$pid_file"
            echo "起動に失敗しました。ログ: $log_file" >&2
            exit 1
        fi
        echo "起動しました (PID $pid)。ログ: $log_file"
        ;;
    stop)
        if ! is_running; then
            rm -f -- "$pid_file"
            echo "停止中です。"
            exit 0
        fi
        kill -INT "$pid"
        for ((attempt = 0; attempt < 50; attempt++)); do
            if ! is_running; then
                rm -f -- "$pid_file"
                echo "停止しました。"
                exit 0
            fi
            sleep 0.1
        done
        echo "停止を確認できませんでした (PID $pid)。ログ: $log_file" >&2
        exit 1
        ;;
    status)
        if is_running; then
            echo "起動中です (PID $pid)。ログ: $log_file"
        else
            echo "停止中です。ログ: $log_file"
            exit 1
        fi
        ;;
esac
