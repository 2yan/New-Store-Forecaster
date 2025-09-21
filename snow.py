#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Jun  8 13:24:31 2023

@author: ryan
"""

import snowflake.connector
import pandas as pd
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import serialization
import numpy as np
import threading
import requests
import warnings
import config
warnings.filterwarnings("ignore")

warnings.filterwarnings("ignore", message="pandas only supports SQLAlchemy connectable")

# Your script's code goes here


account = config.DATABASE_CONFIG['account']
role = 'YOUR_ROLE'
warehouse = config.DATABASE_CONFIG['warehouse']
    
def get_creds():
    endpoint = config.DATABASE_CONFIG['credentials_endpoint']
    response = requests.get(endpoint, params={'key': 'YOUR_KEY', 'password':'YOUR_PASSWORD'})
    if response.status_code == 200:
        return response.json()
    else:
        raise Exception('Failed to get credentials')

def get_engine(role):
    '''Uses RSA token to create a database connection'''
    creds = get_creds()
    rsa_key = creds['rsa']
    password = creds['password'].encode()

    p_key = serialization.load_pem_private_key(
        rsa_key.encode(),
        password=password,
        backend=default_backend()
    )
    
    pkb = p_key.private_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )
    
    ctx = snowflake.connector.connect(
        user= config.DATABASE_CONFIG['user'],
        account=account,
        role = role,
        private_key = pkb
    )
    
    return ctx

def __read_sql(query, role, warehouse):
    ctx = get_engine(role)

    cur = ctx.cursor()
    cur.execute(f'USE WAREHOUSE "{warehouse}"')
    data = pd.read_sql(query, ctx)
    cur.close()
    ctx.close()
    return data 

def do_sql(query, role):
    ctx = get_engine(role)

    cur = ctx.cursor()
    cur.execute(f'USE WAREHOUSE "{warehouse}"')
    cur.execute(query)
    cur.close()
    
    ctx.close()
    return

def read_sql(query,role = role, warehouse = warehouse, use_cache = False):
    def f():
        return __read_sql(query, role, warehouse)
    return f()
    


def show_tables():
    tables = read_sql('Show Tables ')
    tables = tables[tables['database_name'] == config.DATABASE_CONFIG['database']]
    return tables


threads = []

def create_table(table_name, specs):
    table_name = table_name.upper()
    specs = [x.upper() for x in specs]
    
    query = f"""
           CREATE TABLE IF NOT EXISTS {table_name} (
               {','.join(specs)} );
         """
    
    do_sql(query)
         
    return 

def delete_table(table_name):
    query = f"""
    drop table {table_name}
    """
    try:
        do_sql(query)
    except Exception :
        pass
    return 


def _write_to_table(table_name, dataframe):
    
    if len(dataframe) == 0:
        return 
    dataframe = dataframe.reset_index(drop = True)
    
    dataframe.columns = [x.upper() for x in dataframe.columns]

    insert_queries = []
    for index in dataframe.index:
        row = []
        for col in dataframe.columns:
            value = dataframe.loc[index, col]
            value = str(value)
            value = value.replace("'", "")
            value = "'"+ value + "'"
            row.append(value)
        row = ' , '.join(row)
        row  = '( ' + row + ' )'
        insert_queries.append(row)

    insert_queries = ',\n'.join(insert_queries)
  
    
    insert_query = f"""
    
    insert into {table_name} ({",".join(dataframe.columns)})
    values 
    {insert_queries}
    
    """
    
    try:
        do_sql(insert_query)
    except Exception as e: 
        print(insert_query)
        raise e

        
        
def _write_async(table_name, dataframe):
    global threads
    x = threading.Thread(target=_write_to_table, args=(table_name, dataframe))
    x.start()
    threads.append(x)
    if len(threads) > 15: 
        for thread in threads: 
            thread.join()
        threads = []
        
        
def write_to_table(table_name, dataframe, mode, chunk_size = 7000, use_async = True ) :
    if use_async: 
        write_function = _write_async
    else:
        write_function = _write_to_table
        
    assert mode in ['replace', 'append']
    
    if mode == 'replace':
        do_sql(f'DELETE FROM  {table_name}')
    
    data_length = len(dataframe)
    chunks = int(data_length/chunk_size)
    chunks = max(chunks, 1)


    for chunk in np.array_split(dataframe, chunks):
        write_function(table_name, chunk)
    if use_async: 
        for thread in threads:
            thread.join()        
