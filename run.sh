# Function to execute once Ctrl+C is pressed
# Closes both the backend and frontend processes
cleanup() {
    kill $BACKEND_PID $FRONTEND_PID
    exit 0
}
trap cleanup SIGINT

source .venv/bin/activate

# Start the backend
# Output is redirected to /dev/null to avoid showing the errors once the script restarts
watchmedo auto-restart --patterns="*.py" --recursive -- python3 backend/backend.py > /dev/null 2>&1 &
BACKEND_PID=$!

# Start the frontend
# Output is redirected to /dev/null for consistency with the above :)
# We have to change the directory for the script to find the corrent html files
cd frontend
python3 frontend.py > /dev/null 2>&1 &
FRONTEND_PID=$!

wait
