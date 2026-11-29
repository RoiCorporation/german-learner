import json
from datetime import datetime
from constants import *


def update_execution_stats() -> None:
    with open(STATS_FILENAME, "r") as stats_file_read:
        stats_dict = json.load(stats_file_read)
        execution_data = stats_dict["execution_stats"]
        last_date_used = datetime.strptime(
            execution_data["last_date_used"],
            DATETIME_FORMAT
        )

        if 1 >= ((datetime.now() - last_date_used).days):
            # Streak continues, it must be increased
            execution_data["streak_days"] = execution_data["streak_days"] + 1

        else:
            # Streak broken, it must be reset
            execution_data["streak_days"] = 1

        #  Update last date used field to today
        execution_data["last_date_used"] = str(
            datetime.now().strftime(DATETIME_FORMAT)
        )

        with open(STATS_FILENAME, "w") as stats_file_write:
            json.dump(stats_dict, stats_file_write, indent=4)
