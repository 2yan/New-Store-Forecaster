# New Store Forecaster

## Overview
This project forecasts sales for stores owned by a business. It analyzes new store performance and generates sales targets based on historical data, store characteristics, and market conditions.

## Features
- **Sales Forecasting**: Predicts sales performance for new stores
- **Target Generation**: Creates realistic sales targets based on store metrics
- **Performance Tracking**: Monitors store progress against forecasts
- **Data Analysis**: Analyzes yearly estimates, appointment schedules, and sales patterns

## Architecture
- **AWS Lambda**: Serverless function for processing forecasts
- **Database Integration**: Connects to data warehouse for store and sales data
- **Automated Scheduling**: Processes forecasts on a scheduled basis

## Key Components
- `NewStoreProcessor`: Main class for processing store forecasts
- `CustomHolidays`: Handles holiday calculations for sales planning
- `snow.py`: Database connection and query utilities
- `sales_dates.py`: Sales date calculation and tagging

## Usage
The system automatically processes new store forecasts and generates sales targets. It can be triggered manually or run on a schedule.

## Configuration
- Update database connection settings in `snow.py`
- Configure store data tables and schemas
- Set up AWS Lambda deployment settings

## Deployment
Deploy to AWS Lambda using the included GitLab CI/CD pipeline or manual deployment process.
