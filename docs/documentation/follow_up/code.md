# Quality of code

The project has been developed using [Python](https://es.python.org/) as programming language. 

The developed code was evaluated using the following libraries in order to quantify the quality of the code:

* [flake8](https://flake8.pycqa.org/en/latest/),
* [mypy](http://mypy-lang.org/), 
* [mccabe](https://pypi.org/project/pytest-mccabe/)
* [vulture](https://pypi.org/project/vulture/) 


Additionally, the following libraries were used to guarantee the reproducibility, understanding and robustness of the code:

* [mkdocs](https://www.mkdocs.org/)
* [unittest](https://docs.python.org/3/library/unittest.html)
* [poetry](https://python-poetry.org/)


------------------------------------------------------------------------------
## Unit testing - Coverage


The project presents a set of __unit tests__ that allow to check the correct 
operation of each of the modules. 

### Unittest
First, run the coverage module to generate the coverage data:
```
python -m coverage run -m unittest
```
Second, turn the coverage data into a report:
```
python -m coverage report
```
To generate the coverage report in HTML format
```
python -m coverage html 
```

### Pytest
```
python -m pytest -s test --junitxml=test-results.xml --cov=. --cov-report=xml
```
Execute test overriding default setting for saving logs into specified file (other option is configuring pytest.ini o pyproject.toml, https://docs.pytest.org/en/stable/reference/customize.html).
```
python -m pytest -o log_file='test/test_models.log' -o log_file_level='DEBUG' test/test_models.py --junitxml=test-results.xml
```

| Coverage results (.coverage)                                                                                    |                                                                                                          
|-----------------------------------------------------------------------------------------------------------------|
| _The coverage results show that the developed tests check the correct operation of 86 % of the generated code._ |                                                           |


![Code coverage](../../peer_review/images/Covertura.png "Code coverage")



--------------------------------------------------------------------------------------------------------------
## Python style PEP8 - Flake 8

To know if the code follows the Python style guide described in __PEP8__, the __flake8__ 
tool was used assuming a __line width of 120 characters__. 


```
python -m flake8 src test --max-line-length 120 --statistics
```

|                                                             |                                                                                                          
|-------------------------------------------------------------|
| _A total of 0 errors/warnings were detected in the project_ |




![Python Style](../../peer_review/images/Flake8-compexity.png "PEP8")


------------------------------------------------------------------------------
## Code Complexity

The [Cyclomatic complexity](https://en.wikipedia.org/wiki/Cyclomatic_complexity) index
developed by Thomas J. McCabe is a measure that reflects
the complexity of the developed code. The mccabe tool shows that any functions
have high risk or very high risk complexity according to the following 
[table](https://es.wikipedia.org/wiki/Complejidad_ciclom%C3%A1tica#Riesgo).

| Cyclomatic complexity index | Interpretation                       |                                                                                                          
|-----------------------------|--------------------------------------|
| 1-10                        | Simple procedure, little risk        |
| 11-20                       | Slightly complex code, moderate risk |
| 21-50                       | Complex code, high risk              |
| > 50                        | Untestable code, very high risk      |


Results obtained are the following:

```
python3 -m flake8 src test --max-line-length 120 --max-complexity 10 --extend-ignore=E203 --statistics --exclude="notebooks/*, "docs/hooks.py --verbose""
```


|                                                                 |                                                                                                          
|-----------------------------------------------------------------|
| _It has been found 0 files with complexity equal to 10 or less_ |





![Code Complexity](../../peer_review/images/Flake8-complexity.png "Code complexity")


------------------------------------------------------------------------------
## Type hinting - mypy
During the development of the project, __type hinting__ has been used to ensure a 
robust flow of information throughout the guarantee a robust flow 
of information throughout the library. In order to check its correct 
use and to warn about possible errors in the code __mypy__ has been used. 


```
python -m mypy -p src --ignore-missing-imports --install-types --non-interactive 
```
```
python -m mypy src test --namespace-packages --explicit-package-bases --show-error-codes --warn-return-any --warn-redundant-casts --disallow-untyped-decorators --disallow-untyped-calls --disallow-untyped-defs --disallow-any-generics
```

|                                                                |                                                                                                          
|----------------------------------------------------------------|
| _A total of 0 errors/warnings were detected in the project._   |


![Mypy](../../peer_review/images/Mypy.png "Mypy")


------------------------------------------------------------------------------
## Dead code - vulture

The [vulture](https://pypi.org/project/vulture/#description) tool shows which parts of the code are not used. 


```
python -m vulture src --min-confidence 100
```

|                                                                                                                                                                           |                                                                                                          
|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| _All errors found by the tool correspond to variables or methods not used with a 60% confidence not used with a confidence level of 60%._                                 |
| _The low level of confidence level means that the errors found should not be taken into consideration, so it can be concluded that the level of dead code is negligible._ |


![Dead Code](../../peer_review/images/Vulture.png "Dead Code")


The code is modular following the __object-oriented programming (OOP)__ paradigm. 
The established structure maintains its coherence and makes the information
available in a secure and efficient way.

------------------------------------------------------------------------------
## Code documentation - mkdocs

Functions and classes are documented using doc-strings and those doc-string feed the auto-documentation based on 
__mkdocs__ customized for Optimization projects. Throughout the code, self-explanatory 
nomenclature has been used to define the different variables, classes, 
functions and self-explanatory nomenclature to define the different 
variables, classes, functions and methods. and methods.

Adequate error and warning management has been implemented in the project, 
providing structured information in multiple structured information, 
in multiple languages and managing at all times languages and managing 
at all times the stoppage of the program when its continuation is when 
its continuation is unfeasible. Also, noteworthy is the presence of logs 
when milestones are reached in the execution flow.


------------------------------------------------------------------------------
## Reproducibility

Reproducibility and robustness of the code is facilitated by the use of __poetry__ as manager of python dependencies.

