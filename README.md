# PayLeaf - Salary Management System

A clean and intuitive desktop application for managing employee salaries, deductions, and payroll history. Built with Python and Tkinter, PayLeaf handles salary calculations with Kenya-specific tax and deduction rules.

## Features

- **User Authentication**: Secure login system with admin and employee roles
- **Employee Management**: Add and manage employee information including department and position
- **Salary Calculations**: Automatic calculation of gross salary, deductions, and net pay
- **Kenya-Specific Deductions**: Built-in calculations for PAYE, NHIF, and NSSF based on current Kenyan tax tables
- **Salary Allowances**: Track housing and transport allowances per employee
- **Advance Salary System**: Request and manage advance salary deductions
- **Salary History**: View historical salary records for each employee
- **Role-Based Access**: Different features available to admins versus employees
- **Modern UI**: Clean, elegant interface with a warm gold and white color scheme

## Getting Started

### Requirements

- Python 3.6 or higher
- tkinter (usually included with Python)

### Installation

1. Clone or download this project
2. Ensure you have Python installed on your system
3. No additional dependencies required - the system uses only Python standard library

### Running the Application

```bash
python system.py
```

The application will launch a window with the PayLeaf login screen.

## Default Credentials

The system comes pre-configured with demo users:

**Admin Account:**
- Username: `admin`
- Password: `admin123`

**Employee Accounts:**
- Username: `john` / Password: `john123` (Software Engineer, Engineering)
- Username: `sarah` / Password: `sarah123` (Marketing Manager, Marketing)

## How It Works

### Login

When you start the application, enter your credentials to access the system. Your role determines which features you can access.

### Admin Functions

- View all employees and their salary details
- Create and edit employee records
- Process salary calculations
- Approve or manage advance salary requests
- View comprehensive salary reports

### Employee Functions

- View your own salary information
- Request advance salary
- Access your salary history
- View deduction breakdowns

## Salary Calculation Details

The system calculates salaries as follows:

**Gross Salary** = Basic Salary + Housing Allowance + Transport Allowance

**Deductions:**
- **PAYE**: Progressive tax based on Kenyan income tax brackets
- **NHIF**: Health insurance contribution based on salary bands
- **NSSF**: Retirement contribution (Tier I and II)
- **Advances**: Any pending advance salary requests are deducted

**Net Salary** = Gross Salary - Total Deductions

All calculations follow current Kenya Revenue Authority guidelines.

## Data Storage

PayLeaf stores all data in a simple JSON format (`salary_data.json`) for easy backup and portability. No database server required.

## File Structure

```
system.py              # Main application file
salary_data.json       # Employee and user data storage
```

## Color Scheme

The interface uses a carefully chosen palette featuring warm gold tones and clean whites, designed for comfortable extended viewing and professional appearance.

## Support

For issues or questions about the system, review the salary calculation methods in the code or contact your administrator.

## License

Internal use only.
