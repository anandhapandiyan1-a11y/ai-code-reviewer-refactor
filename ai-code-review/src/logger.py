import sys

__all__ = [
    "colors",
    "log_success",
    "log_error",
    "log_warning",
    "log_info",
    "log_highlight",
    "log_step"
]

class colors:
    """ANSI color codes for terminal styling."""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    CYAN = "\033[36m"
    MAGENTA = "\033[35m"
    WHITE = "\033[37m"

def log_success(message: str) -> None:
    """Print success message in green."""
    print(f"{colors.GREEN}PASS{colors.RESET} {message}")

def log_error(message: str) -> None:
    """Print error message in red."""
    print(f"{colors.RED}FAIL{colors.RESET} {message}")

def log_warning(message: str) -> None:
    """Print warning message in yellow."""
    print(f"{colors.YELLOW}WARN{colors.RESET} {message}")

def log_info(message: str) -> None:
    """Print info message in blue."""
    print(f"{colors.BLUE}INFO{colors.RESET} {message}")

def log_highlight(message: str) -> None:
    """Print highlight message in cyan."""
    print(f"{colors.CYAN}HINT{colors.RESET} {message}")

def log_step(message: str) -> None:
    """Print step message in white bold."""
    print(f"{colors.BOLD}{colors.WHITE}STEP{colors.RESET} {message}")