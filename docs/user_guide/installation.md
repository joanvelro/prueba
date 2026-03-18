# Installation

## PIP

To install this module it is necessary to have the corresponding project permissions in Azure
Artifacts scheduler

Once permissions are granted and all the requirements dependencies are installed (see
[requirements](#requirements)), {{site_name}} can be installed using `pip`.

```
pip install <artifact_name> --extra-index-url <url_arfitacts>
```

## Requirements

schedeus-scheduler requires [Python](https://www.python.org/) version 3.10 and the Python package
manager [pip](https://pip.readthedocs.io/en/stable/installing/).

Furthermore, due to the nature of the library, the following optimizers must be
available in the installation environment:

- [OR-Tools](https://developers.google.com/optimization)

In order to authenticate in Azure Artifacts it is needed the Python
package `artifacts-keyring` that can be installed using `pip`.

```
pip install artifacts-keyring
```

