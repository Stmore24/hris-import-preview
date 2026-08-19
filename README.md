# Diversio Engineer I Exercise: HRIS Import Preview

A small Django web application for previewing and validating an HRIS employee CSV before any employee or reporting data is written to a database.

The application accepts an HRIS CSV through a browser and analyzes:

- Source row count
- Accepted employees
- Employee identity validation errors
- Manager relationship errors
- Root employees
- Manager/direct-report relationships
- Reporting cycles
- Organizational hierarchy

No employee or relationship data is persisted to the database.

---

## Tech Stack

- Python 3.12
- Django 6.1
- pytest 9.1.1
- pytest-django 4.14.0
- Django Templates
- HTML / CSS
- SQLite configured by Django, but not used for HRIS data persistence

---
## Flowchart

                  ┌──────────────────┐
                  │   User Browser   │
                  └────────┬─────────┘
                           │
                           │ CSV Upload
                           ▼
                  ┌──────────────────┐
                  │    Django View   │
                  │    upload_csv    │
                  └────────┬─────────┘
                           │
                           ▼
                  ┌──────────────────┐
                  │  CSV Parser      │
                  │    parser.py     │
                  └────────┬─────────┘
                           │
                           ▼
                  ┌──────────────────┐
                  │ Identity         │
                  │ Validation       │
                  │ validation.py    │
                  └────────┬─────────┘
                           │
                           ▼
                  ┌──────────────────┐
                  │ Employee         │
                  │ Lookups          │
                  └────────┬─────────┘
                           │
                           ▼
                  ┌──────────────────┐
                  │ Manager          │
                  │ Resolution       │
                  │ hierarchy.py     │
                  └────────┬─────────┘
                           │
                           ▼
                  ┌──────────────────┐
                  │ Hierarchy        │
                  │ Construction     │
                  └────────┬─────────┘
                           │
                           ▼
                  ┌──────────────────┐
                  │ Cycle Detection  │
                  │ find_cycles()    │
                  └────────┬─────────┘
                           │
                           ▼
                  ┌──────────────────┐
                  │ AnalysisResult   │
                  │   services.py    │
                  └────────┬─────────┘
                           │
                           ▼
                  ┌──────────────────┐
                  │ Django Templates │
                  │ upload.html      │
                  │ employee_node    │
                  └────────┬─────────┘
                           │
                           ▼
                  ┌──────────────────┐
                  │ Interactive HRIS │
                  │ Import Preview   │
                  └──────────────────┘

## Running the Application
### 1. Activate the virtual environment

From the project root:

Windows PowerShell
.\.venv\Scripts\Activate.ps1

### 2. Install dependencies

For a fresh environment:
python -m pip install requirements.txt

### 3. Run the Django application

From the project root:
python manage.py runserver

Open on your browser:
http://127.0.0.1:8000/

### 4. Upload the sample CSV

Use:
sample_data/hris_sample.csv
Or upload your csv file

The application will analyze the file and display the import preview.

## Employee Identity Rules

The following fields are required:
employee_id
email

Each must be unique after normalization.

If multiple rows contain the same employee ID or email, all rows involved in the duplicate are treated as invalid identity rows.
Invalid identity rows:

Are reported as validation errors.
Do not participate in manager lookup.
Do not participate in hierarchy construction.


## Manager Rules

Manager information can be provided using either employee ID, email, or both.

Manager information	Result
Both blank	\Employee is a root
manager_id only	Manager is resolved by employee ID
manager_email only	Manager is resolved by normalized email
Both supplied	Both references must identify the same employee
Manager does not exist	Validation error
Manager ID/email conflict	Validation error
Employee manages themselves	Validation error

An employee with a manager error remains an accepted employee for analysis, but:
does not produce a reporting relationship;
is not treated as a root.

## Cycle Detection Algorithm

The hierarchy is represented as:
employee_id → manager_id

For example:

A → B
B → C
C → A

