"""
utils/logger.py - Simple Logger Utility
"""

from datetime import datetime


class Logger:
    LEVELS = {"INFO": "ℹ️ ", "WARNING": "⚠️ ", "ERROR": "❌"}

    def _log(self, level: str, message: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        icon = self.LEVELS.get(level, "")
        print(f"  [{timestamp}] {icon} {level}: {message}")

    def info(self, message: str):
        self._log("INFO", message)

    def warning(self, message: str):
        self._log("WARNING", message)

    def error(self, message: str):
        self._log("ERROR", message)