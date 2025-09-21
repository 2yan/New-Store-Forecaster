#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Feb 22 12:09:40 2024

@author: ryan
"""
import snow
from datetime import datetime
import config
current_year = datetime.today().year


def create_fh_table():
    create_query = """
    CREATE TABLE IF NOT EXISTS """ + config.get_test_table_name('store_data') + """ (
        store_id varchar(20) PRIMARY KEY,
        store_grouping_desc VARCHAR(255), 
        report_store_id VARCHAR(255),
        first_sale_date DATE,
        yearly_estimate_total INT,
        is_report_store BOOLEAN,
        contract_model_cur_name VARCHAR(255),
        contract_start_date DATE
    );
    """

    snow.do_sql(create_query)
    
    insert_query = f"""
    INSERT INTO DATABASE.SCHEMA.test_new_store_target_maker_store (
        store_id, 
        store_grouping_desc, 
        report_store_id, 
        first_sale_date, 
        yearly_estimate_total,
        is_report_store,
        contract_model_cur_name,
        contract_start_date)
    VALUES
        ('test_store_001', 'New Store New', 'test_store_001', '{current_year-1}-01-01', NULL, FALSE, 'STANDARD MODEL', '{current_year-2}-12-01'),
        ('test_store_002', 'New Store Lost', 'test_store_002', '{current_year}-02-20', 300, TRUE, 'STANDARD MODEL', '{current_year}-01-20'),
        ('test_store_003', 'BASIC', 'test_store_003', '{current_year-2}-03-10', 150, TRUE, 'STANDARD MODEL', '{current_year-3}-10-15'),
        ('test_store_004', 'New Store', 'test_store_004', '{current_year}-03-10', 150, TRUE, 'STANDARD MODEL', '{current_year}-02-20'),
        ('test_store_005', 'New Store New', 'test_store_005', '{current_year}-04-05', 450, TRUE, 'PREMIUM MODEL', '{current_year}-02-28'),
        ('test_store_006', 'New Store New', 'test_store_006', '{current_year}-04-25', 200, TRUE, 'STANDARD MODEL','{current_year-1}-12-15'),
        ('test_store_007', 'New Store New', 'test_store_007', NULL, NULL, FALSE, NULL, NULL),
        ('test_store_008', 'New Store New', NULL, NULL, NULL, NULL, NULL, NULL);
    """

    snow.do_sql(insert_query)
    return 

def create_forecast_table():
    create_query = """
    CREATE TABLE IF NOT EXISTS DATABASE.SCHEMA.test_forecast_table (
        date date,
        store_id VARCHAR(36),
        report_store_id VARCHAR(36),
        store_grouping_id INT,
        propensity DECIMAL(10, 4),
        yearly_estimate_total DECIMAL(10, 2),
        yearly_estimate_pct DECIMAL(5, 4),
        target DECIMAL(10, 2),
        month_diff INT,
        first_sale_date date
    );
    """
    
    snow.do_sql(create_query)
    
    insert_query = f"""
    INSERT INTO DATABASE.SCHEMA.test_forecast_table (
        date, store_id, report_store_id, store_grouping_id, propensity, 
        yearly_estimate_total, yearly_estimate_pct, target, month_diff, first_sale_date)
    VALUES
        ('{current_year}-2-1', 'test_store_009', 'test_store_009', 1, 0.0471, 818251.00, 0.85, 2729.87, 1, '2023-1-1'),
        ('{current_year}-2-2', 'test_store_009', 'test_store_009', 1, 0.0444, 818251.00, 0.85, 2578.56, 2, '2023-1-1'),
        ('{current_year}-2-3', 'test_store_009', 'test_store_009', 1, 0.0441, 818251.00, 0.85, 2559.69, 3, '2023-1-1'),
        ('{current_year}-2-3', 'test_store_004', 'test_store_004', 1, 0.0441, 818251.00, 0.85, 2559.69, 3, '2023-1-1')
    """
    snow.do_sql(insert_query)
    
    
def create_status_table():
    create_query = """
    CREATE TABLE IF NOT EXISTS """ + config.get_test_table_name('new_store_status_accounts') + """ (
        store_id VARCHAR(36),
        first_appointment_date date
    );
    """
    snow.do_sql(create_query)
    
    
    insert_query = f"""
    INSERT INTO DATABASE.SCHEMA.test_new_store_status_accounts (
        store_id, first_appointment_date)
    VALUES
        ('test_store_006', '{current_year}-2-1'),
        ('test_store_005', NULL),
        ('test_store_004', '{current_year-1}-12-11'),
        ('test_store_009', '{current_year}-3-15')
    """
    snow.do_sql(insert_query)
    
    
def create_sales_table():
    create_query = """
    CREATE TABLE IF NOT EXISTS """ + config.get_test_table_name('policy_data') + """ (
        report_store_id VARCHAR(36),
        sales_date date,
        sales_type VARCHAR(36)
    );
    """
    snow.do_sql(create_query)
    
    
    insert_query = f"""
    INSERT INTO DATABASE.SCHEMA.test_new_store_target_maker_policy (
        report_store_id, sales_date, sales_type)
    VALUES
        ('test_store_006', '{current_year}-2-3', 'PRODUCT_TYPE2'),
        ('test_store_006', '{current_year}-2-4', 'PRODUCT_TYPE1'),
        ('test_store_005', '{current_year}-05-05', 'PRODUCT_TYPE3'),
        ('test_store_005', '{current_year}-04-30', 'PRODUCT_TYPE1')
    """
    snow.do_sql(insert_query)
    
    
    

def clear_tables():
    tables = ['DATABASE.SCHEMA.test_new_store_target_maker_store',
              'DATABASE.SCHEMA.test_forecast_table', 
              'DATABASE.SCHEMA.test_new_store_status_accounts',
              'DATABASE.SCHEMA.test_new_store_target_maker_policy']
    
    for table in tables:
        teardown_query = "DROP TABLE IF EXISTS "+ table
        snow.do_sql(teardown_query)