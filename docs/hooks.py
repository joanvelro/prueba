import json
import nbformat
import os


def generate_peer_review(*args, **kwargs):
    # Get Digital Cases from directories
    digital_cases = {}
    for case in [name for name in os.listdir("./docs/documentation/executive")]:
        digital_cases[case] = [
            f"docs/documentation/executive/{case}/index.md",
            f"docs/documentation/executive/{case}/overview.md",
            f"docs/documentation/executive/{case}/context.md",
            f"docs/documentation/executive/{case}/case.md",
            f"docs/documentation/executive/{case}/metrics.md",
            f"docs/documentation/executive/{case}/application.md",
            f"docs/documentation/executive/{case}/conclusions.md",
        ]

    # Set common markdown
    functional_markdowns = [
        "docs/documentation/functional/index.md",
        "docs/documentation/functional/data.md",
        "docs/documentation/functional/mathematical_model.md",
    ]

    notebook_metadata = nbformat.NotebookNode(
        {
            "cells": [],
            "metadata": nbformat.NotebookNode(
                {
                    "celltoolbar": "Edit Metadata",
                    "kernelspec": nbformat.NotebookNode(
                        {
                            "display_name": "Python 3 (ipykernel)",
                            "language": "python",
                            "name": "python3",
                        }
                    ),
                    "language_info": nbformat.NotebookNode(
                        {
                            "codemirror_mode": nbformat.NotebookNode(
                                {"name": "ipython", "version": 3}
                            ),
                            "file_extension": ".py",
                            "mimetype": "text/x-python",
                            "name": "python",
                            "nbconvert_exporter": "python",
                            "pygments_lexer": "ipython3",
                            "version": "3.9.12",
                        }
                    ),
                    "toc": nbformat.NotebookNode(
                        {
                            "base_numbering": 1,
                            "nav_menu": nbformat.NotebookNode(
                                {"height": "12px", "width": "164px"}
                            ),
                            "number_sections": True,
                            "sideBar": True,
                            "skip_h1_title": False,
                            "title_cell": "Table of contents",
                            "toc_cell": False,
                            "toc_position": nbformat.NotebookNode(
                                {
                                    "height": "calc(100% - 180px)",
                                    "left": "10px",
                                    "top": "150px",
                                    "width": "384px",
                                }
                            ),
                            "toc_section_display": True,
                            "toc_window_display": True,
                        }
                    ),
                }
            ),
            "nbformat": 4,
            "nbformat_minor": 4,
        }
    )

    def embed_md_in_cell(markdown, index=False):
        with open(markdown, "r") as file:
            if index:
                cell = {
                    "cell_type": "markdown",
                    "execution_count": None,
                    "metadata": nbformat.NotebookNode({}),
                    "outputs": [],
                    "source": [
                        line[:1] + "#" + line[1:] if line[0] == "#" else line
                        for line in file.readlines()
                    ],
                }
            else:
                cell = {
                    "cell_type": "markdown",
                    "execution_count": None,
                    "metadata": nbformat.NotebookNode({}),
                    "outputs": [],
                    "source": [
                        line[:1] + "##" + line[1:] if line[0] == "#" else line
                        for line in file.readlines()
                    ],
                }
        file.close()
        return [nbformat.NotebookNode(cell)]

    for case in digital_cases:
        # Creating a new notebook
        digital_case_jupyter = nbformat.v4.new_notebook(metadata=notebook_metadata)
        # Reading the notebooks and concatenating the notebooks
        for directory in digital_cases[case]:
            if os.path.basename(directory) == "index.md":
                digital_case_jupyter.cells += embed_md_in_cell(directory, index=True)
            else:
                digital_case_jupyter.cells += embed_md_in_cell(directory)

        for directory in functional_markdowns:
            if os.path.basename(directory) == "index.md":
                digital_case_jupyter.cells += embed_md_in_cell(directory, index=True)
            else:
                digital_case_jupyter.cells += embed_md_in_cell(directory)

        # Saving the new notebook if there exists changes.
        path = f"docs/documentation/peer_review/{case}.ipynb"
        if os.path.isfile(path):
            nb1 = json.loads(nbformat.writes(digital_case_jupyter))["cells"]
            nb2 = json.loads(nbformat.writes(nbformat.read(path, 4)))["cells"]
            for c1, c2 in zip(nb1, nb2):
                if c1["source"] != c2["source"]:
                    nbformat.write(digital_case_jupyter, path)
                    break
        else:
            nbformat.write(digital_case_jupyter, path)
