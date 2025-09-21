import HolidayClasses
import snow
import pandas as pd
import config

start_date = '2011-01-01'
end_date = '2029-12-31'

hols = HolidayClasses.CustomHolidays(range(pd.to_datetime(start_date).year, pd.to_datetime(end_date).year))

def get_dates(start_date, end_date):
    dates = pd.date_range(start_date, end_date, freq='D')
    return dates

def tag_dates(dates):
    # Creating a DataFrame with the provided dates
    results = pd.DataFrame(index=dates)
    
    # Mapping holidays using the 'hols' object
    results['holiday'] = results.index.map(lambda x: hols.get(x, False))
    
    # Identifying weekends
    results['is_weekend'] = results.index.weekday.isin([5, 6])
    
    # Getting the weekday names
    results['weekday_name'] = results.index.day_name()
    
    # Tag sales days & remove holidays
    results['sales_day'] = 1
    results.loc[results['is_weekend']==True, 'sales_day'] = 0
    
    results.loc[(results.index.month ==12) & (results.index.day == 31), 'sales_day'] = 0    # new years eve not a sales day (not consistently marked as holiday)  
    
    results.loc[results['holiday'].str.contains('thanksgiving', case=False, na=False), 'sales_day'] = 0
    results.loc[results['holiday'].str.contains('black friday', case=False, na=False), 'sales_day'] = 0
    results.loc[results['holiday'].str.contains('christmas day', case=False, na=False), 'sales_day'] = 0
    
    mask = (results['holiday'].str.contains('independence day', case=False, na=False)) & (~results['holiday'].str.contains('juneteenth', case=False, na=False))
    results.loc[mask, 'sales_day'] = 0
    
    results.loc[results['holiday'].str.contains('labor day', case=False, na=False), 'sales_day'] = 0
    results.loc[results['holiday'].str.contains('memorial day', case=False, na=False), 'sales_day'] = 0
    results.loc[results['holiday'].str.contains('new year', case=False, na=False), 'sales_day'] = 0
    
    results.index.name = 'date'
    results = results.reset_index()
    results['date'] = results['date'].dt.date

    return results


# snow.do_sql("""create table if not exists """ + config.get_table_name('target_sales_dates') + """
#             ("DATE" date, holiday varchar, is_weekend varchar, weekday_name varchar, sales_day int)
#             """)


dates = get_dates(start_date, end_date)
results = tag_dates(dates)

snow.write_to_table(config.get_table_name('target_sales_dates'), results, mode='replace')




