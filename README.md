# Assignments

Streamlit application for viewing and managing ESXP assignments.

## Run
```powershell
deactivate
cd C:\Users\v-stevjacobs\Projects\assignments
. .\.venv\Scripts\activate  
streamlit run app/main.py
```


# Running Python Code in Package-Based Projects

## Correct Way to Execute Package Code

Assume project structure:

```text
Projects
├── assignments
├── dataverse_crud
│   ├── __init__.py
│   ├── client.py
│   ├── tables.py
│   └── test.py
└── esxp_requests
```

Run from the parent directory:

```powershell
cd C:\Users\v-stevjacobs\Projects
```

Then execute:

```powershell
python -m dataverse_crud.test
```

or

```powershell
python -m esxp_requests.some_script
```

This preserves package semantics:

```python
from .client import get_client
```

works correctly.

---
