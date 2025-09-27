"""Application constants and default values."""

# Default sampling rate for postural analysis
DEFAULT_SAMPLING_RATE = 200

# Default key points for phase analysis
DEFAULT_KEY_POINTS = [
    'Start', 'BS_Start', 'BS_Peak', 
    'Phase1_start', 'Phase1_End', 'Phase2_End',
    'fin_BS_Peak', 'start_quiet_fin', 'End'
]

# Default color scheme for phase markers
DEFAULT_COLORS = {
    'Start': '#2c3e50',
    'BS_Start': '#3498db', 
    'BS_Peak': '#e74c3c',
    'Phase1_start': '#f39c12',
    'Phase1_End': '#27ae60',
    'Phase2_End': '#9b59b6',
    'fin_BS_Peak': '#e67e22',
    'start_quiet_fin': '#1abc9c',
    'End': '#34495e'
}

# Server defaults
DEFAULT_HOST = '127.0.0.1'
DEFAULT_PORT = 8052
DEFAULT_DEBUG = False

