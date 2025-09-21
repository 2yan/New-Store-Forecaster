#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Feb 20 11:27:22 2024

@author: ryan
"""



import testing_table_work as ttw
from lambda_function import NewStoreProcessor
import pytest
import pandas as pd
from datetime import datetime
import config

current_year = datetime.today().year

def get_new_store_processor():
    r = NewStoreProcessor()
    r.store_table = config.get_test_table_name('store_data')
    r.check_target_table  = config.get_test_table_name('store_targets')
    r.output_table = config.get_test_table_name('store_targets')
    r.new_store_status_table = config.get_test_table_name('new_store_status_accounts')
    r.sales_table = config.get_test_table_name('policy_data')
    r.initalize()
    return r


def test_get_new_store_accounts():
    # Checks Logic
    r = get_new_store_processor()
    stores = r.get_new_store_accounts()
    assert len(stores) > 0
    
    to_have = ['test_store_006', 'test_store_005']
    
    avoid = ['test_store_002', 'test_store_003', 'test_store_004', 'test_store_007', 'test_store_008']
    
    for val in to_have:
        assert val in stores, f'{val} should be in the list'
    for val in avoid: 
        assert val not in stores, f'{val} should not be in the list'
    

def test_get_new_store_schedule():
    # Checks Actual Table
    r = get_new_store_processor()
    r.initalize()
    sched = r.get_new_store_schedule()
    assert len(sched) >= 504
    assert 'yearly_estimate_pct' in sched.columns
    assert 'year' in sched.columns
    assert sched['yearly_estimate_pct'].min() >= 0


def test_get_sales_dates():
    # CHECKS ACTUAL TABLE
    r = get_new_store_processor()
    r.initalize()
    days = pd.date_range(f'{current_year-1}-04-05', f'{current_year}-12-31')
    props = r.get_sales_dates(days)
    props.index = pd.to_datetime(props.index)
    assert props.index.is_unique
    
    
def test_get_fh_details():
    # CHECKS ACTUAL TABLE
    r = get_new_store_processor()
    r.initalize()
    fh_details = r.get_fh_details()
    for col in ['report_store_id' , 'yearly_estimate_total', 'model']:
        assert col in fh_details.columns
    
    
def test_get_yearly_estimate():
    r = get_new_store_processor()
    assert r.get_yearly_estimate('should_target_2') == 450
    

def test_get_first_sale_date():
    r = get_new_store_processor()
    sale_date = pd.to_datetime(r.get_first_sale_date('should_target_2' ))
    assert sale_date == pd.to_datetime(f'{current_year}-05-05')
    
        
def test_insert_forecast():
    r = get_new_store_processor()
    forecast = r.get_forecast_for_fhid('should_target')
    r.insert_forecast(forecast)
    return 


# Define the pytest fixture for setting up the test environment
@pytest.fixture(scope="function", autouse=True)
def setup_store_table():
    ttw.clear_tables()
    ttw.create_fh_table()
    ttw.create_forecast_table()
    ttw.create_status_table()
    ttw.create_sales_table()
    
    # Yield control back to the pytest framework, indicating the setup is complete
    yield 
    
    # After the tests that use this fixture run, execute the teardown logic
    ttw.clear_tables()
    
    
if __name__ == '__main__':
    ttw.clear_tables()
    ttw.create_fh_table()
    ttw.create_forecast_table()
    ttw.create_status_table()
    ttw.create_sales_table()
    r = get_new_store_processor()
    