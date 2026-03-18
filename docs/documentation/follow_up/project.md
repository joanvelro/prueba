# Project

The project structure has been adapted as much as possible to the [Cookiecutter
style](https://drivendata.github.io/cookiecutter-data-science/) with slight 
modifications due to the nature and requirements of the project.

![Project structure](../peer_review/images/EstructuraProyecto.png "Project structure")

* "src" contains the source code of the optimization module. 

  * "analyzer" folder contains the classes related to the analysis of the 
  input data (both in internal consistency and in form).
  * "context" folder contains the classes that define the different
  elements of the input and output data instance (schedule response). 
  In this folder are also included the "locale" files that contain the 
  translated messages in different languages (English and Spanish).
  * "factory" folder contains the classes that create the input and output 
  data instances. In the "factory" folder there are the classes that create
  the input data instance from a .json input file as well as the 
  factory that creates the schedule response output instance. 
  * "model" folder there is the class where the optimization engine formulated with 
  integer-mixed linear programming is defined and solved by means of the 
  Branch & cut method.  This class also calls the factory class of the schedule
  response to construct the response. 
* "test" folder a set of unit tests has been developed to check the integrity of the input data, as well as to
check the performance of the optimization engine and different aspects of
the project. The data used for the unit tests are housed in the same folder
in the "data" folder.
* "pyproject.toml" define the python dependencies of the project with poetry.
* "poetry.lock" define the set of dependencies versions that works for the project.
* "mkdocs.yml" define the structure of the auto-documentation template sphinx.
