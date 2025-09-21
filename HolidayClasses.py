# -*- coding: utf-8 -*-
"""
Created on Thu Nov 30 13:39:04 2023

@author: rfrancis
"""
from datetime import  timedelta
from datetime import date as date_obj
from dateutil.relativedelta import relativedelta, TH
import holidays
    

class CustomHolidays(holidays.US):
    def __init__(self, years):
        super(CustomHolidays, self).__init__(years=years)

    def __setitem__(self, key, value):# Modify the holiday name to remove "(Observed)" when it's added
        super(CustomHolidays, self).__setitem__(key, value.replace(" (Observed)", " (Observed)") )
        
    def _populate(self, year):
        # Populate standard US holidays
        super()._populate(year)
                    
        for date, hol in self.items():
            if hol == 'Christmas Day':
                christmas_eve = date - timedelta(days=1)
                self[christmas_eve] = 'Christmas Eve'
                
                if date.weekday() == 0:  # Monday
                    extended_christmas = date + timedelta(days=1)  # Tuesday
                    self[extended_christmas] = 'Christmas Day'
                    
                    
                break  # Once found, no need to continue the loop

        self[date_obj(year, 11, 1) + relativedelta(weekday=TH(+4)) + timedelta(days=1)] = 'Black Friday'

        
