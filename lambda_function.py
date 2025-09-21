# IMPORTANT DO NOT EDIT IN AWS LAMBDA.
# EDIT THE GIT REPO INSTEAD
import snow
import boto3
import json
import pandas as pd
from datetime import datetime
import config


class NewStoreProcessor:
    def __init__(self):

        self.new_store_schedule_table = config.get_table_name('new_store_schedule')
        self.output_table = config.get_table_name('store_targets')
        self.check_target_table = config.get_table_name('store_targets')
        self.store_table = config.get_table_name('store_data')
        self.new_store_status_table = config.get_table_name('new_store_status_accounts')
        self.sales_table = config.get_table_name('policy_data')
        
        
    def initalize(self):
        query  = f"""
        select s.store_id, s.report_store_id, s.yearly_estimate_total, contract_model_cur_name as model, min(p.SALES_DATE) AS first_sale_date
        from {self.store_table} s 
        LEFT JOIN {self.sales_table} p 
		ON s.STORE_ID = p.REPORT_STORE_ID
		AND p.SALES_DATE >= f.CONTRACT_START_DATE
		AND P.SALES_TYPE <> 'PRODUCT_TYPE1'
        GROUP BY s.store_id, s.report_store_id, s.yearly_estimate_total, contract_model_cur_name
        
        """
        data = snow.read_sql(query, use_cache = True)
        data.columns = data.columns.map(lambda x: x.lower())
        data = data.set_index('store_id')
        self.store_details = data
        
        query = f"""
        select *
        from {self.new_store_status_table}
        """
        data = snow.read_sql(query, use_cache = True)
        data.columns = data.columns.map(lambda x: x.lower())
        data = data.set_index('store_id')
        self.new_store_status = data
        
    def get_new_store_accounts(self):
        current_year = datetime.today().year
        query = f"""   
        
            SELECT distinct(st.store_id)
        FROM {self.store_table} st
        LEFT JOIN {self.check_target_table } AS forecast ON st.STORE_ID = forecast.STORE_ID
        and year(forecast.DATE) = {current_year}
        WHERE forecast.STORE_ID IS NULL
        and st.yearly_estimate_total is not null
        and lower(st.store_grouping_desc) like '%new_store%'
        and lower(st.store_grouping_desc) not like '%lost%'
        and st.store_id = st.report_store_id
        and st.contract_model_cur_name is not null
        
    
        """
        print(query)
        data = snow.read_sql(query, use_cache = True)
        data.columns = data.columns.map(lambda x: x.lower())
        data  = data.set_index('store_id')
            
        
        accounts =  list(data.index)
        
        final = []
        for account in accounts: 
            model = self.get_model(account)
            start_date = self.get_start_date(model, account)
            
            if not pd.isnull(start_date):
                final.append(account)
                    
        return final
    
    
    
    def get_new_store_schedule(self):
        """
        Returns
        -------
        data : Multiindex data frame
            Keys corresond to MONTHS that a theoretical account has been alive for,
            values correspond to the percent of yearly estimate that the account is expected to sell.
    
        """ 
        query = f"""
        select * from {self.new_store_schedule_table}
        """
        data = snow.read_sql(query, use_cache = True)
        data.columns = data.columns.map(lambda x: x.lower())
        data = data[data['year'] == data['year'].max()]
        data = data.reset_index()[['yearly_estimate_pct', 'year']]
        data.index.name = 'age'   
        return data
    
    def get_store_details(self):
        return self.store_details.copy()
    
    def get_new_store_status(self):
        return self.new_store_status.copy()
    
    def get_sales_dates(self, days):
        sales_dates = snow.read_sql('select * from DATABASE.SCHEMA.target_sales_dates', use_cache=True)
        sales_dates.columns = sales_dates.columns.map(lambda x: x.lower())
        sales_dates = sales_dates.set_index(pd.DatetimeIndex(sales_dates['date']))
        
        sales_days = sales_dates[sales_dates.index.isin(days)][['sales_day']]
        return sales_days
        
    
    # def get_propensities(self):
    #     propensities = snow.read_sql('select * from DATABASE.SCHEMA.PROPENSITIES_2025', use_cache=True)
    #     propensities.columns = propensities.columns.map(lambda x: x.lower())
    #     return propensities.set_index('date')[['day_prop', 'month_prop_total']]

    
    def get_yearly_estimate(self, store_id):
        store_details = self.get_store_details()
        try:
            yearly_estimate = store_details.loc[store_id, 'yearly_estimate_total']
        except KeyError:
            yearly_estimate = None
        return yearly_estimate
    

    def get_first_sale_date(self, store_id):
        
        store_details = self.get_store_details()
        try:
            first_sale_date = store_details.loc[store_id, 'first_sale_date']
        except Exception as e: 
            first_sale_date = pd.NA
        return first_sale_date
    
    
    def get_model(self, store_id):
        
        store_details = self.get_store_details()
        try:
            model = store_details.loc[store_id, 'model']
        except Exception as e: 
            model = pd.NA
        return model
    
    
    def get_first_appt_date(self, store_id):
        
        new_store_status = self.get_new_store_status()
        try:
            first_appt_date = new_store_status.loc[store_id, 'first_appointment_date']
        except Exception as e: 
            first_appt_date = pd.NA
        return first_appt_date
    
    
    def get_start_date(self, model, store_id):
        if model == 'STANDARD MODEL':
            start_date = self.get_first_appt_date(store_id)
        else:
            start_date = self.get_first_sale_date(store_id)
        return start_date
                

    def get_forecast_for_store_id(self, store_id):
            
            yearly_estimate_total = self.get_yearly_estimate(store_id)
            model = self.get_model(store_id)
            start_date = self.get_start_date(model, store_id)
            end_date = (pd.offsets.YearEnd(1) + pd.to_datetime('today')).date()
            
            days = pd.date_range(start_date, end_date)
            
            data = self.get_sales_dates(days)
            data['date'] = data.index
            data = data.sort_index()
            
            age_days = (data['sales_day']==1).cumsum()
            data['age_days'] = age_days.where(data['sales_day']==1)       
            
    
            data['yearly_estimate_total'] = yearly_estimate_total
    
            schedule = self.get_new_store_schedule()
            
            data['yearly_estimate_pct'] = data['age_days'].apply(lambda x: schedule['yearly_estimate_pct'].get(x, 0))
            data.loc[(data['age_days'] > max(schedule.index)) & (data['sales_day']==1), 'yearly_estimate_pct'] = 1
            
            data['daily_yearly_estimate'] = (data['yearly_estimate_total']/12)/21       # 21 sale days per new store month
            
            data['target'] = data['daily_yearly_estimate'] * data['yearly_estimate_pct']
    
            data['report_store_id'] = store_id
            
            data = data[data['date'].dt.year == pd.to_datetime('today').year]
            data['store_id'] = store_id
            data['start_date'] = start_date
            data['store_grouping_id'] = 1
            
            data['age_days'] = data['age_days'].fillna(-1)          #Need to clean this up.  Snowflake is complaining about non numeric NAs
            
            del data['date']
            data=  data.reset_index()
    
            return data
            
    
    def insert_forecast(self, forecast):
        data = forecast.copy()
        data['date'] = pd.to_datetime(data['date']).dt.strftime('%Y-%m-%d')
        snow.write_to_table(table_name=self.output_table, dataframe=data, mode='append', chunk_size=7000, use_async=True)
        



def lambda_handler(event, context):
    lambda_client = boto3.client('lambda')
    if 'store' in event:
        r = NewStoreProcessor()
        r.initalize()
        forecast = r.get_forecast_for_store_id(event['store'])
        r.insert_forecast(forecast)
        return {"statusCode": 200, "body": 'Processed Store {}'.format(event['store'])}

    else:
        r = NewStoreProcessor()
        r.initalize()
        stores = r.get_new_store_accounts()
        for store in stores:
            payload = {
                'store': store
            }
            lambda_client.invoke(
                FunctionName=context.function_name,
                InvocationType='Event',  # Asynchronous invocation
                Payload=json.dumps(payload)
            )
        
        return {"statusCode": 200, "body": f'SUCCESS! All {len(stores)} stores processing triggered.'}
