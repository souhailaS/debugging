#!/bin/bash

echo "Stopping all microservices..."

if [ -f .service_pids ]; then
    PIDS=$(cat .service_pids)
    for PID in $PIDS; do
        if kill -0 $PID 2>/dev/null; then
            echo "Stopping process $PID..."
            kill $PID
        fi
    done
    rm .service_pids
    echo "All services stopped."
else
    echo "No service PIDs file found."
    echo "Attempting to kill by port..."

    for PORT in 5000 5001 5002 5003 5004 5005; do
        PID=$(lsof -ti:$PORT)
        if [ ! -z "$PID" ]; then
            echo "Killing process on port $PORT (PID: $PID)"
            kill $PID
        fi
    done
fi

echo "Done."
