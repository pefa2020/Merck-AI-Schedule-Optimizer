from datetime import datetime, timedelta

"""
    Got it from : https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/#url=Historical-Data
Monday, January 02	New Year’s Day
Monday, January 16	Birthday of Martin Luther King, Jr.
Monday, February 20	Washington’s Birthday
Monday, May 29	Memorial Day
Monday, June 19	Juneteenth National Independence Day
Tuesday, July 04	Independence Day
Monday, September 04	Labor Day
Monday, October 09	Columbus Day
Friday, November 10	Veterans Day
Thursday, November 23	Thanksgiving Day
Monday, December 25	Christmas Day
    """
national_holidays_2023 = {
    'Mon 01/02/23': 'New Year’s Day',
    'Mon 01/16/23': 'Birthday of Martin Luther King, Jr.',
    'Mon 02/20/23': 'Washington’s Birthday',
    'Mon 05/29/23': 'Memorial Day',
    'Mon 06/19/23': 'Juneteenth National Independence Day',
    'Tue 07/04/23': 'Independence Day',
    'Mon 09/04/23': 'Labor Day',
    'Mon 10/09/23': 'Columbus Day',
    'Fri 11/10/23': 'Veterans Day',
    'Thu 11/23/23': 'Thanksgiving Day',
    'Mon 12/25/23': 'Christmas Day',
}
"""
Monday, January 01	New Year’s Day
Monday, January 15	Birthday of Martin Luther King, Jr.
Monday, February 19 *	Washington’s Birthday
Monday, May 27	Memorial Day
Wednesday, June 19	Juneteenth National Independence Day
Thursday, July 04	Independence Day
Monday, September 02	Labor Day
Monday, October 14	Columbus Day
Monday, November 11	Veterans Day
Thursday, November 28	Thanksgiving Day
Wednesday, December 25	Christmas Day
"""
national_holidays_2024 = {
    'Mon 01/01/24': 'New Year’s Day',
    'Mon 01/15/24': 'Birthday of Martin Luther King, Jr.',
    'Mon 02/19/24': 'Washington’s Birthday',
    'Mon 05/27/24': 'Memorial Day',
    'Wed 06/19/24': 'Juneteenth National Independence Day',
    'Thu 07/04/24': 'Independence Day',
    'Mon 09/02/24': 'Labor Day',
    'Mon 10/14/24': 'Columbus Day',
    'Mon 11/11/24': 'Veterans Day',
    'Thu 11/28/24': 'Thanksgiving Day',
    'Wed 12/25/24': 'Christmas Day',
}

date_format = "%a %m/%d/%y"