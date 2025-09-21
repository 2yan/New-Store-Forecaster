"""
Configuration settings for New Store Forecaster

This module contains all configuration settings that can be customized
for different environments (development, staging, production).
"""

# Database Configuration
DATABASE_CONFIG = {
    'account': 'YOUR_ACCOUNT',
    'warehouse': 'YOUR_WAREHOUSE',
    'database': 'YOUR_DATABASE',
    'schema': 'YOUR_SCHEMA',
    'user': 'YOUR_USER',
    'credentials_endpoint': 'YOUR_CREDENTIALS_ENDPOINT'
}

# Table Names
TABLE_NAMES = {
    'new_store_schedule': 'new_store_schedule',
    'store_data': 'store_data',
    'target_sales_dates': 'target_sales_dates',
    'new_store_status_accounts': 'new_store_status_accounts',
    'store_targets': 'store_targets',
    'policy_data': 'policy_data'
}

# AWS Lambda Configuration
LAMBDA_CONFIG = {
    'function_name': 'new_store_forecaster',
    'timeout': 300,
    'memory': 512
}

# Business Logic Configuration
BUSINESS_CONFIG = {
    'standard_model': 'STANDARD MODEL',
    'premium_model': 'PREMIUM MODEL',
    'product_types': {
        'product_type1': 'PRODUCT_TYPE1',
        'product_type2': 'PRODUCT_TYPE2',
        'product_type3': 'PRODUCT_TYPE3',
        'product_type4': 'PRODUCT_TYPE4'
    },
    'sales_date_field': 'SALES_DATE',
    'sales_type_field': 'SALES_TYPE'
}

# Test Configuration
TEST_CONFIG = {
    'test_database': 'YOUR_DATABASE',
    'test_schema': 'YOUR_SCHEMA',
    'test_ids': {
        'store_001': 'test_store_001',
        'store_002': 'test_store_002',
        'store_003': 'test_store_003',
        'store_004': 'test_store_004',
        'store_005': 'test_store_005',
        'store_006': 'test_store_006',
        'store_007': 'test_store_007',
        'store_008': 'test_store_008',
        'store_009': 'test_store_009'
    }
}

def get_table_name(table_key):
    """Get full table name with database and schema prefix."""
    return f"{DATABASE_CONFIG['database']}.{DATABASE_CONFIG['schema']}.{TABLE_NAMES[table_key]}"

def get_test_table_name(table_key):
    """Get full test table name with database and schema prefix."""
    return f"{TEST_CONFIG['test_database']}.{TEST_CONFIG['test_schema']}.{TABLE_NAMES[table_key]}"
