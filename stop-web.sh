#!/bin/bash
#
# Stop the RAG CLI Web Application
# Cleanly shuts down both backend and frontend services
#

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PID_FILE="$SCRIPT_DIR/.web-pids"

# How long to wait for a graceful exit before escalating to SIGKILL
TERM_TIMEOUT=10

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

# Print a PID and all of its descendants, deepest first.
#
# `npm run dev` spawns `sh -c vite`, which spawns the node process that actually
# binds port 5173. Killing only the recorded npm PID orphans those children and
# leaves the port held, so we always terminate the whole tree. Descendants must
# be collected *before* anything is killed - once a parent dies its children are
# reparented to init and the relationship is lost.
collect_tree() {
    local pid="$1" child
    for child in $(pgrep -P "$pid" 2>/dev/null); do
        collect_tree "$child"
    done
    echo "$pid"
}

# True if $1 is alive and its command line still matches $2.
#
# Guards against a stale .web-pids whose PIDs have been recycled by unrelated
# processes - without this we could signal something we never started.
pid_matches() {
    local pid="$1" pattern="$2" args
    kill -0 "$pid" 2>/dev/null || return 1
    args="$(ps -p "$pid" -o args= 2>/dev/null)" || return 1
    [[ "$args" == *"$pattern"* ]]
}

# True if something is listening on TCP port $1.
port_in_use() {
    local port="$1"
    if command -v ss &> /dev/null; then
        ss -ltn 2>/dev/null | grep -qE "[:.]${port}[[:space:]]"
    elif command -v lsof &> /dev/null; then
        lsof -iTCP:"$port" -sTCP:LISTEN -t &> /dev/null
    else
        return 1  # cannot tell; assume free
    fi
}

# Terminate a process tree: SIGTERM, wait, then SIGKILL anything left.
# Returns 0 if it stopped something, 1 if nothing was running.
stop_tree() {
    local root="$1" label="$2"
    local tree alive="" still="" p waited

    tree="$(collect_tree "$root")"

    for p in $tree; do
        kill -0 "$p" 2>/dev/null && alive="$alive $p"
    done

    if [ -z "$alive" ]; then
        echo -e "  ${label} already stopped."
        return 1
    fi

    echo -e "  Stopping ${label} (PIDs:${alive})..."
    # shellcheck disable=SC2086
    kill $alive 2>/dev/null

    waited=0
    while [ "$waited" -lt "$((TERM_TIMEOUT * 5))" ]; do
        still=""
        for p in $alive; do
            kill -0 "$p" 2>/dev/null && still="$still $p"
        done
        [ -z "$still" ] && return 0
        sleep 0.2
        waited=$((waited + 1))
    done

    echo -e "  ${YELLOW}${label} did not exit in ${TERM_TIMEOUT}s; sending SIGKILL...${NC}"
    # shellcheck disable=SC2086
    kill -9 $still 2>/dev/null
    sleep 0.5
    return 0
}

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

echo -e "${BLUE}Stopping RAG CLI Web Application...${NC}"
echo ""

STOPPED=0

if [ -f "$PID_FILE" ]; then
    # Read with word splitting rather than `mapfile`, which needs bash 4+
    # (macOS still ships bash 3.2).
    # shellcheck disable=SC2207
    PIDS=($(cat "$PID_FILE"))
    BACKEND_PID="${PIDS[0]}"
    FRONTEND_PID="${PIDS[1]}"

    # Only trust a recorded PID if it still looks like the process we started.
    if [ -n "$BACKEND_PID" ] && pid_matches "$BACKEND_PID" "backend.main:app"; then
        stop_tree "$BACKEND_PID" "backend" && STOPPED=$((STOPPED + 1))
    elif [ -n "$BACKEND_PID" ]; then
        echo -e "  Backend (PID: $BACKEND_PID) is not running."
    fi

    if [ -n "$FRONTEND_PID" ] && pid_matches "$FRONTEND_PID" "npm"; then
        stop_tree "$FRONTEND_PID" "frontend" && STOPPED=$((STOPPED + 1))
    elif [ -n "$FRONTEND_PID" ]; then
        echo -e "  Frontend (PID: $FRONTEND_PID) is not running."
    fi

    rm -f "$PID_FILE"
else
    echo -e "${YELLOW}No PID file found. Services may not be running.${NC}"
    echo ""
    echo "Searching for running services..."
fi

# Sweep for anything still running for THIS project, whether or not the PID file
# was present - covers a stale/absent PID file and services started by hand.
# Both patterns are scoped so other projects (and unrelated uvicorn apps) are
# left alone.
BACKEND_PIDS=$(pgrep -f "uvicorn backend.main:app" 2>/dev/null || true)
FRONTEND_PIDS=$(pgrep -f "${SCRIPT_DIR}/frontend/node_modules/.bin/vite" 2>/dev/null || true)

for pid in $BACKEND_PIDS; do
    stop_tree "$pid" "backend (stray PID $pid)" && STOPPED=$((STOPPED + 1))
done

for pid in $FRONTEND_PIDS; do
    stop_tree "$pid" "frontend (stray PID $pid)" && STOPPED=$((STOPPED + 1))
done

echo ""

# Confirm the ports are actually released, so an immediate ./start-web.sh works.
PORTS_BUSY=0
for port in 8000 5173; do
    if port_in_use "$port"; then
        echo -e "${RED}Warning: port ${port} is still in use.${NC}"
        PORTS_BUSY=1
    fi
done

if [ "$PORTS_BUSY" -eq 1 ]; then
    echo -e "${YELLOW}Something outside this project may be holding the port.${NC}"
    echo -e "Inspect with: ${GREEN}ss -ltnp | grep -E '8000|5173'${NC}"
    echo ""
    exit 1
fi

if [ $STOPPED -gt 0 ]; then
    echo -e "${GREEN}RAG CLI Web Application stopped.${NC}"
else
    echo -e "${YELLOW}No running services were found.${NC}"
fi
echo ""
