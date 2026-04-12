# Function to execute once Ctrl+C is pressed.
# Closes both the backend and frontend processes.
cleanup() {
    kill $BACKEND_PID $FRONTEND_PID
    exit 0
}
trap cleanup SIGINT

source .venv/bin/activate

# Start the backend.
python3 -O -u -m backend.backend > backend/backend.log 2>&1 &
BACKEND_PID=$!

# Start the frontend.
# We have to change the directory for the script to find the corrent html files.
cd frontend
python -u -m http.server 8000 > frontend.log 2>&1 &
FRONTEND_PID=$!

echo "live at http://localhost:8000"

wait
