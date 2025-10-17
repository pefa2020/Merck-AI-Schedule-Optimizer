from datetime import datetime
from date_handling import date_format

def calculate_duration(start_str, finish_str):
    start = datetime.strptime(start_str, date_format)
    finish = datetime.strptime(finish_str, date_format)
    return (finish - start).days