Starting from A:
A → B → C → A

The algorithm keeps track of the employees visited in the current path.

When it encounters an employee already present in that path, the section of the path beginning at that employee is a reporting cycle.

The implementation also keeps a set of recorded cycles to prevent the same cycle from being reported multiple times.

### Complexity

Let:

N = number of employee rows
E = number of valid manager relationships

Because each employee has at most one manager:

E ≤ N
Parsing

CSV parsing is approximately:

O(N)

with respect to the number of rows.

## Identity Validation

Employee IDs and emails are stored in dictionaries/sets.
Average-case complexity:

O(N)

## Lookup Construction

Building:

employee_id → Employee
email → Employee

is:

O(N)

on average.

## Hierarchy Construction

Each employee performs constant-time average dictionary lookups for manager ID/email.

Therefore:
O(N)

on average.

## Cycle Detection

Each employee has at most one outgoing manager relationship.
The algorithm follows these manager chains while maintaining the current traversal state.
For this functional-graph structure, the cycle detection is approximately:

O(N)

overall.

## Space Complexity

The application maintains:

Employee objects
Employee ID lookup
Email lookup
Manager relationships
Direct-report mappings
Roots
Cycle results
Hierarchy objects

Therefore the overall additional memory usage is:

O(N)

## Assumptions
The uploaded file follows the required HRIS CSV contract.
The file is expected to be UTF-8.
Employee IDs are case-sensitive.
Emails are compared after normalization.
Each employee can have at most one manager.
Manager relationships can be expressed through employee ID, email, or both.
The entire file can be analyzed in memory for the expected exercise scale.
The application is an import-preview tool rather than the final HRIS storage system.

## Testing Strategy
### Parser Tests
Verify that CSV input is converted into the expected employee representation.

### Validation Tests
Verify:
Required identity fields
Normalization
Duplicate detection
Employee lookups

### Hierarchy Tests
Verify:
Root employees
Manager lookup by ID
Manager lookup by email
Manager ID/email conflicts
Missing managers
Self-management
Direct reports
Reporting relationships

### Cycle Tests
Verify:
Genuine reporting cycles are detected.
Cycle members are correctly identified.
Employees who merely report into a cycle are not incorrectly classified as cycle members.

### Service Tests
Verify that the complete analysis pipeline correctly combines:
Parsing
  ↓
Validation
  ↓
Lookup construction
  ↓
Hierarchy analysis
  ↓
Cycle detection
  ↓
AnalysisResult

## Time Spent

Approximately 90 minutes were spent on implementation, debugging, testing, and UI work.
The main focus was on:
Understanding the problem statement
Finalising a suitable workflow
Correcting CSV parsing
Identitifing validation
Manager resolution
Hierarchy construction
Cycle detection
Testing eacg step

The implementation was kept intentionally small rather than adding functionality outside the exercise requirements.

## AI Tools Used

I used ChatGPT as an engineering assistant during development.
AI assistance was used for:
Discussing implementation approaches
Debugging development issues
Reviewing hierarchy and cycle-detection logic
Thinking through edge cases
Improving the Django template/UI structure
Reviewing project organization

AI-generated suggestions were reviewed, adapted, and tested locally before being included.

## Trade-offs and Future Improvements

If I had additional time, I would consider the following improvements.
1. Streaming CSV processing
For substantially larger HRIS exports, the application could process rows incrementally rather than reading the entire file into memory.

2. Lazy hierarchy loading
For very large organizations, hierarchy branches could be loaded only when expanded instead of rendering the complete hierarchy in the initial response.

3. Structured error codes
Validation errors could include machine-readable codes in addition to human-readable messages.

For example:
MANAGER_NOT_FOUND
DUPLICATE_EMPLOYEE_ID
DUPLICATE_EMAIL
MANAGER_REFERENCE_CONFLICT
SELF_MANAGER

This would make errors easier to consume programmatically.
